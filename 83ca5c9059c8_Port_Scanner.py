#!/usr/bin/env python3
# Solar Tools · Fast Port Scanner
# Credit: @Maisanyvokei · @solargng

import os, sys, socket, time, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

RED="\033[38;2;255;0;85m";GREEN="\033[38;2;57;255;20m";CYAN="\033[38;2;0;255;255m"
YELLOW="\033[38;2;255;255;0m";MAGENTA="\033[38;2;218;112;214m";WHITE="\033[38;2;248;248;255m"
GRAY="\033[38;2;128;128;128m";RESET="\033[0m"

COMMON = {
    21:"FTP",22:"SSH",23:"Telnet",25:"SMTP",53:"DNS",80:"HTTP",110:"POP3",
    143:"IMAP",443:"HTTPS",445:"SMB",3306:"MySQL",3389:"RDP",5432:"Postgres",
    5900:"VNC",6379:"Redis",8080:"HTTP-Alt",8443:"HTTPS-Alt",27017:"MongoDB",
}

lock=threading.Lock(); open_ports=[]

def clear(): os.system("cls" if os.name=="nt" else "clear")
def banner():
    clear(); print()
    print(f"  {CYAN}╔══════════════════════════════════════════════╗{RESET}")
    print(f"  {CYAN}║{RESET}  {WHITE}SOLAR{RESET} {MAGENTA}·{RESET} {CYAN}PORT SCANNER{RESET}                      {CYAN}║{RESET}")
    print(f"  {CYAN}║{RESET}  {GRAY}@Maisanyvokei  ·  @solargng{RESET}              {CYAN}║{RESET}")
    print(f"  {CYAN}╚══════════════════════════════════════════════╝{RESET}\n")

def scan_one(host, port, timeout):
    s=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        if s.connect_ex((host, port))==0:
            with lock:
                open_ports.append(port)
                name=COMMON.get(port,"?")
                print(f"  {GREEN}✔ OPEN{RESET}  {WHITE}{port:<6}{RESET}  {CYAN}{name}{RESET}")
            return True
    except Exception:
        pass
    finally:
        try: s.close()
        except: pass
    return False

def parse_ports(text):
    ports=set()
    for part in text.split(","):
        part=part.strip()
        if not part: continue
        if "-" in part:
            a,b=part.split("-",1)
            try:
                a,b=int(a),int(b)
                for p in range(min(a,b), max(a,b)+1):
                    if 1<=p<=65535: ports.add(p)
            except: pass
        else:
            try:
                p=int(part)
                if 1<=p<=65535: ports.add(p)
            except: pass
    return sorted(ports)

def main():
    banner()
    host=input(f"  {CYAN}➤{RESET} Host / IP  ").strip()
    if not host: return
    print(f"  {GRAY}presets: common | 1-1024 | 1-65535 | custom 22,80,443{RESET}")
    pr=input(f"  {CYAN}➤{RESET} Ports {GRAY}(default common){RESET}  ").strip().lower() or "common"
    if pr=="common":
        ports=sorted(COMMON.keys())
    elif pr in ("1-1024","1-65535"):
        ports=parse_ports(pr)
    else:
        ports=parse_ports(pr) or sorted(COMMON.keys())
    try:
        thr=int(input(f"  {CYAN}➤{RESET} Threads {GRAY}(default 100){RESET}  ").strip() or "100")
        thr=max(1,min(500,thr))
    except: thr=100
    try:
        timeout=float(input(f"  {CYAN}➤{RESET} Timeout {GRAY}(default 1.0){RESET}  ").strip() or "1.0")
    except: timeout=1.0

    print(f"\n  {GRAY}Scanning {host} · {len(ports)} ports · {thr} threads{RESET}")
    print(f"  {GRAY}{'─'*46}{RESET}\n")
    t0=time.time()
    with ThreadPoolExecutor(max_workers=thr) as ex:
        list(ex.map(lambda p: scan_one(host,p,timeout), ports))
    elapsed=time.time()-t0
    open_ports.sort()
    print(f"\n  {GREEN}Open{RESET} {len(open_ports)}/{len(ports)}  {GRAY}{elapsed:.1f}s{RESET}")
    if open_ports:
        print(f"  {WHITE}{', '.join(map(str,open_ports))}{RESET}")
        os.makedirs("results",exist_ok=True)
        path=f"results/ports_{host.replace('.','_')}_{datetime.now().strftime('%H%M%S')}.txt"
        with open(path,"w") as f:
            for p in open_ports:
                f.write(f"{host}:{p}  {COMMON.get(p,'')}\n")
        print(f"  {GRAY}saved {path}{RESET}")
    print(f"\n  {MAGENTA}Solar Tools · Port Scanner · @solargng{RESET}\n")
    input(f"  {GRAY}[Enter]{RESET} ")

if __name__=="__main__":
    try: main()
    except KeyboardInterrupt: print(f"\n  {YELLOW}stopped.{RESET}\n")
