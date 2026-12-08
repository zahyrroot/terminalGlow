#!/usr/bin/env python3
"""terminalGlow: personalized terminal welcome screen and live system dashboard."""
import argparse
import json
import os
import platform
import shutil
import socket
import sys
import time
from pathlib import Path

APP_NAME = "terminalGlow"
START = "# >>> terminalGlow managed welcome >>>"
END = "# <<< terminalGlow managed welcome <<<"
PROMPT_START = "# >>> terminalGlow managed prompt >>>"
PROMPT_END = "# <<< terminalGlow managed prompt <<<"
LEGACY_START = "# >>> terminalGlow >>>"
LEGACY_END = "# <<< terminalGlow <<<"
RESET = "\033[0m"
BOLD = "\033[1m"

FONT = {
"A":["01110","10001","10001","11111","10001","10001","10001"],"B":["11110","10001","10001","11110","10001","10001","11110"],
"C":["01111","10000","10000","10000","10000","10000","01111"],"D":["11110","10001","10001","10001","10001","10001","11110"],
"E":["11111","10000","10000","11110","10000","10000","11111"],"F":["11111","10000","10000","11110","10000","10000","10000"],
"G":["01111","10000","10000","10111","10001","10001","01111"],"H":["10001","10001","10001","11111","10001","10001","10001"],
"I":["11111","00100","00100","00100","00100","00100","11111"],"J":["00111","00010","00010","00010","10010","10010","01100"],
"K":["10001","10010","10100","11000","10100","10010","10001"],"L":["10000","10000","10000","10000","10000","10000","11111"],
"M":["10001","11011","10101","10101","10001","10001","10001"],"N":["10001","11001","10101","10011","10001","10001","10001"],
"O":["01110","10001","10001","10001","10001","10001","01110"],"P":["11110","10001","10001","11110","10000","10000","10000"],
"Q":["01110","10001","10001","10001","10101","10010","01101"],"R":["11110","10001","10001","11110","10100","10010","10001"],
"S":["01111","10000","10000","01110","00001","00001","11110"],"T":["11111","00100","00100","00100","00100","00100","00100"],
"U":["10001","10001","10001","10001","10001","10001","01110"],"V":["10001","10001","10001","10001","10001","01010","00100"],
"W":["10001","10001","10001","10101","10101","10101","01010"],"X":["10001","10001","01010","00100","01010","10001","10001"],
"Y":["10001","10001","01010","00100","00100","00100","00100"],"Z":["11111","00001","00010","00100","01000","10000","11111"],
"0":["01110","10001","10011","10101","11001","10001","01110"],"1":["00100","01100","00100","00100","00100","00100","01110"],
"2":["01110","10001","00001","00010","00100","01000","11111"],"3":["11110","00001","00001","01110","00001","00001","11110"],
"4":["00010","00110","01010","10010","11111","00010","00010"],"5":["11111","10000","10000","11110","00001","00001","11110"],
"6":["01110","10000","10000","11110","10001","10001","01110"],"7":["11111","00001","00010","00100","01000","01000","01000"],
"8":["01110","10001","10001","01110","10001","10001","01110"],"9":["01110","10001","10001","01111","00001","00001","01110"],
" ":["00000"]*7,"-":["00000"]*3+["11111"]+["00000"]*3,"_":["00000"]*6+["11111"],".":["00000"]*6+["00100"]
}

def cfg_dir():
    return Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home()/".config"))) / "terminalglow"

def load_cfg():
    try:
        data = json.loads((cfg_dir()/"config.json").read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}

def save_cfg(data):
    cfg_dir().mkdir(parents=True, exist_ok=True)
    target = cfg_dir()/"config.json"
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2)+"\n")
    tmp.replace(target)

def clean_name(value):
    value = "".join(c for c in value.upper() if c in FONT).strip()[:16]
    return value or "TERMINAL"

def color(r,g,b,s):
    if not sys.stdout.isatty() or os.environ.get("TERM") in ("dumb", None, ""):
        return s
    return f"\033[38;2;{r};{g};{b}m{s}{RESET}"

