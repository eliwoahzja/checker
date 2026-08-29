#!/usr/bin/env python3
# Solar Tools · Temp Mail (1secmail API)
# Credit: @Maisanyvokei · @solargng

import os, sys, time, json, random, string
from urllib.request import Request, urlopen
from urllib.error import URLError
from datetime import datetime

RED="\033[38;2;255;0;85m";GREEN="\033[38;2;57;255;20m";CYAN="\033[38;2;0;255;255m"
YELLOW="\033[38;2;255;255;0m";MAGENTA="\033[38;2;218;112;214m";WHITE="\033[38;2;248;248;255m"
GRAY="\033[38;2;128;128;128m";RESET="\033[0m"

API="https://www.1secmail.com/api/v1/"

def clear(): os.system("cls" if os.name=="nt" else "clear")
def banner():
    clear(); print()
    print(f"  {CYAN}╔══════════════════════════════════════════════╗{RESET}")
    print(f"  {CYAN}║{RESET}  {WHITE}SOLAR{RESET} {MAGENTA}·{RESET} {CYAN}TEMP MAIL{RESET}                         {CYAN}║{RESET}")
    print(f"  {CYAN}║{RESET}  {GRAY}@Maisanyvokei  ·  @solargng{RESET}              {CYAN}║{RESET}")
    print(f"  {CYAN}╚══════════════════════════════════════════════╝{RESET}\n")

def get(url):
    req=Request(url, headers={"User-Agent":"SolarTempMail/1.0"})
    with urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

def domains():
    try:
        return get(API+"?action=genRandomMailbox&count=1")  # triggers; real domains:
    except: pass
    try:
        return get(API+"?action=getDomainList")
    except:
        return ["1secmail.com","1secmail.org","1secmail.net"]

def random_user(n=10):
    return "".join(random.choice(string.ascii_lowercase+string.digits) for _ in range(n))

def main():
    banner()
    try:
        doms=domains()
        if isinstance(doms, list) and doms and "@" in str(doms[0]):
            # genRandomMailbox returned full addresses
            email=doms[0]
            login, domain=email.split("@",1)
        else:
            if not isinstance(doms, list) or not doms:
                doms=["1secmail.com","1secmail.org","1secmail.net"]
            domain=random.choice(doms)
            login=random_user()
            email=f"{login}@{domain}"
    except Exception as e:
        print(f"  {RED}API error: {e}{RESET}")
        domain="1secmail.com"; login=random_user(); email=f"{login}@{domain}"

    print(f"  {GREEN}✔ Mailbox{RESET}  {WHITE}{email}{RESET}")
    print(f"  {GRAY}Polling inbox every 4s · Ctrl+C to stop{RESET}")
    print(f"  {GRAY}{'─'*46}{RESET}\n")

    seen=set()
    try:
        while True:
            try:
                msgs=get(f"{API}?action=getMessages&login={login}&domain={domain}")
            except Exception:
                msgs=[]
            if isinstance(msgs, list):
                for m in msgs:
                    mid=m.get("id")
                    if mid in seen: continue
                    seen.add(mid)
                    subj=m.get("subject") or "(no subject)"
                    fr=m.get("from") or "?"
                    print(f"  {CYAN}✉{RESET}  {WHITE}{subj}{RESET}")
                    print(f"     {GRAY}from {fr}{RESET}")
                    try:
                        full=get(f"{API}?action=readMessage&login={login}&domain={domain}&id={mid}")
                        body=(full.get("textBody") or full.get("htmlBody") or "")[:500]
                        if body:
                            print(f"     {GRAY}{body[:200].replace(chr(10),' ')}{RESET}")
                    except Exception:
                        pass
                    print()
            time.sleep(4)
    except KeyboardInterrupt:
        print(f"\n  {YELLOW}stopped.{RESET}")
    print(f"\n  {MAGENTA}Solar Tools · Temp Mail · @solargng{RESET}\n")

if __name__=="__main__":
    try: main()
    except KeyboardInterrupt: print(f"\n  {YELLOW}stopped.{RESET}\n")
