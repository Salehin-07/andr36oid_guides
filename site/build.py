#!/usr/bin/env python3
"""Builds docs/ from the andr36oid wiki and READMEs.  Usage: python3 site/build.py
Needs: git, pip install markdown-it-py"""
import json, re, html, pathlib, subprocess, tempfile
from markdown_it import MarkdownIt

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT, SRC = ROOT/"docs", pathlib.Path(tempfile.mkdtemp())
GH = "https://github.com/andr36oid/"
for name, repo in {"wiki":"andr36oid_guides.wiki","org":".github","flasher":"andr36oid_sdflasher",
        "hotfixes":"hotfixes","dtb":"opendtbvault","build":"docker_build","clone":"clone_issue_tracker",
        "issues":"issue_tracker","kernel":"kernel-releases","r36s":"android_device_gameconsole_r36s"}.items():
    subprocess.run(["git","clone","-q","--depth","1",GH+repo+".git",str(SRC/name)], check=True)

WIKI = GH+"andr36oid_guides/wiki"
def wiki(start):
    f = next((SRC/"wiki").glob(start+"*.md"))
    return f.read_text(), WIKI+"/"+f.stem
def readme(repo, name, path="README.md"):
    return (SRC/name/path).read_text(), f"{GH}{repo}"

# group, slug, title, (markdown, source)
INSTALL = """The SD flasher downloads the right image and writes it for you.

1. [Download the SD flasher](https://github.com/andr36oid/andr36oid_sdflasher/releases) for Windows, macOS, Linux or Android.
2. Put a microSD card in a card reader. A new install erases the card, so copy off anything you need.
3. Open the flasher, pick your console and screen, and let it write and verify the card.
4. Put the card in the console and turn it on. Complete the first setup.
5. Only then add [hotfixes](hotfixes.html), if any are listed for your release.

Coming from a release older than October 2026? Read [Upgrade an old card](upgrade.html) first.
From the October 2026 release, flash fresh and back up your saves first: the card layout changed.

Unsure which board you have? See [Supported consoles](consoles.html)."""
def consoles():
    t,_ = readme("", "r36s", "BOOT/Experimental/README.txt")
    n,_ = readme("", "r36s", next(p for p in ["BOOT/Devices/README.txt","BOOT/README.txt"] if (SRC/"r36s"/p).exists()))
    md = ("andr36oid aims to support any RK3326 device that boots from SD and has at least 1 GB of RAM. "
      "The R36S, R36S Plus, R46H and R50S are the main targets. Clones use experimental device trees, "
      "and many are untested.\n\nCheck the marking on your mainboard before you pick a profile: two consoles "
      "sold under one name can differ inside.\n\n## Other consoles\n\n```text\n"+n+"\n```\n\n## Experimental boards\n\n```text\n"+t+"\n```")
    return md, GH+"android_device_gameconsole_r36s"
about = readme(".github","org","profile/README.md")
about = (about[0].replace("(CIP)[https://cip-project.org/]","[CIP](https://cip-project.org/)"), about[1])
PAGES = [
 ("Start","about","What is andr36oid",about),
 ("Start","install","Install",(INSTALL,WIKI)),
 ("Start","consoles","Supported consoles",consoles()),
 ("Start","flasher","SD flasher",readme("andr36oid_sdflasher","flasher")),
 ("Start","manual-install","Install without the flasher",wiki("Installing-without")),
 ("Update","hotfixes","Hotfixes",readme("hotfixes","hotfixes")),
 ("Update","upgrade","Upgrade an old card",wiki("Upgrading")),
 ("Update","december-2026","December 2026 release",wiki("December-2026")),
 ("Update","october-2026","October 2026 release",wiki("October-2026")),
 ("eMMC","emmc-install","Install to eMMC",wiki("Installing-andr36oid-to-eMMC")),
 ("eMMC","emmc-update","Update an eMMC install",wiki("Updating-an-eMMC")),
 ("Fix a problem","no-audio","No audio on a clone",wiki("HELP!-No-audio")),
 ("Fix a problem","joystick","Inverted joystick",wiki("HELP!-My-joystick")),
 ("Fix a problem","performance","Games run slowly",wiki("HELP!-My-retrogames")),
 ("Fix a problem","fps-counter","Wrong FPS counter",wiki("HELP!-The-FPS")),
 ("Fix a problem","report","Report a problem",readme("issue_tracker","issues")),
 ("Fix a problem","report-clone","Report a clone problem",readme("clone_issue_tracker","clone")),
 ("Develop","build","Build from source",("> This Docker setup targets the R36S LineageOS 18.1 trees and may lag behind current releases.\n\n"+readme("","build")[0], GH+"docker_build")),
 ("Develop","kernel-updates","Kernel updates",readme("kernel-releases","kernel")),
 ("Develop","device-trees","Device tree vault",readme("opendtbvault","dtb")),
]

