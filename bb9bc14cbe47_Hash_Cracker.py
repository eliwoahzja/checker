#!/usr/bin/env python3
# Solar Tools · Hash Identifier + Dictionary Cracker
# Credit: @Maisanyvokei · @solargng

import os, sys, hashlib, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

RED="\033[38;2;255;0;85m";GREEN="\033[38;2;57;255;20m";CYAN="\033[38;2;0;255;255m"
YELLOW="\033[38;2;255;255;0m";MAGENTA="\033[38;2;218;112;214m";WHITE="\033[38;2;248;248;255m"
GRAY="\033[38;2;128;128;128m";RESET="\033[0m"

ALGOS={
    "md5": (hashlib.md5, 32),
    "sha1": (hashlib.sha1, 40),
    "sha256": (hashlib.sha256, 64),
    "sha512": (hashlib.sha512, 128),
}

def clear(): os.system("cls" if os.name=="nt" else "clear")
def banner():
    clear(); print()
    print(f"  {CYAN}╔══════════════════════════════════════════════╗{RESET}")
    print(f"  {CYAN}║{RESET}  {WHITE}SOLAR{RESET} {MAGENTA}·{RESET} {CYAN}HASH CRACKER{RESET}                      {CYAN}║{RESET}")
    print(f"  {CYAN}║{RESET}  {GRAY}@Maisanyvokei  ·  @solargng{RESET}              {CYAN}║{RESET}")
    print(f"  {CYAN}╚══════════════════════════════════════════════╝{RESET}\n")

def detect(h):
    h=h.strip().lower()
    if not all(c in "0123456789abcdef" for c in h):
        return []
    n=len(h)
    return [name for name,(_,L) in ALGOS.items() if L==n]

def digest(algo, word):
    fn,_=ALGOS[algo]
    return fn(word.encode("utf-8", errors="ignore")).hexdigest()

def main():
    banner()
    target=input(f"  {CYAN}➤{RESET} Hash  ").strip().lower()
    if not target:
        print(f"  {RED}empty{RESET}"); return
    detected=detect(target)
    print(f"  {GRAY}Detected:{RESET}  {WHITE}{', '.join(detected) or 'unknown'}{RESET}")
    algo=input(f"  {CYAN}➤{RESET} Algo {GRAY}({'/'.join(ALGOS)} default auto){RESET}  ").strip().lower()
    if not algo:
        algo=detected[0] if detected else "md5"
    if algo not in ALGOS:
        print(f"  {RED}unsupported algo{RESET}"); return

    # wordlist
    cands=[]
    for p in ("wordlist.txt","rockyou.txt","passwords.txt","Combo"):
        if Path(p).is_file():
            cands.append(p)
        elif Path(p).is_dir():
            cands += [str(x) for x in Path(p).glob("*.txt")]
    if cands:
        print(f"  {GRAY}Found wordlists:{RESET}")
        for i,c in enumerate(cands,1):
            print(f"    {CYAN}{i}{RESET}  {c}")
        ch=input(f"  {CYAN}➤{RESET} Select {GRAY}(default 1){RESET}  ").strip()
        try: path=cands[int(ch)-1 if ch else 0]
        except: path=cands[0]
    else:
        path=input(f"  {CYAN}➤{RESET} Wordlist path  ").strip()
        if not path or not Path(path).is_file():
            print(f"  {RED}no wordlist{RESET}"); return

    try:
        thr=int(input(f"  {CYAN}➤{RESET} Threads {GRAY}(default 8){RESET}  ").strip() or "8")
        thr=max(1,min(32,thr))
    except: thr=8

    print(f"\n  {GRAY}Cracking {algo} with {path} …{RESET}\n")
    found=[None]
    t0=time.time()
    tried=[0]

    def check(word):
        if found[0]: return
        word=word.strip()
        if not word: return
        tried[0]+=1
        if digest(algo, word)==target:
            found[0]=word

    with open(path,"r",encoding="utf-8",errors="ignore") as f:
        batch=[]
        for line in f:
            if found[0]: break
            batch.append(line)
            if len(batch)>=2000:
                with ThreadPoolExecutor(max_workers=thr) as ex:
                    list(ex.map(check, batch))
                print(f"\r  {GRAY}tried {tried[0]:,}{RESET}  ", end="", flush=True)
                batch=[]
        if batch and not found[0]:
            with ThreadPoolExecutor(max_workers=thr) as ex:
                list(ex.map(check, batch))

    elapsed=time.time()-t0
    print()
    if found[0]:
        print(f"  {GREEN}✔ CRACKED{RESET}  {WHITE}{found[0]}{RESET}")
        print(f"  {GRAY}{tried[0]:,} tries · {elapsed:.1f}s{RESET}")
    else:
        print(f"  {RED}✖ not found{RESET}  {GRAY}{tried[0]:,} tries · {elapsed:.1f}s{RESET}")
    print(f"\n  {MAGENTA}Solar Tools · Hash Cracker · @solargng{RESET}\n")
    input(f"  {GRAY}[Enter]{RESET} ")

if __name__=="__main__":
    try: main()
    except KeyboardInterrupt: print(f"\n  {YELLOW}stopped.{RESET}\n")
