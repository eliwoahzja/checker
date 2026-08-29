#!/usr/bin/env python3
# Solar Tools · Subnet / Host Discovery (ping sweep)
# Credit: @Maisanyvokei · @solargng

import os, sys, time, platform, subprocess, ipaddress, re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

RED="\033[38;2;255;0;85m";GREEN="\033[38;2;57;255;20m";CYAN="\033[38;2;0;255;255m"
YELLOW="\033[38;2;255;255;0m";MAGENTA="\033[38;2;218;112;214m";WHITE="\033[38;2;248;248;255m"
GRAY="\033[38;2;128;128;128m";RESET="\033[0m"

def clear(): os.system("cls" if os.name=="nt" else "clear")
def banner():
    clear(); print()
    print(f"  {CYAN}╔══════════════════════════════════════════════╗{RESET}")
    print(f"  {CYAN}║{RESET}  {WHITE}SOLAR{RESET} {MAGENTA}·{RESET} {CYAN}SUBNET PING{RESET}                       {CYAN}║{RESET}")
    print(f"  {CYAN}║{RESET}  {GRAY}@Maisanyvokei  ·  @solargng{RESET}              {CYAN}║{RESET}")
    print(f"  {CYAN}╚══════════════════════════════════════════════╝{RESET}\n")

def ping_one(ip, timeout_ms=800):
    system=platform.system().lower()
    if system=="windows":
        cmd=["ping","-n","1","-w",str(timeout_ms),str(ip)]
    else:
        # -W is seconds on some, -w ms on others; use -c 1 -W 1
        sec=max(1, int(timeout_ms/1000) or 1)
        cmd=["ping","-c","1","-W",str(sec),str(ip)]
    try:
        r=subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
        return r.returncode==0
    except Exception:
        return False

def main():
    banner()
    cidr=input(f"  {CYAN}➤{RESET} CIDR / range  {GRAY}(e.g. 192.168.1.0/24){RESET}  ").strip()
    if not cidr:
        print(f"  {RED}need network{RESET}"); return
    try:
        net=ipaddress.ip_network(cidr, strict=False)
    except ValueError as e:
        print(f"  {RED}invalid: {e}{RESET}"); return
    hosts=list(net.hosts())
    if len(hosts)>1024:
        print(f"  {YELLOW}{len(hosts)} hosts — large sweep{RESET}")
        if input(f"  {CYAN}➤{RESET} continue? y/N  ").strip().lower()!="y":
            return
    try:
        thr=int(input(f"  {CYAN}➤{RESET} Threads {GRAY}(default 64){RESET}  ").strip() or "64")
        thr=max(1,min(256,thr))
    except: thr=64

    print(f"\n  {GRAY}Sweeping {net} · {len(hosts)} hosts{RESET}")
    print(f"  {GRAY}{'─'*46}{RESET}\n")
    alive=[]
    t0=time.time()
    with ThreadPoolExecutor(max_workers=thr) as ex:
        futs={ex.submit(ping_one, ip): ip for ip in hosts}
        done=0
        for fut in as_completed(futs):
            ip=futs[fut]
            done+=1
            if fut.result():
                alive.append(str(ip))
                print(f"  {GREEN}✔ UP{RESET}  {WHITE}{ip}{RESET}")
            elif done%50==0:
                print(f"  {GRAY}· {done}/{len(hosts)}{RESET}")
    elapsed=time.time()-t0
    alive.sort(key=lambda x: tuple(map(int,x.split("."))))
    print(f"\n  {GREEN}Alive{RESET} {len(alive)}/{len(hosts)}  {GRAY}{elapsed:.1f}s{RESET}")
    if alive:
        os.makedirs("results",exist_ok=True)
        path=f"results/alive_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        open(path,"w").write("\n".join(alive)+"\n")
        print(f"  {GRAY}saved {path}{RESET}")
    print(f"\n  {MAGENTA}Solar Tools · Subnet Ping · @solargng{RESET}\n")
    input(f"  {GRAY}[Enter]{RESET} ")

if __name__=="__main__":
    try: main()
    except KeyboardInterrupt: print(f"\n  {YELLOW}stopped.{RESET}\n")