md = MarkdownIt("commonmark",{"html":False}).enable(["table","strikethrough"])
def slugify(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
def render(text):
    seen = {}
    def anchor(m):
        s = slugify(re.sub("<.*?>","",m[2])) or "section"
        seen[s] = seen.get(s,0)+1
        return f'<h{m[1]} id="{s if seen[s]==1 else f"{s}-{seen[s]}"}">{m[2]}</h{m[1]}>'
    h = re.sub(r"<h([1-6])>(.*?)</h\1>", anchor, md.render(text))
    return h.replace("<table>",'<div class="scroll"><table>').replace("</table>","</table></div>")

def nav(cur):
    out, last = "", None
    for g,s,t,_ in PAGES:
        if g!=last: out += f"<h2>{g}</h2>"; last=g
        out += f'<a href="{s}.html"{" aria-current=page" if s==cur else ""}>{t}</a>'
    return out

def page(slug,title,body):
    return f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} | andr36oid docs</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:wght@400;600;800&display=swap">
<link rel="stylesheet" href="style.css">
<header><a class="brand" href="index.html">andr36oid</a>
<input id="q" type="search" placeholder="Search the docs" aria-label="Search the docs">
<button id="menu" aria-expanded="false">Menu</button><ul id="hits" hidden></ul></header>
<div class="wrap"><nav>{nav(slug)}</nav><main>{body}</main></div>
<script src="search-index.js"></script><script src="app.js"></script>'''

OUT.mkdir(exist_ok=True)
for f in ("style.css","app.js"): (OUT/f).write_text((ROOT/"site"/f).read_text())
index = []
for i,(g,s,t,(text,source)) in enumerate(PAGES):
    text = re.sub(r"\A\s*# .*\n","",text)
    body = f"<h1>{t}</h1>"+render(text)+f'<p class="src"><a href="{source}">View the source on GitHub</a></p><div class="pager" aria-label="Pages">'
    for j,cls,label in ((i-1,"prev","Previous"),(i+1,"next","Next")):
        if 0<=j<len(PAGES): body += f'<a class="{cls}" rel="{cls}" href="{PAGES[j][1]}.html"><small>{label}</small><b>{PAGES[j][2]}</b></a>'
    (OUT/f"{s}.html").write_text(page(s,t,body+"</div>"))
    index.append({"u":s+".html","t":t,"x":re.sub(r"\s+"," ",html.unescape(re.sub("<.*?>"," ",render(text))))})

home = '''<section class="hero"><div><h1>Android for the R36S and its clones</h1>
<p>andr36oid is Android 11 firmware for RK3326 handhelds, with a controller-first interface and Linux game systems on the same card.</p>
<p><a class="btn" href="install.html">Install andr36oid</a> <a class="btn ghost" href="consoles.html">Check your console</a></p></div>
<div class="device">
<div class="bezel"><div class="screen" data-os="android">
<div class="bar"><b id="os">Android</b><span>640 × 480</span></div>
<ul class="view android"><li>RetroArch</li><li>PPSSPP</li><li>Flycast</li><li>Music</li><li>Files</li><li>Settings</li></ul>
<ul class="view linux"><li>Game Boy Advance</li><li>Nintendo 64</li><li>PlayStation</li><li>PSP</li><li>Dreamcast</li><li>Ports</li></ul>
<p id="desc" aria-live="polite">Apps and emulators, built for buttons.</p></div></div>
<div class="pad">
<div class="dpad"><button data-move="-3" aria-label="Up"></button><button data-move="-1" aria-label="Left"></button><button data-move="1" aria-label="Right"></button><button data-move="3" aria-label="Down"></button></div>
<div class="abxy" aria-hidden="true"><i>X</i><i>Y</i><i>A</i><i>B</i></div>
<span class="stick" aria-hidden="true"></span><button id="start">Start</button><span class="stick" aria-hidden="true"></span>
</div>
<div class="seg" role="group" aria-label="Choose what the console shows"><button data-os="android" aria-pressed="true">Android</button><button data-os="linux" aria-pressed="false">Linux games</button></div>
</div></section>
<h2>What do you need?</h2><ul class="tasks"><li><a href="install.html"><b>Set up a new card</b><span>Flash andr36oid with the SD flasher</span></a></li><li><a href="hotfixes.html"><b>Apply a hotfix</b><span>Fix a bug without reflashing</span></a></li><li><a href="no-audio.html"><b>Fix silent audio</b><span>Speaker and headphone help for clones</span></a></li><li><a href="emmc-install.html"><b>Install to eMMC</b><span>Boot from built-in storage</span></a></li><li><a href="december-2026.html"><b>See what’s new</b><span>The December 2026 release</span></a></li><li><a href="report.html"><b>Report a problem</b><span>Send logs to the team</span></a></li></ul>
<p>Questions? Join the <a href="https://t.me/andr36oid">Telegram group</a> or browse the <a href="https://github.com/andr36oid">source code</a>.</p>'''
(OUT/"index.html").write_text(page("","Home",home))
(OUT/"search-index.js").write_text("const INDEX="+json.dumps(index,ensure_ascii=False)+";")
(OUT/".nojekyll").write_text("")
print(len(PAGES)+1,"pages built")