def blend(t):
    stops=[(20,210,235),(45,145,250),(125,95,245),(210,70,205),(250,65,145)]
    x=max(0,min(1,t))*(len(stops)-1)
    i=int(x); f=x-i; a=stops[i]; b=stops[min(i+1,len(stops)-1)]
    return tuple(round(a[j]*(1-f)+b[j]*f) for j in range(3))

def logo_lines(text):
    text=clean_name(text)
    width=len(text)*6+2
    canvas=[[" "]*width for _ in range(9)]
    offset=1
    for ch in text:
        for y,row in enumerate(FONT[ch]):
            for x,bit in enumerate(row):
                if bit=="1":
                    canvas[y+2][offset+x+2]="░"
                    canvas[y+1][offset+x+1]="▒"
                    canvas[y][offset+x]="█"
        offset += 6
    return ["".join(row).rstrip() for row in canvas]

def print_logo(text):
    lines=logo_lines(text)
    width=max(map(len,lines)) or 1
    for line in lines:
        out=[]
        for i,ch in enumerate(line):
            if ch=="█": out.append(color(*blend(i/max(1,width-1)),ch))
            elif ch=="▒": out.append(color(130,120,195,ch))
            elif ch=="░": out.append(color(85,85,145,ch))
            else: out.append(ch)
        print("".join(out))

def read_cpu():
    try:
        values=[int(x) for x in Path("/proc/stat").read_text().splitlines()[0].split()[1:]]
        return sum(values), values[3]+(values[4] if len(values)>4 else 0)
    except (OSError,ValueError,IndexError):
        return None

def cpu_percent(old,new):
    if not old or not new: return None
    total=new[0]-old[0]; idle=new[1]-old[1]
    return max(0,min(100,(1-idle/total)*100)) if total>0 else None

def memory():
    try:
        vals={}
        for line in Path("/proc/meminfo").read_text().splitlines():
            k,v=line.split(":",1); vals[k]=int(v.strip().split()[0])
        total=vals["MemTotal"]; used=total-vals.get("MemAvailable",vals.get("MemFree",0))
        return used/1048576,total/1048576,used/total*100
    except (OSError,ValueError,KeyError,ZeroDivisionError):
        return None

def disk():
    try:
        d=shutil.disk_usage("/")
        return d.used/d.total*100, d.free/(1024**3), d.total/(1024**3)
    except OSError: return None

def network():
    try:
        rx=tx=0
        for line in Path("/proc/net/dev").read_text().splitlines()[2:]:
            iface,data=line.split(":",1)
            if iface.strip()=="lo": continue
            v=data.split(); rx+=int(v[0]); tx+=int(v[8])
        return rx,tx
    except (OSError,ValueError,IndexError): return None

def local_ip():
    try:
        s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        try: s.connect(("192.0.2.1",80)); return s.getsockname()[0]
        finally: s.close()
    except OSError: return "Unavailable"

def uptime():
    try:
        sec=int(float(Path("/proc/uptime").read_text().split()[0]))
        mins,sec=divmod(sec,60); hrs,mins=divmod(mins,60); days,hrs=divmod(hrs,24)
        return (f"{days}d " if days else "")+f"{hrs}h {mins}m"
    except (OSError,ValueError,IndexError): return "Unavailable"

def bar(pct,width=22):
    if pct is None: return "·"*width+"  n/a"
    pct=max(0,min(100,pct)); filled=round(width*pct/100)
    return color(35,205,225,"█"*filled)+color(75,85,105,"░"*(width-filled))+f"  {pct:4.0f}%"

def cpu_label():
    name=platform.processor()
    if not name:
        try:
            for line in Path("/proc/cpuinfo").read_text(errors="replace").splitlines():
                if line.lower().startswith("model name") and ":" in line:
                    name=line.split(":",1)[1].strip(); break
        except OSError: pass
    return (name or "CPU information unavailable")[:52]

