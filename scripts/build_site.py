#!/usr/bin/env python3
"""Generate the static site (site/index.html) from data/entries.json.
Self-contained single page, bilingual zh/en: embedded data, client-side search/filter. No dependencies."""
import json, os, glob

BASE = os.path.join(os.path.dirname(__file__), "..")
data = json.load(open(os.path.join(BASE, "data", "entries.json")))

def loadj(p, default=None):
    full = os.path.join(BASE, "data", "i18n", p)
    return json.load(open(full)) if os.path.exists(full) else default

# ---- translations (written by i18n subagents; tolerate absence) ----
trB = {}
for f in ("i18n-out-B1.json", "i18n-out-B2.json"):
    d = loadj(f)
    if d: trB.update(d)
for f in sorted(glob.glob(os.path.join(BASE, "data", "i18n", "i18n-out-D*.json"))):
    trB.update(json.load(open(f)))
trC = loadj("i18n-out-C.json") or {"skills": {}, "plugins": {}}
trA = loadj("i18n-out-A.json") or {}

# slim payload for embedding
mcps = []
for e in data["mcps"]:
    tr = trB.get(e["id"], {})
    mcps.append({k: e.get(k) for k in
        ("id","title","stars","keyless","verdict","scenarios","zh","warning","skipReason","install",
         "cmd","envs","remote","launch")} | {
        "tools": (e.get("verified") or {}).get("tools"),
        "desc": e.get("description_en","")[:200],
        "enz": tr.get("zh",""), "enw": tr.get("warning",""), "ens": tr.get("skipReason",""),
    })
repos = []
for r in data["skillRepos"]:
    tr = trC.get("skills", {}).get(r["repo"], {})
    repos.append({"repo": r["repo"], "installs": r["installs_total"], "count": len(r["skills"]),
        "verdict": r["verdict"], "zh": r["zh"], "warning": r["warning"],
        "scenarios": r.get("scenarios",[]), "official": r["official"],
        "top": [s["name"] for s in r["skills"][:8]],
        "enz": tr.get("zh",""), "enw": tr.get("warning","")})
plugins = []
for p in data["plugins"]:
    tr = trC.get("plugins", {}).get(p["package"], {})
    plugins.append({"package": p["package"], "short": p["short"], "name": p["name"], "kind": p["kind"],
        "zh": p["zh"], "en": p.get("en",""), "verdict": p["verdict"], "note": p.get("note",""),
        "install": p["install"], "enNote": tr.get("note","")})
guide = json.load(open(os.path.join(BASE, "data", "guide.json")))
onboarding = json.load(open(os.path.join(BASE, "data", "onboarding.json")))
payload = json.dumps({"mcps": mcps, "skillRepos": repos, "conflictGroups": data["conflictGroups"],
    "guide": guide["sections"], "onboarding": onboarding["sections"],
    "guideEn": (trA.get("guide") or []), "onboardingEn": (trA.get("onboarding") or []),
    "plugins": plugins, "stats": data["stats"], "generated": data["generated"]}, ensure_ascii=False, separators=(",",":"))

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Oh My Magpie — magpie 插件/MCP/技能选择指南</title>
<meta name="description" content="478 MCPs, 772 skills, 140 plugins for magpie, each evaluated in plain Chinese and English: what it does, who should install it, which are traps; install commands where we verified them.">
<link rel="canonical" href="https://johnwangggg.github.io/oh-my-magpie/">
<meta name="theme-color" content="#0a0e14">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Oh My Magpie">
<meta property="og:title" content="Oh My Magpie — magpie 插件/MCP/技能选择指南">
<meta property="og:description" content="478 MCPs, 772 skills, 140 plugins for magpie, each evaluated in plain Chinese and English.">
<meta property="og:url" content="https://johnwangggg.github.io/oh-my-magpie/">
<meta property="og:image" content="https://johnwangggg.github.io/oh-my-magpie/screenshots/hero.png">
<meta name="twitter:card" content="summary_large_image">
<style>
:root{
--bg:#0a0e14;--panel:#11161f;--panel2:#171e29;--border:#232b38;--border2:#2e3948;
--text:#e8eef6;--dim:#8b98ab;--dim2:#5c6a7e;
--accent:#ff8c5a;--accent2:#ffb179;
--green:#3fb950;--blue:#58a6ff;--amber:#e0a82e;--red:#f85149;--gray:#6e7681;
--shadow:0 8px 24px rgba(0,0,0,.35)
}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--text);font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;line-height:1.65;-webkit-font-smoothing:antialiased}
.wrap{max-width:1140px;margin:0 auto;padding:0 20px}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}

