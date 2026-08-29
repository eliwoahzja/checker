#!/usr/bin/env python3
# Solar Tools · Proxy Generator (scrape free public lists)
# Credit: @Maisanyvokei · GC: @solargng

import os
import sys
import time
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError

RED = "\033[38;2;255;0;85m"
GREEN = "\033[38;2;57;255;20m"
CYAN = "\033[38;2;0;255;255m"
YELLOW = "\033[38;2;255;255;0m"
MAGENTA = "\033[38;2;218;112;214m"
WHITE = "\033[38;2;248;248;255m"
GRAY = "\033[38;2;128;128;128m"
RESET = "\033[0m"

SOURCES = {
    "http": [
        "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all",
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
        "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt",
        "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
        "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-http.txt",
    ],
    "socks4": [
        "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks4&timeout=10000&country=all",
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks4.txt",
        "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks4.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks4.txt",
    ],
    "socks5": [
        "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks5&timeout=10000&country=all",
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
        "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks5.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",
    ],
}

IP_PORT = re.compile(r"\b(?:(?:\d{1,3}\.){3}\d{1,3}):\d{2,5}\b")

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def banner():
    clear()
    print()
    print(f"  {CYAN}╔══════════════════════════════════════════════╗{RESET}")
    print(f"  {CYAN}║{RESET}  {WHITE}SOLAR{RESET} {MAGENTA}·{RESET} {CYAN}PROXY GENERATOR{RESET}                  {CYAN}║{RESET}")
    print(f"  {CYAN}║{RESET}  {GRAY}@Maisanyvokei  ·  @solargng{RESET}              {CYAN}║{RESET}")
    print(f"  {CYAN}╚══════════════════════════════════════════════╝{RESET}")
    print()

def fetch(url, timeout=20):
    try:
        req = Request(url, headers={"User-Agent": "SolarProxyGen/1.0"})
        with urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""

def scrape_one(url):
    text = fetch(url)
    found = IP_PORT.findall(text or "")
    return url, found

def main():
    banner()
    print(f"  {GRAY}[1]{RESET} HTTP/HTTPS")
    print(f"  {GRAY}[2]{RESET} SOCKS4")
    print(f"  {GRAY}[3]{RESET} SOCKS5")
    print(f"  {GRAY}[4]{RESET} ALL")
    print()
    choice = input(f"  {CYAN}➤{RESET} Protocol {GRAY}(default 1){RESET}  ").strip() or "1"
    if choice == "2":
        keys = ["socks4"]
        scheme = "socks4"
    elif choice == "3":
        keys = ["socks5"]
        scheme = "socks5"
    elif choice == "4":
        keys = ["http", "socks4", "socks5"]
        scheme = "mixed"
    else:
        keys = ["http"]
        scheme = "http"

    urls = []
    for k in keys:
        urls.extend(SOURCES.get(k, []))

    print()
    print(f"  {GRAY}Scraping {len(urls)} sources…{RESET}\n")
    all_proxies = set()
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(scrape_one, u): u for u in urls}
        for fut in as_completed(futs):
            url, found = fut.result()
            host = url.split("/")[2] if "://" in url else url[:40]
            if found:
                all_proxies.update(found)
                print(f"  {GREEN}✔{RESET}  {WHITE}{host[:36]}{RESET}  {CYAN}+{len(found)}{RESET}")
            else:
                print(f"  {RED}✖{RESET}  {GRAY}{host[:36]}{RESET}")

    # optional prefix scheme for mixed clarity
    lines = sorted(all_proxies)
    if scheme in ("socks4", "socks5"):
        lines = [f"{scheme}://{p}" if "://" not in p else p for p in lines]

    out = Path("proxies.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + ("\n" if lines else ""))

    # also timestamped copy
    Path("results").mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = Path("results") / f"proxies_{scheme}_{ts}.txt"
    backup.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

    print()
    print(f"  {GREEN}✔ Generated{RESET}  {WHITE}{len(lines)}{RESET} proxies")
    print(f"  {GRAY}→ {out.resolve()}{RESET}")
    print(f"  {GRAY}→ {backup}{RESET}")
    print(f"  {MAGENTA}Solar Tools · Proxy Generator · @solargng{RESET}\n")
    input(f"  {GRAY}[Enter]{RESET} ")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n  {YELLOW}stopped.{RESET}\n")
