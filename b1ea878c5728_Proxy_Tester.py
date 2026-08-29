#!/usr/bin/env python3
# Solar Tools · Proxy Tester
# Credit: @Maisanyvokei · GC: @solargng

import os
import sys
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import URLError, HTTPError

RED = "\033[38;2;255;0;85m"
GREEN = "\033[38;2;57;255;20m"
CYAN = "\033[38;2;0;255;255m"
YELLOW = "\033[38;2;255;255;0m"
MAGENTA = "\033[38;2;218;112;214m"
WHITE = "\033[38;2;248;248;255m"
GRAY = "\033[38;2;128;128;128m"
RESET = "\033[0m"

TIMEOUT = 10
TEST_URL = "http://httpbin.org/ip"
RESULTS = Path("results")
lock = threading.Lock()
stats = {"live": 0, "dead": 0, "done": 0, "total": 0}

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def banner():
    clear()
    print()
    print(f"  {CYAN}╔══════════════════════════════════════════════╗{RESET}")
    print(f"  {CYAN}║{RESET}  {WHITE}SOLAR{RESET} {MAGENTA}·{RESET} {CYAN}PROXY TESTER{RESET}                     {CYAN}║{RESET}")
    print(f"  {CYAN}║{RESET}  {GRAY}@Maisanyvokei  ·  @solargng{RESET}              {CYAN}║{RESET}")
    print(f"  {CYAN}╚══════════════════════════════════════════════╝{RESET}")
    print()

def parse_proxy(line):
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    # support scheme://user:pass@host:port | host:port | host:port:user:pass
    if "://" in line:
        return line
    parts = line.split(":")
    if len(parts) == 2:
        return f"http://{parts[0]}:{parts[1]}"
    if len(parts) == 4:
        host, port, user, pwd = parts
        return f"http://{user}:{pwd}@{host}:{port}"
    if "@" in line:
        return f"http://{line}"
    return None

def load_proxies(path):
    out = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            p = parse_proxy(line)
            if p:
                out.append(p)
    return out

def check_one(proxy_url):
    try:
        opener = build_opener(ProxyHandler({"http": proxy_url, "https": proxy_url}))
        req = Request(TEST_URL, headers={"User-Agent": "SolarProxyTester/1.0"})
        t0 = time.time()
        with opener.open(req, timeout=TIMEOUT) as resp:
            body = resp.read(200).decode("utf-8", errors="ignore")
            ms = int((time.time() - t0) * 1000)
            if resp.status == 200:
                return True, ms, body[:80]
    except Exception:
        pass
    return False, 0, ""

def worker(proxy_url, live_fh):
    ok, ms, _ = check_one(proxy_url)
    short = proxy_url.replace("http://", "").replace("https://", "")
    with lock:
        stats["done"] += 1
        if ok:
            stats["live"] += 1
            live_fh.write(proxy_url + "\n")
            live_fh.flush()
            print(f"  {GREEN}✔ LIVE{RESET}  {WHITE}{short[:42]}{RESET}  {CYAN}{ms}ms{RESET}")
        else:
            stats["dead"] += 1
            if stats["done"] % 5 == 0 or stats["done"] == stats["total"]:
                print(f"  {GRAY}· progress {stats['done']}/{stats['total']}  live {stats['live']}  dead {stats['dead']}{RESET}")
    return ok

def find_proxy_files():
    cands = []
    for name in ("proxies.txt", "proxy.txt", "http.txt"):
        if Path(name).is_file():
            cands.append(name)
    if Path("Combo").is_dir():
        for p in Path("Combo").glob("*.txt"):
            cands.append(str(p))
    return cands

def main():
    banner()
    files = find_proxy_files()
    if not files:
        print(f"  {YELLOW}No proxies.txt found.{RESET}")
        print(f"  {GRAY}Create proxies.txt (host:port per line) then re-run.{RESET}\n")
        path = input(f"  {CYAN}➤{RESET} Path to proxy file (or Enter to exit): ").strip()
        if not path or not Path(path).is_file():
            return
    else:
        print(f"  {GRAY}Found:{RESET}")
        for i, f in enumerate(files, 1):
            print(f"    {CYAN}{i}{RESET}  {WHITE}{f}{RESET}")
        print()
        choice = input(f"  {CYAN}➤{RESET} Select file [1-{len(files)}] {GRAY}(default 1){RESET}  ").strip()
        try:
            idx = int(choice) - 1 if choice else 0
            path = files[max(0, min(idx, len(files) - 1))]
        except ValueError:
            path = files[0]

    proxies = load_proxies(path)
    if not proxies:
        print(f"  {RED}✖ no valid proxies in file{RESET}\n")
        return

    try:
        thr = input(f"  {CYAN}➤{RESET} Threads 1-100 {GRAY}(default 40){RESET}  ").strip()
        threads = int(thr) if thr else 40
        threads = max(1, min(100, threads))
    except ValueError:
        threads = 40

    RESULTS.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    live_path = RESULTS / f"live_proxies_{ts}.txt"
    stats["total"] = len(proxies)

    print()
    print(f"  {GRAY}Loaded {len(proxies)} · threads {threads} · timeout {TIMEOUT}s{RESET}")
    print(f"  {GRAY}Live → {live_path}{RESET}")
    print(f"  {GRAY}{'─' * 46}{RESET}\n")

    t0 = time.time()
    with open(live_path, "a", encoding="utf-8") as live_fh:
        with ThreadPoolExecutor(max_workers=threads) as ex:
            futs = [ex.submit(worker, p, live_fh) for p in proxies]
            for _ in as_completed(futs):
                pass

    elapsed = time.time() - t0
    print()
    print(f"  {GREEN}✔ LIVE{RESET} {stats['live']}   {RED}DEAD{RESET} {stats['dead']}   {GRAY}{elapsed:.1f}s{RESET}")
    print(f"  {MAGENTA}Solar Tools · Proxy Tester · @solargng{RESET}\n")
    input(f"  {GRAY}[Enter]{RESET} ")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n  {YELLOW}stopped.{RESET}\n")