def render(name=None, cpu=None, net_rates=None, clear=True):
    cfg=load_cfg()
    heading=clean_name(name or cfg.get("name","terminalGlow"))
    if clear and sys.stdout.isatty():
        print("\033[2J\033[H",end="")
    print()
    print_logo(heading)
    print(color(120,155,210,"  TERMINALGLOW  /  SYSTEM OVERVIEW"))
    print(color(70,90,120,"  "+"─"*64))
    user=os.environ.get("USER","unknown"); host=platform.node() or "unknown"
    try: osname=platform.freedesktop_os_release().get("PRETTY_NAME",platform.system())
    except (AttributeError,OSError): osname=platform.system()
    shell=Path(os.environ.get("SHELL","unknown")).name
    print(f"  {color(65,205,225,'◈')}  {user}@{host:<22} {color(150,145,220,'●')} {shell}")
    print(f"  {color(65,205,225,'▣')}  {osname[:58]}")
    print(color(70,90,120,"  "+"─"*64))
    mem=memory(); d=disk()
    print(f"  {color(120,155,210,'CPU')}   {bar(cpu)}")
    print(f"  {color(120,155,210,'RAM')}   {bar(mem[2] if mem else None)}  "+(f"{mem[0]:.1f}/{mem[1]:.1f} GB" if mem else "Unavailable"))
    print(f"  {color(120,155,210,'DISK')}  {bar(d[0] if d else None)}  "+(f"{d[1]:.1f} GB free" if d else "Unavailable"))
    print(color(70,90,120,"  "+"─"*64))
    if net_rates:
        def rate(x):
            for unit in ("B/s","KB/s","MB/s","GB/s"):
                if x<1024 or unit=="GB/s": return f"{x:.1f} {unit}"
                x/=1024
        net=f"↓ {rate(net_rates[0])}   ↑ {rate(net_rates[1])}"
    else: net="Network rates available in live view"
    print(f"  {color(120,155,210,'NET')}   {local_ip():<18} {net}")
    print(f"  {color(120,155,210,'UP')}    {uptime():<18} {time.strftime('%H:%M:%S')}")
    print(color(70,90,120,"  "+"─"*64))
    print(color(125,135,165,"  Fresh screen • Live metrics are refreshed in monitor mode"))
    print()

def live_monitor():
    oldcpu=read_cpu(); oldnet=network(); oldtime=time.monotonic()
    try:
        while True:
            time.sleep(1)
            now=time.monotonic(); newcpu=read_cpu(); newnet=network()
            cp=cpu_percent(oldcpu,newcpu); rates=None; elapsed=max(.01,now-oldtime)
            if oldnet and newnet:
                rates=(max(0,newnet[0]-oldnet[0])/elapsed,max(0,newnet[1]-oldnet[1])/elapsed)
            oldcpu,oldnet,oldtime=newcpu,newnet,now
            render(cpu=cp,net_rates=rates)
            print(color(90,125,160,"  LIVE MONITOR  •  refresh 1s  •  Ctrl+C to return"))
    except KeyboardInterrupt:
        print("\n  Back to menu.")

def shell_profile():
    shell=Path(os.environ.get("SHELL","")).name
    if shell=="bash": return Path.home()/".bashrc",shell
    if shell=="zsh": return Path.home()/".zshrc",shell
    return None,shell

def replace_block(text,start,end,block):
    if start in text and end in text:
        before,tail=text.split(start,1); _,after=tail.split(end,1)
        return before.rstrip()+"\n\n"+block+"\n"+after.lstrip("\n")
    return text.rstrip()+"\n\n"+block+"\n"

