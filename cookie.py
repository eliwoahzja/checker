#!/usr/bin/env python3
# Solar Tools · Cookie Harvester (DataDome / Garena)
# Credit: @Maisanyvokei · GC: @solargng

import os
import sys
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

try:
    import requests
except ImportError:
    os.system(f"{sys.executable} -m pip install requests -q")
    import requests

RED = "\033[38;2;255;0;85m"
GREEN = "\033[38;2;57;255;20m"
CYAN = "\033[38;2;0;255;255m"
YELLOW = "\033[38;2;255;255;0m"
MAGENTA = "\033[38;2;218;112;214m"
WHITE = "\033[38;2;248;248;255m"
GRAY = "\033[38;2;128;128;128m"
RESET = "\033[0m"

OUT = Path("fresh_cookie.txt")
lock = threading.Lock()
stats = {"ok": 0, "fail": 0, "done": 0}

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def banner():
    clear()
    print()
    print(f"  {CYAN}╔══════════════════════════════════════════════╗{RESET}")
    print(f"  {CYAN}║{RESET}  {WHITE}SOLAR{RESET} {MAGENTA}·{RESET} {CYAN}COOKIE HARVESTER{RESET}                 {CYAN}║{RESET}")
    print(f"  {CYAN}║{RESET}  {GRAY}@Maisanyvokei  ·  @solargng{RESET}              {CYAN}║{RESET}")
    print(f"  {CYAN}╚══════════════════════════════════════════════╝{RESET}")
    print()

def get_datadome(session=None):
    s = session or requests.Session()
    url = "https://datadome.garena.com/js/"
    headers = {
        "host": "datadome.garena.com",
        "user-agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Mobile Safari/537.36",
        "content-type": "application/x-www-form-urlencoded",
        "origin": "https://account.garena.com",
        "referer": "https://account.garena.com/",
        "accept": "*/*",
    }
    # minimal payload — server may still return cookie on status 200
    payload = {
        "jsData": "{}",
        "eventCounters": "[]",
        "jsType": "ch",
        "cid": "ISkde2yWEsap",
        "ddk": "AE3F04AD3F0D3A462481A337485081",
        "Referer": "https://account.garena.com/",
        "request": "/",
        "responsePage": "origin",
        "ddv": "5.6.6",
    }
    try:
        r = s.post(url, headers=headers, data=payload, timeout=25)
        if r.status_code == 200:
            data = r.json()
            if data.get("status") == 200 and "cookie" in data:
                cookie = data["cookie"]
                if "datadome=" in cookie:
                    val = cookie.split("datadome=")[1].split(";")[0].strip()
                else:
                    val = cookie.split(";")[0].strip()
                return val if val else None
        # fallback: Set-Cookie header
        dd = r.cookies.get("datadome")
        if dd:
            return dd
    except Exception:
        pass
    return None

def worker(_):
    try:
        dd = get_datadome()
        if dd:
            line = dd if dd.startswith("datadome=") else f"datadome={dd}"
            with lock:
                with open(OUT, "a", encoding="utf-8") as f:
                    f.write(line + "\n")
                stats["ok"] += 1
                stats["done"] += 1
                print(f"  {GREEN}✔{RESET}  {WHITE}{line[:52]}{'…' if len(line)>52 else ''}{RESET}  {GRAY}[{stats['ok']}]{RESET}")
        else:
            with lock:
                stats["fail"] += 1
                stats["done"] += 1
                print(f"  {RED}✖{RESET}  {GRAY}failed{RESET}")
    except Exception as e:
        with lock:
            stats["fail"] += 1
            stats["done"] += 1
            print(f"  {RED}✖{RESET}  {GRAY}{type(e).__name__}{RESET}")

def main():
    banner()
    try:
        n = input(f"  {CYAN}➤{RESET} How many cookies? {GRAY}(default 15){RESET}  ").strip()
        count = int(n) if n else 15
        count = max(1, min(100000000000000, count))
    except ValueError:
        count = 15
    try:
        t = input(f"  {CYAN}➤{RESET} Threads 1-1000 {GRAY}(default 1000){RESET}  ").strip()
        threads = int(t) if t else 1000
        threads = max(1, min(1000, threads))
    except ValueError:
        threads = 1000

    print()
    print(f"  {GRAY}Output → {OUT.resolve()}{RESET}")
    print(f"  {GRAY}{'─' * 46}{RESET}\n")

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=threads) as ex:
        list(ex.map(worker, range(count)))

    elapsed = time.time() - t0
    print()
    print(f"  {GREEN}✔ OK{RESET} {stats['ok']}   {RED}Fail{RESET} {stats['fail']}   {GRAY}{elapsed:.1f}s{RESET}")
    print(f"  {MAGENTA}Solar Tools · Cookie Harvester · @solargng{RESET}\n")
    input(f"  {GRAY}[Enter]{RESET} ")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n  {YELLOW}stopped.{RESET}\n")
