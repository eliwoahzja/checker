#!/usr/bin/env python3
# Solar Tools · HTTP Load Tester (stress / flood simulator)
# For authorized testing only. Credit: @Maisanyvokei · @solargng

import os
import sys
import time
import threading
import random
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from collections import Counter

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

lock = threading.Lock()
stats = Counter()
latencies = []
stop_flag = False

UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/133.0.0.0",
    "Mozilla/5.0 (Linux; Android 13) Chrome/120.0.0.0 Mobile",
    "Mozilla/5.0 (X11; Linux x86_64) Firefox/128.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) Safari/605.1.15",
]

METHODS = ["GET", "POST", "HEAD"]

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def banner():
    clear()
    print()
    print(f"  {CYAN}╔══════════════════════════════════════════════╗{RESET}")
    print(f"  {CYAN}║{RESET}  {WHITE}SOLAR{RESET} {MAGENTA}·{RESET} {RED}HTTP LOAD TESTER{RESET}                   {CYAN}║{RESET}")
    print(f"  {CYAN}║{RESET}  {GRAY}authorized stress only  ·  @solargng{RESET}     {CYAN}║{RESET}")
    print(f"  {CYAN}╚══════════════════════════════════════════════╝{RESET}")
    print()

def hit(url, method, timeout):
    global stop_flag
    if stop_flag:
        return
    headers = {
        "User-Agent": random.choice(UAS),
        "Accept": "*/*",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
    }
    t0 = time.time()
    try:
        if method == "POST":
            r = requests.post(url, headers=headers, data=b"x" * random.randint(16, 256), timeout=timeout)
        elif method == "HEAD":
            r = requests.head(url, headers=headers, timeout=timeout)
        else:
            r = requests.get(url, headers=headers, timeout=timeout)
        ms = (time.time() - t0) * 1000
        with lock:
            stats["ok"] += 1
            stats[f"c{r.status_code}"] += 1
            latencies.append(ms)
            stats["done"] += 1
    except requests.exceptions.Timeout:
        with lock:
            stats["timeout"] += 1
            stats["done"] += 1
    except Exception:
        with lock:
            stats["fail"] += 1
            stats["done"] += 1

def printer(total, start):
    while not stop_flag and stats["done"] < total:
        time.sleep(0.4)
        with lock:
            d = stats["done"]
            ok = stats["ok"]
            fail = stats["fail"] + stats["timeout"]
        elapsed = max(time.time() - start, 0.001)
        rps = d / elapsed
        bar_len = 28
        filled = int(bar_len * d / max(total, 1))
        bar = f"{GREEN}{'█' * filled}{GRAY}{'░' * (bar_len - filled)}{RESET}"
        print(f"\r  {bar}  {WHITE}{d}/{total}{RESET}  {GREEN}OK {ok}{RESET}  {RED}ERR {fail}{RESET}  {CYAN}{rps:.1f} rps{RESET}   ", end="", flush=True)

def main():
    global stop_flag
    banner()
    url = input(f"  {CYAN}➤{RESET} Target URL  ").strip()
    if not url:
        print(f"  {RED}no url{RESET}")
        return
    if not url.startswith("http"):
        url = "http://" + url

    try:
        n = int(input(f"  {CYAN}➤{RESET} Requests {GRAY}(default 500){RESET}  ").strip() or "500")
        n = max(1, min(50000, n))
    except ValueError:
        n = 500
    try:
        thr = int(input(f"  {CYAN}➤{RESET} Threads 1-200 {GRAY}(default 50){RESET}  ").strip() or "50")
        thr = max(1, min(200, thr))
    except ValueError:
        thr = 50
    try:
        timeout = float(input(f"  {CYAN}➤{RESET} Timeout sec {GRAY}(default 8){RESET}  ").strip() or "8")
    except ValueError:
        timeout = 8.0
    method = input(f"  {CYAN}➤{RESET} Method GET/POST/HEAD/MIX {GRAY}(default MIX){RESET}  ").strip().upper() or "MIX"

    print()
    print(f"  {GRAY}Target  {WHITE}{url}{RESET}")
    print(f"  {GRAY}Load    {WHITE}{n} req · {thr} threads · {method}{RESET}")
    print(f"  {YELLOW}Only run against systems you own or have written permission to test.{RESET}")
    confirm = input(f"  {CYAN}➤{RESET} Type YES to start  ").strip()
    if confirm != "YES":
        print(f"  {GRAY}aborted.{RESET}")
        return

    print()
    start = time.time()
    t = threading.Thread(target=printer, args=(n, start), daemon=True)
    t.start()

    def job(_):
        m = random.choice(METHODS) if method == "MIX" else method
        if m not in METHODS:
            m = "GET"
        hit(url, m, timeout)

    try:
        with ThreadPoolExecutor(max_workers=thr) as ex:
            list(ex.map(job, range(n)))
    except KeyboardInterrupt:
        stop_flag = True
        print(f"\n  {YELLOW}stopped by user{RESET}")

    stop_flag = True
    time.sleep(0.5)
    elapsed = max(time.time() - start, 0.001)
    print("\n")
    print(f"  {CYAN}┌─ RESULTS ─────────────────────────{RESET}")
    print(f"  {CYAN}│{RESET}  Done      {WHITE}{stats['done']}{RESET}")
    print(f"  {CYAN}│{RESET}  OK        {GREEN}{stats['ok']}{RESET}")
    print(f"  {CYAN}│{RESET}  Fail      {RED}{stats['fail']}{RESET}")
    print(f"  {CYAN}│{RESET}  Timeout   {YELLOW}{stats['timeout']}{RESET}")
    print(f"  {CYAN}│{RESET}  RPS       {CYAN}{stats['done']/elapsed:.1f}{RESET}")
    if latencies:
        latencies.sort()
        p50 = latencies[len(latencies)//2]
        p95 = latencies[int(len(latencies)*0.95)]
        print(f"  {CYAN}│{RESET}  Latency   p50 {p50:.0f}ms  p95 {p95:.0f}ms")
    codes = {k: v for k, v in stats.items() if k.startswith("c")}
    if codes:
        print(f"  {CYAN}│{RESET}  Codes     " + "  ".join(f"{k[1:]}:{v}" for k, v in sorted(codes.items())))
    print(f"  {CYAN}└───────────────────────────────────{RESET}")
    print(f"\n  {MAGENTA}Solar Tools · Load Tester · @solargng{RESET}\n")
    input(f"  {GRAY}[Enter]{RESET} ")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n  {YELLOW}stopped.{RESET}\n")