/* ===== hero ===== */
.hero{position:relative;overflow:hidden;padding:64px 0 40px;text-align:center}
.hero::before{content:"";position:absolute;inset:0;
background:radial-gradient(600px 240px at 50% -40px,rgba(255,140,90,.18),transparent 70%),
radial-gradient(500px 200px at 80% 0,rgba(88,166,255,.08),transparent 70%);
pointer-events:none}
.hero-in{position:relative}
.hero h1{font-size:2.6em;font-weight:800;letter-spacing:-.5px;margin-bottom:10px}
.hero h1 .oh{background:linear-gradient(120deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
.hero .sub{color:var(--dim);max-width:620px;margin:0 auto;font-size:.98em}
.hero .sub b{color:var(--text);font-weight:600}
.tagline{display:inline-flex;align-items:center;gap:6px;background:var(--panel);border:1px solid var(--border);
border-radius:999px;padding:4px 14px;font-size:.75em;color:var(--dim);margin-bottom:18px}
.tagline i{width:6px;height:6px;border-radius:50%;background:var(--green);display:inline-block}
.stats{display:flex;gap:14px;justify-content:center;margin-top:26px;flex-wrap:wrap}
.stat{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:12px 22px;min-width:104px;
transition:.2s}
.stat:hover{border-color:var(--border2);transform:translateY(-2px)}
.stat b{font-size:1.5em;display:block;background:linear-gradient(120deg,var(--accent),var(--accent2));
-webkit-background-clip:text;background-clip:text;color:transparent;font-variant-numeric:tabular-nums}
.stat span{color:var(--dim);font-size:.78em}

/* ===== sticky bar ===== */
.stickybar{position:sticky;top:0;z-index:50;background:rgba(10,14,20,.85);backdrop-filter:blur(14px);
border-bottom:1px solid var(--border)}
.bar-in{display:flex;align-items:center;gap:14px;padding:10px 20px;flex-wrap:wrap}
.brand{font-weight:800;font-size:.95em;white-space:nowrap}
.brand .oh{color:var(--accent)}
.tabs{display:flex;gap:2px;background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:3px}
.tab{padding:6px 14px;cursor:pointer;color:var(--dim);border-radius:7px;font-size:.86em;transition:.15s;white-space:nowrap}
.tab:hover{color:var(--text)}
.tab.active{color:#fff;background:linear-gradient(120deg,var(--accent),#f0703f);font-weight:600}
#search{flex:1;min-width:160px;background:var(--panel);border:1px solid var(--border);border-radius:9px;
padding:8px 14px;color:var(--text);font-size:.9em;transition:.15s}
#search:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px rgba(255,140,90,.15)}
#search::placeholder{color:var(--dim2)}

/* ===== scenarios & filters ===== */
nav.scenarios{display:flex;gap:8px;flex-wrap:wrap;margin:22px 0 14px}
.scen{background:transparent;border:1px solid var(--border);border-radius:999px;padding:6px 16px;cursor:pointer;
transition:.15s;font-size:.85em;color:var(--dim)}
.scen:hover{border-color:var(--accent);color:var(--text)}
.scen.active{background:rgba(255,140,90,.12);border-color:var(--accent);color:var(--accent2);font-weight:600}
nav.size{margin:-6px 0 12px}
nav.size .scen{font-size:.78em;padding:4px 12px}
.stagrow{display:flex;gap:6px;flex-wrap:wrap;margin:7px 0 0}
.stag{font-size:.72em;border:1px solid var(--border);border-radius:999px;padding:2px 9px;color:var(--dim);cursor:pointer;transition:.15s}
.stag:hover{border-color:var(--accent);color:var(--accent2)}
#pickbar{position:fixed;left:50%;transform:translateX(-50%);bottom:18px;z-index:70;display:none;gap:8px;align-items:center;
background:var(--panel2);border:1px solid var(--border2);border-radius:999px;padding:8px 14px;box-shadow:0 10px 34px rgba(0,0,0,.55);font-size:.82em}
#pickbar .pk{color:var(--accent2);border-color:var(--accent)}
#pickbar .pkdim{color:var(--dim)}
.badge.pick{padding:0 7px;cursor:pointer;display:inline-flex;align-items:center;border:1px solid var(--border2)}
.pickbox{appearance:none;width:13px;height:13px;margin:0;cursor:pointer;border:1.5px solid var(--border2);
border-radius:4px;background:transparent;display:grid;place-content:center;transition:.15s}
.pickbox:hover{border-color:var(--accent)}
.pickbox:checked{background:var(--accent);border-color:var(--accent)}
.pickbox:checked::after{content:"";width:7px;height:4px;border-left:2px solid #0a0e14;border-bottom:2px solid #0a0e14;transform:rotate(-45deg) translateY(-1px)}
.card.picked{outline:1px solid var(--accent);outline-offset:-1px}
.scen.dead,.fbtn.dead{opacity:.32;cursor:default}
.scen.dead:hover{border-color:var(--border);color:var(--dim)}
.fbtn.dead:hover{color:var(--dim);border-color:var(--border)}
.toolbar{display:flex;gap:10px;margin:0 0 6px;flex-wrap:wrap;align-items:center}
.fbtns{display:flex;gap:6px;flex-wrap:wrap}
.fbtn{background:transparent;border:1px solid var(--border);border-radius:999px;padding:4px 13px;cursor:pointer;
font-size:.8em;color:var(--dim);transition:.15s}
.fbtn:hover{color:var(--text);border-color:var(--border2)}
.fbtn.active{color:var(--text);border-color:var(--accent);background:rgba(255,140,90,.1)}
.fbtn.v-recommended.active{border-color:var(--green);background:rgba(63,185,80,.12);color:var(--green)}
.fbtn.v-optional.active{border-color:var(--blue);background:rgba(88,166,255,.12);color:var(--blue)}
.fbtn.v-caution.active{border-color:var(--amber);background:rgba(224,168,46,.12);color:var(--amber)}
.fbtn.v-skip.active{border-color:var(--red);background:rgba(248,81,73,.12);color:var(--red)}
.countline{color:var(--dim2);font-size:.8em;margin:4px 0 14px}
.countline b{color:var(--dim)}

/* ===== cta & legend ===== */
.ctas{display:flex;gap:12px;justify-content:center;margin-top:24px;flex-wrap:wrap}
.cta{display:inline-block;border:1px solid var(--border2);border-radius:10px;padding:9px 20px;
color:var(--text);text-decoration:none;font-size:.9em;transition:.15s;background:var(--panel)}
.cta:hover{border-color:var(--accent);transform:translateY(-2px)}
.cta.primary{background:linear-gradient(120deg,var(--accent),#f0703f);border-color:transparent;color:#fff;font-weight:600}
.cta.primary:hover{filter:brightness(1.1)}
.legend{color:var(--dim2);font-size:.76em;margin:2px 0 4px}
.legend .lg{font-weight:600;padding:0 2px}
.legend .lg.g{color:var(--green)}.legend .lg.b{color:var(--blue)}.legend .lg.a{color:var(--amber)}.legend .lg.r{color:var(--red)}

/* ===== notice ===== */
.notice{display:flex;gap:10px;background:rgba(224,168,46,.07);border:1px solid rgba(224,168,46,.3);
border-radius:10px;padding:10px 14px;font-size:.82em;color:#e3b341;margin:16px 0;line-height:1.6}
.notice code{background:rgba(0,0,0,.3);border-radius:4px;padding:1px 5px;font-size:.92em}

/* ===== cards ===== */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:16px;padding-bottom:48px}
.card{position:relative;background:var(--panel);border:1px solid var(--border);border-radius:14px;padding:18px;
display:flex;flex-direction:column;gap:9px;transition:.18s;overflow:hidden}
.card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--gray);opacity:.5}
.card.vl-recommended::before{background:var(--green);opacity:1}
.card.vl-caution::before{background:var(--amber);opacity:1}
.card.vl-skip::before{background:var(--red);opacity:1}
.card.vl-optional::before{background:var(--blue);opacity:.7}
.card:hover{border-color:var(--border2);transform:translateY(-3px);box-shadow:var(--shadow)}
.card.vl-recommended{background:linear-gradient(180deg,rgba(63,185,80,.05),transparent 40%),var(--panel)}
.ctop{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}
.ctitle{font-weight:700;font-size:1.02em;overflow-wrap:anywhere;letter-spacing:-.2px}
.stars{color:var(--dim);font-size:.78em;white-space:nowrap;font-variant-numeric:tabular-nums}
.badges{display:flex;gap:6px;flex-wrap:wrap}
.badge{font-size:.7em;padding:2px 9px;border-radius:999px;font-weight:600;letter-spacing:.2px}
.badge.v-recommended{color:#7ee787;background:rgba(63,185,80,.14)}
.badge.v-optional{color:#79c0ff;background:rgba(88,166,255,.13)}
.badge.v-caution{color:#e3b341;background:rgba(224,168,46,.14)}
.badge.v-skip{color:#ff9492;background:rgba(248,81,73,.13)}
.badge.v-uncurated{color:var(--dim);background:rgba(110,118,129,.13)}
.badge.v-duplicate{color:var(--dim);background:rgba(110,118,129,.13);text-decoration:line-through}
.badge.keyless{color:#7ee787;background:rgba(35,134,54,.18)}
.badge.needkey{color:#e3b341;background:rgba(158,106,3,.18)}
.badge.tools{color:var(--dim);background:rgba(110,118,129,.15);font-weight:400}
.zh{font-size:.9em;line-height:1.6}
.en{color:var(--dim2);font-size:.76em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.warn{background:rgba(224,168,46,.08);border:1px solid rgba(224,168,46,.35);border-radius:8px;padding:7px 11px;font-size:.79em;color:#e3b341;line-height:1.5}
.skipr{background:rgba(248,81,73,.08);border:1px solid rgba(248,81,73,.35);border-radius:8px;padding:7px 11px;font-size:.79em;color:#ff9492;line-height:1.5}
.install{margin-top:auto;background:#070a0f;border:1px solid var(--border);border-radius:8px;padding:8px 10px;
font-size:.73em;display:flex;gap:8px;align-items:center;transition:.15s}
.install:hover{border-color:var(--border2)}
.install code{flex:1;overflow-x:auto;white-space:nowrap;color:#a5d6ff;scrollbar-width:none}
.install code::-webkit-scrollbar{display:none}
.cinfo{margin-top:auto;display:flex;flex-direction:column;gap:5px;font-size:.73em;color:var(--dim)}
.cinfo span{display:flex;gap:6px;align-items:baseline;min-width:0}
.cinfo code{background:#070a0f;border:1px solid var(--border);border-radius:5px;padding:1px 6px;
color:#9fb4cc;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.unv{font-size:.9em;border:1px solid var(--border2);border-radius:4px;color:var(--dim2);
padding:1px 5px;flex-shrink:0;white-space:nowrap}
.copy{background:var(--panel2);border:1px solid var(--border2);border-radius:6px;color:var(--text);
padding:4px 12px;cursor:pointer;font-size:1em;white-space:nowrap;transition:.15s;flex-shrink:0}
.copy:hover{border-color:var(--accent);color:var(--accent2)}

/* ===== sections (guide/plugins/conflicts) ===== */
section.conflicts{margin:8px 0 40px}
.cgroup{background:var(--panel);border:1px solid var(--border);border-radius:14px;padding:20px;margin-bottom:14px}
.cgroup h3{font-size:1em;margin-bottom:6px;color:var(--amber)}
.cgroup p{font-size:.9em;color:var(--dim)}
.cgroup a{color:var(--accent2);text-decoration:none}
.cgroup a:hover{text-decoration:underline}
.gitem{border-top:1px solid var(--border);padding:14px 0}
.gitem:first-of-type{border-top:none;padding-top:4px}
.gtitle{font-weight:700;margin-bottom:5px;font-size:.97em}
.gzh{font-size:.9em;margin-bottom:7px;color:#c9d4e3;line-height:1.65}
.gnote{font-size:.85em;color:#e3b341;margin-bottom:6px}
pitem{border-top:1px solid var(--border)}
h2.sec{margin:0 0 6px;font-size:1.15em;font-weight:700;letter-spacing:-.3px}
h2.sec small{color:var(--dim);font-weight:400;font-size:.65em;margin-left:8px}
.secintro{color:var(--dim);font-size:.88em;margin-bottom:10px}
.pitem{border-top:1px solid var(--border);padding:12px 0}
.pitem:first-of-type{border-top:none}
.phead{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.pname{font-weight:700;font-size:.95em}
.pkg{color:var(--dim2);font-size:.75em;font-family:ui-monospace,monospace}

/* ===== misc ===== */
footer{border-top:1px solid var(--border);padding:28px 0;color:var(--dim2);font-size:.82em;text-align:center;line-height:1.8}
footer a{color:var(--dim);text-decoration:none}
footer a:hover{color:var(--accent2)}
.empty{color:var(--dim);text-align:center;padding:48px;grid-column:1/-1;font-size:.95em}
.morewrap{grid-column:1/-1;text-align:center;padding:18px 0}
.fadein{animation:fadein .3s ease}
@keyframes fadein{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.backtop{position:fixed;right:22px;bottom:22px;width:40px;height:40px;border-radius:50%;background:var(--panel2);
border:1px solid var(--border2);color:var(--dim);cursor:pointer;display:none;align-items:center;justify-content:center;
font-size:1.1em;z-index:60;transition:.15s}
.backtop:hover{color:var(--accent2);border-color:var(--accent)}
@media(max-width:640px){
.hero{padding:44px 0 28px}
.hero h1{font-size:1.8em}
.grid{grid-template-columns:1fr}
.brand{display:none}
.tabs{overflow-x:auto;max-width:100%}
.stats{gap:8px}.stat{padding:8px 14px;min-width:86px}
}

/* ===== lang toggle ===== */
.langsw{display:flex;border:1px solid var(--border2);border-radius:8px;overflow:hidden;flex-shrink:0}
.langsw button{background:transparent;border:none;color:var(--dim);padding:6px 10px;cursor:pointer;font-size:.8em;transition:.15s}
.langsw button.active{background:var(--panel2);color:var(--text);font-weight:600}
</style>
</head>
<body>
<header class="hero"><div class="wrap hero-in">
<div class="tagline"><i></i><span data-i18n="tagline"></span></div>
<h1><span class="oh">Oh My</span> Magpie</h1>
<p class="sub" data-i18n-html="subtitle"></p>
<div class="stats">
<div class="stat"><b>__ST_MCP__</b><span data-i18n="stMcp"></span></div>
<div class="stat"><b>__ST_CUR__</b><span data-i18n="stCur"></span></div>
<div class="stat"><b>__ST_REC__</b><span data-i18n="stRec"></span></div>
<div class="stat"><b>__ST_SKILLS__</b><span data-i18n="stSkills"></span></div>
<div class="stat"><b>140</b><span data-i18n="stPlugins"></span></div>
</div>
<div class="ctas">
<a class="cta primary" href="#top" onclick="goTab(event,'onboarding')" data-i18n="ctaOnboard"></a>
<a class="cta" href="#top" onclick="filterRec(event)" data-i18n="ctaRec"></a>
<a class="cta" href="https://github.com/JohnWangggg/oh-my-magpie" target="_blank">GitHub ↗</a>
</div>
</div></header>
<div class="stickybar"><div class="wrap bar-in">
<span class="brand"><span class="oh">Oh My</span> Magpie</span>
<div class="tabs">
<div class="tab active" data-tab="onboarding" data-i18n="tabOnboarding"></div>
<div class="tab" data-tab="mcp" data-i18n="tabMcp"></div>
<div class="tab" data-tab="skills" data-i18n="tabSkills"></div>
<div class="tab" data-tab="plugins" data-i18n="tabPlugins"></div>
<div class="tab" data-tab="guide" data-i18n="tabGuide"></div>
<div class="tab" data-tab="conflicts" data-i18n="tabConflicts"></div>
</div>
<input id="search" data-i18n-ph="searchPh">
<div class="langsw"><button id="langZh" onclick="setLang('zh')">中文</button><button id="langEn" onclick="setLang('en')">EN</button></div>
</div></div>
<div class="wrap">
<div class="notice"><span>💡</span><span data-i18n-html="notice"></span></div>
<nav class="scenarios" id="scenNav"></nav>
<nav class="scenarios size" id="sizeNav"></nav>
<div class="toolbar">
<div class="fbtns" id="verdictBtns"></div>
<div class="fbtns" id="keylessBtns">
<button class="fbtn" data-keyless="true" data-i18n="keyless"></button>
<button class="fbtn" data-keyless="false" data-i18n="needkey"></button>
</div>
</div>
<div class="legend" id="legend" data-i18n-html="legend"></div>
<div class="countline" id="countline"></div>
<div class="grid" id="grid"></div>
<div id="pickbar"></div>
<section class="conflicts" id="conflictSec" style="display:none">
<h2 class="sec" data-i18n="conflictTitle"></h2>
<div id="conflictList"></div>
</section>
</div>
<footer><div class="wrap" data-i18n-html="footer"></div></footer>
<button class="backtop" id="backtop" data-i18n-title="backtop">↑</button>
<script>
const DATA = __PAYLOAD__;
const STR = {
zh:{
tagline:"非官方社区项目 · 头部条目经实机验证",
subtitle:'magpie 商店的 <b>478 个 MCP</b>、<b>772 个技能</b>、<b>140 个插件</b>，我们逐条评估完毕。<br>每个是干嘛的、谁该装、哪些是坑——中文人话。<br>实机验证过的附安装命令，其余的标明启动包与缺哪些环境变量。',
stMcp:"MCP 条目",stCur:"已逐条评估",stRec:"精选推荐",stSkills:"技能",stPlugins:"插件",
ctaOnboard:"🚀 三分钟看懂 magpie",ctaRec:"★ 只看精选推荐",
tabOnboarding:"新手必读",tabMcp:"MCP 服务器",tabSkills:"技能仓库",tabPlugins:"插件",tabGuide:"设置与路由",tabConflicts:"冲突避坑",
searchPh:"搜索名称 / 描述…（按 / 聚焦）",keyless:"免Key",needkey:"需Key",
notice:'复制命令前确认 <code>magpie</code> 已加入 PATH（App 内 Settings › About › Command line），否则用 <code>/Applications/magpie.app/Contents/MacOS/magpie</code> 替代。<code>agents=</code> 按你实际用的 Agent 增减。',
legend:'徽章含义：<span class="lg g">推荐</span> 几乎人人都该装 · <span class="lg b">按需</span> 特定人群有用 · <span class="lg a">有坑</span> 有用但要注意 · <span class="lg r">不推荐</span> 别装',
conflictTitle:"冲突组：这些别同时开",
footer:'数据生成于 __GEN2__ · 头部条目经实机验证（macOS · magpie 0.1.4987），长尾条目为经验判断 · 非官方社区项目，与 usemagpie.ai 无隶属关系<br>star 数为目录收录时 GitHub 数据 · 免Key 指无需 API Key/账号即可使用 · <a href="https://github.com/JohnWangggg/oh-my-magpie" target="_blank">GitHub 仓库</a>',
backtop:"回到顶部",copy:"复制",copied:"✓ 已复制",empty:"没有匹配的条目",
unverified:"未验证",launchPkg:"启动包：",needEnv:"需要环境变量：",remoteAddr:"远程地址：",
countTpl:(n,rec,limit)=>`共 <b>${n}</b> 条${rec?`，其中推荐 <b>${rec}</b> 条`:""}${n>limit?`，已显示 <b>${limit}</b> 条`:""}`,
more:"再显示 200 条",pickCopy:"复制全部安装命令",pickClear:"清空",pickAll:n=>`全选当前 ${n} 条`,pickCount:n=>`已选 ${n} 条`,pickOut:n=>`其中 ${n} 条不在当前筛选内`,pickCopied:"已复制 ✓",
v:{recommended:"推荐",optional:"按需",caution:"有坑",skip:"不推荐",uncurated:"未评估",duplicate:"重复"},
scen:[["all","✨ 全部"],["general","🧰 通用必备"],["ios","🍎 iOS/macOS"],["frontend","🎨 前端"],["research","📚 论文/调研"],["multi-provider","🔀 多供应商"],["reverse","🔓 逆向/安全"],["devops","⚙️ 运维部署"],["database","🗄️ 数据库"],["writing","✍️ 写作"],["productivity","📅 效率办公"],["video","🎬 视频"],["marketing","📣 营销"]],
size:[["all","📦 全部规模"],["big","🏗 合集 20+ 技能"],["mid","🧩 中型 5–19"],["single","🔹 单技能"]],
pkind:{middleware:["中间件","在每个请求上运行——改模型名、注入提示词、裁历史、拒请求。权力最大，只装看得懂的"],tools:["工具","给所有 Agent 增加 MCP 工具，经 /mcp/magpie/tools 入口调用"],page:["页面","在 magpie 窗口里加一个页面 tab"],agent:["Agent 桥接","把 magpie 不认识的 Agent 接入网关，用了对应 Agent 才需要装"],provider:["供应商桥接","登录第三方服务变成供应商。用了这个服务才装，不用就是死重"]},
toolsBadge:n=>`实测 ${n} 工具`,skillsBadge:n=>`${n} 技能`,installs:n=>`${n} 装`,official:"官方",hot:"热门：",docsLink:"官方文档 ↗",countUnit:" 个"
},
en:{
tagline:"Unofficial community project · top entries verified on real machines",
subtitle:"Every one of magpie's <b>478 MCPs</b>, <b>772 skills</b> and <b>140 plugins</b>, evaluated.<br>What each one does, who should install it, which are traps — in plain English.<br>Install commands where we verified them; otherwise the launch package and the env vars you'll need.",
stMcp:"MCP entries",stCur:"evaluated",stRec:"top picks",stSkills:"skills",stPlugins:"plugins",
ctaOnboard:"🚀 Understand magpie in 3 minutes",ctaRec:"★ Just the top picks",
tabOnboarding:"Start here",tabMcp:"MCP servers",tabSkills:"Skill repos",tabPlugins:"Plugins",tabGuide:"Settings & routing",tabConflicts:"Conflicts",
searchPh:"Search name / description… (/ to focus)",keyless:"Keyless",needkey:"Needs key",
notice:'Before copying commands, make sure <code>magpie</code> is on your PATH (in the app: Settings › About › Command line); otherwise replace it with <code>/Applications/magpie.app/Contents/MacOS/magpie</code>. Adjust <code>agents=</code> to the agents you actually use.',
legend:'Badges: <span class="lg g">top pick</span> worth it for almost everyone · <span class="lg b">situational</span> great for some · <span class="lg a">caveat</span> useful but read the warning · <span class="lg r">avoid</span> skip it',
conflictTitle:"Conflict groups: don't run these together",
footer:'Data generated __GEN2__ · top entries verified on real machines (macOS · magpie 0.1.4987), long-tail entries are informed judgment · unofficial community project, not affiliated with usemagpie.ai<br>star counts are GitHub data as of catalog ingestion · keyless means no API key or account needed · <a href="https://github.com/JohnWangggg/oh-my-magpie" target="_blank">GitHub repo</a>',
backtop:"Back to top",copy:"copy",copied:"✓ copied",empty:"Nothing matches",
unverified:"unverified",launchPkg:"Launches from: ",needEnv:"Needs env: ",remoteAddr:"Remote: ",
countTpl:(n,rec,limit)=>`<b>${n}</b> ${n===1?"entry":"entries"}${rec?`, <b>${rec}</b> ${rec===1?"top pick":"top picks"}`:""}${n>limit?`, showing <b>${limit}</b>`:""}`,
more:"Show 200 more",pickCopy:"Copy all install commands",pickClear:"Clear",pickAll:n=>`Select all ${n} shown`,pickCount:n=>`${n} selected`,pickOut:n=>`(${n} outside the current filter)`,pickCopied:"copied ✓",
v:{recommended:"top pick",optional:"situational",caution:"caveat",skip:"avoid",uncurated:"unevaluated",duplicate:"duplicate"},
scen:[["all","✨ All"],["general","🧰 Essentials"],["ios","🍎 iOS/macOS"],["frontend","🎨 Frontend"],["research","📚 Research"],["multi-provider","🔀 Multi-provider"],["reverse","🔓 Reversing/Sec"],["devops","⚙️ DevOps"],["database","🗄️ Database"],["writing","✍️ Writing"],["productivity","📅 Productivity"],["video","🎬 Video"],["marketing","📣 Marketing"]],
size:[["all","📦 Any size"],["big","🏗 Bundle 20+"],["mid","🧩 Medium 5–19"],["single","🔹 Single"]],
pkind:{middleware:["Middleware","Runs on every request — rename models, inject prompts, trim history, reject requests. The most power; only install what you understand"],tools:["Tools","Gives MCP tools to every agent, served at /mcp/magpie/tools"],page:["Pages","Adds a page to the magpie window"],agent:["Agent bridges","Connects agents magpie doesn't know — only useful if you use that agent"],provider:["Provider bridges","Signs in to a third-party service as a provider. Only install for services you use"]},
toolsBadge:n=>`${n} tools verified`,skillsBadge:n=>`${n} skills`,installs:n=>`${n} installs`,official:"official",hot:"Top: ",docsLink:"official docs ↗",countUnit:""
}};
let state={tab:"onboarding",scen:"all",size:"all",q:"",verdicts:new Set(),keyless:null,limit:200,kind:"all",picked:new Set(),
  lang:localStorage.getItem("omm_lang")||((navigator.language||"").toLowerCase().startsWith("zh")?"zh":"en")};
const S=()=>STR[state.lang];
const grid=document.getElementById("grid"),conflictSec=document.getElementById("conflictSec");
const scenNav=document.getElementById("scenNav"),sizeNav=document.getElementById("sizeNav"),countline=document.getElementById("countline");
// URL hash holds the view (tab/scenario/search/filters/lang) so any card list can be linked
function syncHash(){
  const p=new URLSearchParams(), q=document.getElementById("search").value.trim();
  if(state.tab!=="onboarding")p.set("tab",state.tab);
  if(state.scen!=="all"&&TAB_SCEN.includes(state.tab))p.set("scen",state.scen);
  if(state.kind!=="all")p.set("kind",state.kind);
  if(state.size!=="all")p.set("sz",state.size);
  if(q)p.set("q",q);
  if(state.verdicts.size)p.set("v",[...state.verdicts].join(","));
  if(state.keyless!==null)p.set("k",state.keyless?"1":"0");
  if(state.lang!=="zh")p.set("lang",state.lang);
  const h=p.toString()?"#"+p:"";
  if(location.hash!==h)history.replaceState(null,"",h||location.pathname+location.search);
}
function applyHash(){
  const p=new URLSearchParams(location.hash.replace(/^#/,""));
  const lang=p.get("lang");
  if(lang==="zh"||lang==="en"){state.lang=lang;localStorage.setItem("omm_lang",lang)}
  const tabs=["onboarding","mcp","skills","plugins","guide","conflicts"],
        scens=STR.zh.scen.map(x=>x[0]), vs=["recommended","optional","caution","skip","duplicate"],
        tab=p.get("tab")||"onboarding", scen=p.get("scen")||"all";
  state.tab=tabs.includes(tab)?tab:"onboarding";
  state.scen=scens.includes(scen)?scen:"all";
  const q=p.get("q")||"";
  document.getElementById("search").value=q;state.q=q.toLowerCase();
  state.verdicts=new Set((p.get("v")||"").split(",").filter(v=>vs.includes(v)));
  state.keyless=p.get("k")===null?null:p.get("k")==="1";
  const kinds=["all"].concat(Object.keys(STR.zh.pkind)), kind=p.get("kind")||"all";
  state.kind=kinds.includes(kind)?kind:"all";
  const sizes=STR.zh.size.map(x=>x[0]), sz=p.get("sz")||"all";
  state.size=sizes.includes(sz)?sz:"all";
}

function applyStatic(){
  const s=S();
  document.documentElement.lang=state.lang==="zh"?"zh-CN":"en";
  document.querySelectorAll("[data-i18n]").forEach(el=>{const k=s[el.dataset.i18n];if(typeof k==="string")el.textContent=k});
  document.querySelectorAll("[data-i18n-html]").forEach(el=>{const k=s[el.dataset.i18nHtml];if(typeof k==="string")el.innerHTML=k.replace("__GEN2__",DATA.generated)});
  document.querySelectorAll("[data-i18n-ph]").forEach(el=>{const k=s[el.dataset.i18nPh];if(typeof k==="string")el.placeholder=k});
  document.querySelectorAll("[data-i18n-title]").forEach(el=>{const k=s[el.dataset.i18nTitle];if(typeof k==="string")el.title=k});
  document.getElementById("langZh").classList.toggle("active",state.lang==="zh");
  document.getElementById("langEn").classList.toggle("active",state.lang==="en");
  // chips (scenarios on mcp/skills, plugin kinds on plugins) and verdict buttons are rebuilt on every render
}
window.setLang=l=>{state.lang=l;localStorage.setItem("omm_lang",l);applyStatic();render()};

document.querySelectorAll("[data-keyless]").forEach(b=>{
  b.onclick=()=>{if(b.classList.contains("dead"))return;const v=b.dataset.keyless==="true";state.keyless=state.keyless===v?null:v;render()};
});
document.querySelectorAll(".tab").forEach(t=>{
  t.onclick=()=>{document.querySelectorAll(".tab").forEach(x=>x.classList.remove("active"));t.classList.add("active");
    state.tab=t.dataset.tab;render()};
});
document.getElementById("search").oninput=e=>{state.q=e.target.value.toLowerCase();render()};
const bt=document.getElementById("backtop");
window.addEventListener("scroll",()=>{bt.style.display=window.scrollY>600?"flex":"none"});
bt.onclick=()=>window.scrollTo({top:0,behavior:"smooth"});
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function fmtStars(n){return n>=1e6?(n/1e6).toFixed(1)+"M":n>=1000?(n/1000).toFixed(1)+"k":n}
// language-aware field pickers
const txt=e=>state.lang==="en"?(e.enz||e.desc||e.zh):(e.zh||e.desc||"");
const wrn=e=>state.lang==="en"?(e.enw||e.warning):(e.warning||"");
const skp=e=>state.lang==="en"?(e.ens||e.skipReason):(e.skipReason||"");
function haystack(item){
  return [item.title,item.id,item.repo,item.name,item.package,item.zh,item.enz,item.en,item.desc,
    item.note,item.enNote,item.warning,item.enw,item.skipReason].filter(Boolean).join(" ").toLowerCase();
}
function match(item,skip){
  if(skip!=="verdict"&&TAB_VERDICT.includes(state.tab)&&state.verdicts.size&&!state.verdicts.has(item.verdict))return false;
  if(skip!=="kind"&&state.tab==="plugins"&&state.kind!=="all"&&item.kind!==state.kind)return false;
  if(skip!=="scen"&&TAB_SCEN.includes(state.tab)&&state.scen!=="all"&&!(item.scenarios||[]).includes(state.scen))return false;
  if(skip!=="size"&&state.tab==="skills"&&state.size!=="all"&&sizeOf(item)!==state.size)return false;
  if(skip!=="keyless"&&state.tab==="mcp"&&state.keyless!==null&&item.keyless!==state.keyless)return false;
  if(state.q&&!haystack(item).includes(state.q))return false;
  return true;
}
const pass=item=>match(item,null);
const sizeOf=r=>r.count>=20?"big":r.count>=5?"mid":"single";
function scenTags(e){
  const s=S(), keys=e.scenarios||[];
  if(!keys.length)return"";
  const m=Object.fromEntries(s.scen);
  return `<div class="stagrow">${keys.map(k=>`<span class="stag" title="${state.lang==="en"?"filter by this":"按此筛选"}" onclick="pickScen('${esc(k)}')">${esc(m[k]||k)}</span>`).join("")}</div>`;
}
window.pickScen=k=>{state.scen=k;render();window.scrollTo({top:0,behavior:"smooth"})};
function cmdBlock(e){
  const s=S(), c=e.install||e.cmd;
  if(!c)return "";
  return `<div class="install">${e.install?"":`<span class="unv">${s.unverified}</span>`}<code>${esc(c)}</code><button class="copy" onclick="copyCmd(this)">${s.copy}</button></div>`;
}
function infoLines(e){
  if(e.cmd)return "";
  const s=S(), out=[];
  if(e.launch)out.push(`<span>${s.launchPkg}<code>${esc(e.launch)}</code></span>`);
  if(e.envs&&e.envs.length)out.push(`<span>${s.needEnv}${e.envs.map(v=>`<code>${esc(v)}</code>`).join("")}</span>`);
  if(e.remote)out.push(`<span>${s.remoteAddr}<code>${esc(e.remote)}</code></span>`);
  return out.length?`<div class="cinfo">${out.join("")}</div>`:"";
}
function mcpCard(e){
  const s=S();
  const badges=[`<span class="badge v-${e.verdict}">${s.v[e.verdict]||e.verdict}</span>`,
    e.keyless?`<span class="badge keyless">${s.keyless}</span>`:`<span class="badge needkey">${s.needkey}</span>`];
  if(e.tools)badges.push(`<span class="badge tools">${s.toolsBadge(e.tools)}</span>`);
  if(e.install||e.cmd)badges.push(`<label class="badge pick" title="${state.lang==="en"?"add to batch copy":"加入批量复制"}"><input type="checkbox" class="pickbox" data-pick="${esc(e.id)}" ${state.picked.has(e.id)?"checked":""} onchange="togglePick(this)"></label>`);
  return `<div class="card vl-${e.verdict}${state.picked.has(e.id)?" picked":""} fadein">
  <div class="ctop"><span class="ctitle">${esc(e.title)}</span><span class="stars">★ ${fmtStars(e.stars)}</span></div>
  <div class="badges">${badges.join("")}</div>
  ${scenTags(e)}
  <div class="zh">${esc(txt(e))}</div>
  ${e.zh&&e.desc&&state.lang==="zh"?`<div class="en">${esc(e.desc)}</div>`:""}
  ${wrn(e)?`<div class="warn">⚠ ${esc(wrn(e))}</div>`:""}
  ${skp(e)?`<div class="skipr">✕ ${esc(skp(e))}</div>`:""}
  ${e.install||e.cmd?cmdBlock(e):infoLines(e)}
  </div>`;
}
function skillCard(r){
  const s=S();
  const badges=[`<span class="badge v-${r.verdict}">${s.v[r.verdict]||r.verdict}</span>`,
    `<span class="badge tools">${s.skillsBadge(r.count)}</span>`];
  if(r.official)badges.push(`<span class="badge keyless">${s.official}</span>`);
  return `<div class="card vl-${r.verdict} fadein">
  <div class="ctop"><span class="ctitle">${esc(r.repo)}</span><span class="stars">${fmtStars(r.installs)} ${state.lang==="en"?"installs":"装"}</span></div>
  <div class="badges">${badges.join("")}</div>
  ${scenTags(r)}
  <div class="zh">${esc(state.lang==="en"?(r.enz||r.zh):r.zh)}</div>
  ${wrn(r)?`<div class="warn">⚠ ${esc(wrn(r))}</div>`:""}
  <div class="en">${s.hot}${r.top.map(esc).join(" · ")}</div>
  </div>`;
}
window.copyCmd=btn=>{
  const code=btn.parentElement.querySelector("code").textContent;
  navigator.clipboard.writeText(code).then(()=>{btn.textContent=S().copied;btn.style.color="var(--green)";setTimeout(()=>{btn.textContent=S().copy;btn.style.color=""},1500)});
};
// batch install: checkboxes on MCP cards survive filtering; the bar copies every picked command, one per line
function updatePickBar(){
  const s=S(), bar=document.getElementById("pickbar"), n=state.picked.size;
  if(!n||state.tab!=="mcp"){bar.style.display="none";bar.innerHTML="";return}
  const vis=tabItems().filter(x=>state.picked.has(x.id)&&pass(x)).length, all=tabItems().filter(x=>pass(x)&&(x.install||x.cmd)).length;
  bar.style.display="flex";
  bar.innerHTML=`<span class="pkcount">${s.pickCount(n)}${vis<n?` <span class="pkdim">${s.pickOut(n-vis)}</span>`:""}</span>`
    +`<button class="fbtn pk" onclick="copyPicked(this)">${esc(s.pickCopy)}</button>`
    +`<button class="fbtn" onclick="selectVisible()">${esc(s.pickAll(all))}</button>`
    +`<button class="fbtn" onclick="clearPicked()">${esc(s.pickClear)}</button>`;
}
window.togglePick=el=>{const id=el.dataset.pick;el.checked?state.picked.add(id):state.picked.delete(id);
  el.closest(".card").classList.toggle("picked",el.checked);updatePickBar()};
window.clearPicked=()=>{state.picked.clear();render(true)};
window.selectVisible=()=>{tabItems().filter(x=>pass(x)&&(x.install||x.cmd)).forEach(x=>state.picked.add(x.id));render(true)};
window.copyPicked=btn=>{
  const cmds=DATA.mcps.filter(e=>state.picked.has(e.id)&&(e.install||e.cmd)).map(e=>e.install||e.cmd);
  navigator.clipboard.writeText(cmds.join("\\n")).then(()=>{
    const old=btn.textContent;btn.textContent=S().pickCopied;btn.style.color="var(--green)";
    setTimeout(()=>{btn.textContent=old;btn.style.color=""},1500);
  });
};
function pluginsHTML(){
  const s=S();
  const order=["middleware","tools","page","agent","provider"];
  const shown=DATA.plugins.filter(pass);
  const rec=shown.filter(p=>p.verdict==="recommended").length;
  countline.innerHTML=s.countTpl(shown.length,rec,shown.length);
  if(!shown.length)return `<div class="empty">${s.empty}</div>`;
  const groups={};
  shown.forEach(p=>{(groups[p.kind]=groups[p.kind]||[]).push(p)});
  return order.map(k=>{
    const items=(groups[k]||[]).sort((a,b)=>(a.verdict==="recommended"?0:1)-(b.verdict==="recommended"?0:1)||a.name.localeCompare(b.name));
    if(!items.length)return"";
    const [kn,kd]=s.pkind[k]||[k,""];
    return `<div class="cgroup fadein" style="margin-bottom:18px">
    <h2 class="sec">${kn}<small>${items.length}${s.countUnit}</small></h2>
    <p class="secintro">${kd}</p>
    ${items.map(p=>{
      const vn=s.v[p.verdict]||p.verdict;
      const body=state.lang==="en"?(p.en||p.zh):p.zh;
      const note=state.lang==="en"?(p.enNote||p.note):p.note;
      return `<div class="pitem">
      <div class="phead">
        <span class="pname">${esc(p.name)}</span>
        <span class="badge v-${p.verdict}">${vn}</span>
        <span class="pkg">${esc(p.package)}</span>
      </div>
      <div class="gzh" style="margin-top:5px">${esc(body)}</div>
      ${note?`<div class="gnote">◆ ${esc(note)}</div>`:""}
      <div class="install"><code>${esc(p.install)}</code><button class="copy" onclick="copyCmd(this)">${s.copy}</button></div>
      </div>`}).join("")}
    </div>`;
  }).join("");
}
function guideHTML(sections){
  const s=S();
  if(state.lang==="en"){
    const en=sections===DATA.guide?DATA.guideEn:DATA.onboardingEn;
    if(en&&en.length)sections=en;
  }
  return sections.map(sec=>`
  <div class="cgroup fadein" style="margin-bottom:18px">
    <h2 class="sec">${esc(sec.title)}</h2>
    <p class="secintro">${esc(sec.intro)}${sec.link?` <a href="${sec.link}" target="_blank">${s.docsLink}</a>`:""}</p>
    ${sec.items.map(it=>`
    <div class="gitem">
      <div class="gtitle">${esc(it.title)}</div>
      <div class="gzh">${esc(it.zh)}</div>
      ${it.warning?`<div class="warn" style="margin-bottom:7px">⚠ ${esc(it.warning)}</div>`:""}
      ${it.command?`<div class="install"><code style="white-space:pre-wrap">${esc(it.command)}</code><button class="copy" onclick="copyCmd(this)">${s.copy}</button></div>`:""}
    </div>`).join("")}
  </div>`).join("");
}
window.goTab=(e,t)=>{
  if(e)e.preventDefault();
  state.tab=t;render();
  document.querySelector(".stickybar").scrollIntoView({behavior:"smooth"});
};
window.filterRec=e=>{
  if(e)e.preventDefault();
  state.tab="mcp";state.scen="all";state.keyless=null;state.q="";
  document.getElementById("search").value="";
  state.verdicts=new Set(["recommended"]);
  render();
  document.querySelector(".stickybar").scrollIntoView({behavior:"smooth"});
};
const TAB_SCEN=["mcp","skills"],TAB_KEYLESS=["mcp"],TAB_VERDICT=["mcp","skills","plugins"],
  VERDICT_ORDER=["recommended","optional","caution","skip","duplicate"];
const tabItems=()=>state.tab==="plugins"?DATA.plugins:state.tab==="skills"?DATA.skillRepos:DATA.mcps;
function buildChips(){
  const s=S(), plugin=state.tab==="plugins", items=tabItems();
  const cur=plugin?state.kind:state.scen;
  const chips=plugin?[["all",s.scen[0][1]]].concat(Object.keys(s.pkind).map(k=>[k,s.pkind[k][0]])):s.scen;
  scenNav.innerHTML="";
  chips.forEach(([k,n])=>{
    const active=k===cur;
    // count what this chip would show, ignoring its own facet, so impossible combos can't be clicked
    const cnt=plugin?items.filter(x=>match(x,"kind")&&(k==="all"||x.kind===k)).length
                   :items.filter(x=>match(x,"scen")&&(k==="all"||(x.scenarios||[]).includes(k))).length;
    const dead=!cnt&&!active;
    const d=document.createElement("div");
    d.className="scen"+(active?" active":"")+(dead?" dead":"");
    d.textContent=n;d.dataset.count=cnt;
    if(!dead)d.onclick=()=>{if(plugin)state.kind=k;else state.scen=k;render()};
    scenNav.appendChild(d);
  });
}
// skills only: how big the bundle is, so "which of 97 repos" has a second axis besides scenario
function buildSize(){
  const s=S(), items=tabItems();
  sizeNav.innerHTML="";
  s.size.forEach(([k,n])=>{
    const active=k===state.size;
    const cnt=items.filter(x=>match(x,"size")&&(k==="all"||sizeOf(x)===k)).length;
    const dead=!cnt&&!active;
    const d=document.createElement("div");
    d.className="scen"+(active?" active":"")+(dead?" dead":"");
    d.textContent=n;d.dataset.count=cnt;
    if(!dead)d.onclick=()=>{state.size=k;render()};
    sizeNav.appendChild(d);
  });
}
// verdicts absent from the tab are hidden; verdicts merely filtered out stay, dimmed
function buildVerdicts(){
  const s=S(), vb=document.getElementById("verdictBtns"), items=tabItems();
  vb.innerHTML="";
  VERDICT_ORDER.forEach(v=>{
    const active=state.verdicts.has(v);
    if(!active&&!items.some(x=>x.verdict===v))return;
    const cnt=items.filter(x=>match(x,"verdict")&&x.verdict===v).length, dead=!cnt&&!active;
    const b=document.createElement("button");
    b.className="fbtn v-"+v+(active?" active":"")+(dead?" dead":"");
    b.dataset.verdict=v;b.textContent=s.v[v]||v;b.dataset.count=cnt;
    if(!dead)b.onclick=()=>{active?state.verdicts.delete(v):state.verdicts.add(v);render()};
    vb.appendChild(b);
  });
}
function render(keep){
  const s=S();
  let present=[];
  if(TAB_VERDICT.includes(state.tab)){present=[...new Set(tabItems().map(x=>x.verdict))];
    [...state.verdicts].forEach(v=>{if(!present.includes(v))state.verdicts.delete(v)})}
  if(state.tab!=="skills"&&state.size!=="all")state.size="all";
  syncHash();
  const withScen=TAB_SCEN.includes(state.tab)||state.tab==="plugins";
  scenNav.style.display=withScen?"":"none";
  if(withScen)buildChips();
  sizeNav.style.display=state.tab==="skills"?"":"none";
  if(state.tab==="skills")buildSize();
  updatePickBar();
  document.querySelector(".toolbar").style.display=TAB_VERDICT.includes(state.tab)?"":"none";
  if(TAB_VERDICT.includes(state.tab))buildVerdicts();
  document.getElementById("keylessBtns").style.display=TAB_KEYLESS.includes(state.tab)?"":"none";
  document.getElementById("legend").style.display=TAB_VERDICT.includes(state.tab)?"":"none";
  document.getElementById("search").style.display=["guide","onboarding","conflicts"].includes(state.tab)?"none":"";
  document.querySelectorAll(".tab").forEach(x=>x.classList.toggle("active",x.dataset.tab===state.tab));
  const kitems=tabItems();
  document.querySelectorAll("[data-keyless]").forEach(b=>{
    const v=b.dataset.keyless==="true", on=state.keyless===v;
    b.classList.toggle("active",state.keyless!==null&&on);
    const cnt=kitems.filter(x=>match(x,"keyless")&&x.keyless===v).length;
    b.dataset.count=cnt;b.classList.toggle("dead",!cnt&&!on);
  });
  if(!keep)state.limit=200;
  const wideTabs=["conflicts","guide","plugins","onboarding"];
  conflictSec.style.display=wideTabs.includes(state.tab)?"":"none";
  grid.style.display=wideTabs.includes(state.tab)?"none":"grid";
  if(state.tab==="guide"){
    document.querySelector("#conflictSec h2.sec").style.display="none";
    document.getElementById("conflictList").innerHTML=guideHTML(DATA.guide);
    countline.textContent="";
    return;
  }
  if(state.tab==="onboarding"){
    document.querySelector("#conflictSec h2.sec").style.display="none";
    document.getElementById("conflictList").innerHTML=guideHTML(DATA.onboarding);
    countline.textContent="";
    return;
  }
  if(state.tab==="plugins"){
    document.querySelector("#conflictSec h2.sec").style.display="none";
    document.getElementById("conflictList").innerHTML=pluginsHTML();
    return;
  }
  document.querySelector("#conflictSec h2.sec").style.display="";
  if(state.tab==="conflicts"){
    document.getElementById("conflictList").innerHTML=DATA.conflictGroups.map(g=>
     `<div class="cgroup fadein"><h3>${esc(state.lang==="en"&&g.nameEn?g.nameEn:g.name)}</h3><p>${esc(state.lang==="en"&&g.adviceEn?g.adviceEn:g.advice)}</p></div>`).join("");
    countline.textContent="";
    return;
  }
  let items,fn;
  if(state.tab==="mcp"){items=DATA.mcps;fn=mcpCard}else{items=DATA.skillRepos;fn=skillCard}
  const order={recommended:0,caution:1,optional:2,skip:3,uncurated:4,duplicate:5};
  // a search hit in the title beats one buried in the description; ties keep verdict/stars order
  const q=state.q;
  const hit=it=>{
    if(!q)return 0;
    const t=(it.title||"").toLowerCase(), id=((it.id||"")+" "+(it.repo||"")).toLowerCase();
    if(t===q)return 0;
    if(t.startsWith(q))return 1;
    if(id.includes("/"+q)||id.startsWith(q))return 2;
    if(t.includes(q))return 3;
    return 4;
  };
  const shown=items.filter(pass).sort((a,b)=>hit(a)-hit(b)||(order[a.verdict]-order[b.verdict])||((b.stars||b.installs)-(a.stars||a.installs)));
  const rec=shown.filter(x=>x.verdict==="recommended").length;
  const limit=Math.min(state.limit,shown.length);
  grid.innerHTML=shown.length?shown.slice(0,limit).map(fn).join("")+(shown.length>limit?`<div class="morewrap"><button class="fbtn" onclick="moreCards()">${s.more}</button></div>`:""):`<div class="empty">${s.empty}</div>`;
  countline.innerHTML=s.countTpl(shown.length,rec,limit);
}
window.moreCards=()=>{state.limit+=200;render(true)};
document.addEventListener("keydown",e=>{
  const tag=(e.target.tagName||"").toLowerCase(), typing=tag==="input"||tag==="textarea";
  const sb=document.getElementById("search"), searchable=sb.style.display!=="none";
  if(e.key==="/"&&!typing&&!e.metaKey&&!e.ctrlKey&&searchable){e.preventDefault();sb.focus()}
  else if(e.key==="Escape"&&tag==="input"){e.target.value="";state.q="";e.target.blur();render()}
});
window.addEventListener("hashchange",()=>{applyHash();applyStatic();render()});
applyHash();
applyStatic();
render();
</script>
</body>
</html>"""

s = data["stats"]
HTML = (HTML
    .replace("__PAYLOAD__", payload.replace("</", "<\\/"))
    .replace("__ST_MCP__", str(s["mcp_total"]))
    .replace("__ST_CUR__", str(s["mcp_curated"]))
    .replace("__ST_REC__", str(s["mcp_recommended"]))
    .replace("__ST_SKILLS__", str(s["skills_total"])))
out = os.path.join(BASE, "site", "index.html")
open(out, "w").write(HTML)
print("site/index.html:", len(HTML)//1024, "KB")