def install(name=None):
    profile,shell=shell_profile()
    if profile is None:
        print("ERROR: Start Bash or Zsh, then run terminalglow --install."); return 1
    cfg=load_cfg()
    if not name: name=input(f"  Display name [{cfg.get('name','')}]: ").strip()
    cfg["name"]=clean_name(name or cfg.get("name","TERMINAL")); save_cfg(cfg)
    old=profile.read_text(errors="replace") if profile.exists() else ""
    if LEGACY_START in old and LEGACY_END in old:
        before,tail=old.split(LEGACY_START,1); _,after=tail.split(LEGACY_END,1)
        old=before.rstrip()+"\n"+after.lstrip("\n")
    backup=profile.with_name(profile.name+".terminalglow-backup")
    if not backup.exists(): backup.write_text(old)
    welcome=(START+"\nif command -v terminalglow >/dev/null 2>&1 && [ -t 1 ]; then\n"
             "  terminalglow --welcome\nfi\n"+END)
    old=replace_block(old,START,END,welcome)
    if shell=="zsh":
        prompt=(PROMPT_START+"\n"
                "PROMPT=$'%F{cyan}╭─%f %F{blue}%n@%m%f %F{magenta}%~%f\\n%F{cyan}╰─❯%f '\n"
                "RPROMPT='%F{8}%*%f'\n"+PROMPT_END)
    else:
        prompt=(PROMPT_START+"\n"
                "if [[ $- == *i* ]]; then\n"
                "  PS1='\\[\\e[38;5;45m\\]╭─\\[\\e[38;5;39m\\]\\u@\\h\\[\\e[38;5;141m\\]:\\w\\[\\e[0m\\]\\n\\[\\e[38;5;45m\\]╰─❯\\[\\e[0m\\] '\n"
                "fi\n"+PROMPT_END)
    old=replace_block(old,PROMPT_START,PROMPT_END,prompt)
    profile.write_text(old)
    print(f"Installed for {shell} in {profile}. Saved heading: {cfg['name']}")
    print("Open a new terminal to see the welcome screen and Modern Gradient prompt.")
    return 0

def uninstall():
    changed=False
    for filename in (".bashrc",".zshrc"):
        p=Path.home()/filename
        if not p.exists(): continue
        old=p.read_text(errors="replace"); new=old
        for a,b in ((START,END),(PROMPT_START,PROMPT_END),(LEGACY_START,LEGACY_END)):
            if a in new and b in new:
                before,tail=new.split(a,1); _,after=tail.split(b,1)
                new=before.rstrip()+"\n"+after.lstrip("\n")
        if new!=old:
            p.write_text(new); print(f"Removed managed settings from {p}"); changed=True
    if not changed: print("No terminalGlow shell settings found.")
    print("Backups and saved display name were kept.")
    return 0

def menu():
    while True:
        print(color(40,190,230,"\n  terminalGlow"))
        print("  [1] Generate 3D-style name")
        print("  [2] Live system dashboard")
        print("  [3] Preview welcome screen")
        print("  [4] Install automatic welcome + prompt")
        print("  [5] Uninstall welcome + prompt")
        print("  [6] Change saved display name")
        print("  [0] Exit")
        try: choice=input("\n  Select an option: ").strip()
        except (EOFError,KeyboardInterrupt): print(); return
        if choice=="1":
            text=input("  Enter name or text: ").strip()
            if text: print_logo(text)
        elif choice=="2": live_monitor()
        elif choice=="3":
            name=input(f"  Preview name [{load_cfg().get('name','terminalGlow')}]: ").strip()
            render(name or None)
        elif choice=="4": install()
        elif choice=="5": uninstall()
        elif choice=="6":
            cfg=load_cfg(); name=input("  New display name: ").strip()
            if name: cfg["name"]=clean_name(name); save_cfg(cfg); print("Saved:",cfg["name"])
        elif choice=="0": return
        else: print("Choose a number from 0 to 6.")

def main():
    p=argparse.ArgumentParser(description="Personalized terminal welcome screen and live system dashboard")
    p.add_argument("--welcome",action="store_true",help="show saved welcome screen")
    p.add_argument("--name",help="override heading")
    p.add_argument("--install",action="store_true",help="install shell welcome and prompt")
    p.add_argument("--uninstall",action="store_true",help="remove shell welcome and prompt")
    p.add_argument("--monitor",action="store_true",help="show live system dashboard")
    a=p.parse_args()
    if a.welcome: render(a.name); return 0
    if a.install: return install(a.name)
    if a.uninstall: return uninstall()
    if a.monitor: live_monitor(); return 0
    menu(); return 0

if __name__=="__main__":
    raise SystemExit(main())
