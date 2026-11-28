#!/usr/bin/env python3
"""Generate the static site (site/index.html) from data/entries.json.
Self-contained single page: embedded data, client-side search/filter. No dependencies."""
import json, os, html

BASE = os.path.join(os.path.dirname(__file__), "..")
data = json.load(open(os.path.join(BASE, "data", "entries.json")))

# slim payload for embedding
mcps = []
for e in data["mcps"]:
    mcps.append({k: e.get(k) for k in
        ("id","title","stars","keyless","verdict","scenarios","zh","warning","skipReason","install")} | {
        "tools": (e.get("verified") or {}).get("tools"),
        "desc": e.get("description_en","")[:200],
    })
repos = []
for r in data["skillRepos"]:
    repos.append({"repo": r["repo"], "installs": r["installs_total"], "count": len(r["skills"]),
        "verdict": r["verdict"], "zh": r["zh"], "warning": r["warning"],
        "scenarios": r.get("scenarios",[]), "official": r["official"],
        "top": [s["name"] for s in r["skills"][:8]]})
guide = json.load(open(os.path.join(BASE, "data", "guide.json")))
payload = json.dumps({"mcps": mcps, "skillRepos": repos, "conflictGroups": data["conflictGroups"],
    "guide": guide["sections"], "plugins": data["plugins"], "stats": data["stats"], "generated": data["generated"]}, ensure_ascii=False, separators=(",",":"))

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Oh My Magpie — magpie 插件/MCP/技能选择指南</title>
<meta name="description" content="从 478 个 MCP、772 个技能、140 个插件中选对东西。中文策展、实测验证、复制即用。usemagpie.ai 非官方社区项目。">
<style>
:root{--bg:#0d1117;--panel:#161b22;--border:#30363d;--text:#e6edf3;--dim:#8b949e;--accent:#f78166;
--green:#3fb950;--blue:#58a6ff;--amber:#d29922;--red:#f85149;--gray:#6e7681}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg);color:var(--text);font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;line-height:1.6}
.wrap{max-width:1100px;margin:0 auto;padding:0 20px}
header{padding:48px 0 24px;text-align:center}
h1{font-size:2.2em;margin-bottom:8px}
h1 .oh{color:var(--accent)}
.sub{color:var(--dim);max-width:640px;margin:0 auto}
.stats{display:flex;gap:24px;justify-content:center;margin-top:20px;flex-wrap:wrap}
.stat{text-align:center}.stat b{font-size:1.5em;color:var(--accent);display:block}
.stat span{color:var(--dim);font-size:.85em}
nav.scenarios{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin:28px 0}
.scen{background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:10px 18px;cursor:pointer;transition:.15s;font-size:.95em}
.scen:hover{border-color:var(--accent)}
.scen.active{background:var(--accent);color:#fff;border-color:var(--accent)}
.toolbar{display:flex;gap:12px;margin:20px 0;flex-wrap:wrap;align-items:center}
#search{flex:1;min-width:200px;background:var(--panel);border:1px solid var(--border);border-radius:8px;padding:10px 14px;color:var(--text);font-size:1em}
#search:focus{outline:none;border-color:var(--accent)}
.fbtns{display:flex;gap:6px;flex-wrap:wrap}
.fbtn{background:var(--panel);border:1px solid var(--border);border-radius:6px;padding:6px 12px;cursor:pointer;font-size:.85em;color:var(--dim)}
.fbtn.active{color:var(--text);border-color:var(--accent);background:#21262d}
.tabs{display:flex;gap:0;border-bottom:1px solid var(--border);margin:24px 0 16px}
.tab{padding:10px 20px;cursor:pointer;color:var(--dim);border-bottom:2px solid transparent}
.tab.active{color:var(--text);border-bottom-color:var(--accent);font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:14px;padding-bottom:40px}
.card{background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:16px;display:flex;flex-direction:column;gap:8px}
.card:hover{border-color:#484f58}
.ctop{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}
.ctitle{font-weight:600;font-size:1.02em;word-break:break-all}
.stars{color:var(--dim);font-size:.8em;white-space:nowrap}
.badges{display:flex;gap:6px;flex-wrap:wrap}
.badge{font-size:.72em;padding:2px 8px;border-radius:10px;border:1px solid}
.v-recommended{color:var(--green);border-color:var(--green)}
.v-optional{color:var(--blue);border-color:var(--blue)}
.v-caution{color:var(--amber);border-color:var(--amber)}
.v-skip{color:var(--red);border-color:var(--red)}
.v-uncurated{color:var(--gray);border-color:var(--gray)}
.v-duplicate{color:var(--gray);border-color:var(--gray);text-decoration:line-through}
.keyless{color:var(--green);border-color:#238636}
.needkey{color:var(--amber);border-color:#9e6a03}
.tools{color:var(--dim);border-color:var(--border)}
.zh{font-size:.92em}
.en{color:var(--dim);font-size:.78em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.warn{background:#2d2304;border:1px solid #9e6a03;border-radius:6px;padding:6px 10px;font-size:.8em;color:#e3b341}
.skipr{background:#3d1215;border:1px solid #da3633;border-radius:6px;padding:6px 10px;font-size:.8em;color:#ff9492}
.install{margin-top:auto;background:#0d1117;border:1px solid var(--border);border-radius:6px;padding:8px 10px;font-size:.75em;font-family:ui-monospace,monospace;display:flex;gap:8px;align-items:center}
.install code{flex:1;overflow-x:auto;white-space:nowrap;color:#a5d6ff}
.copy{background:#21262d;border:1px solid var(--border);border-radius:5px;color:var(--text);padding:3px 10px;cursor:pointer;font-size:.95em;white-space:nowrap}
.copy:hover{border-color:var(--accent)}
section.conflicts{margin:30px 0}
.cgroup{background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:16px;margin-bottom:12px}
.cgroup h3{font-size:1em;margin-bottom:6px;color:var(--amber)}
.cgroup p{font-size:.9em;color:var(--dim)}
footer{border-top:1px solid var(--border);padding:24px 0;color:var(--dim);font-size:.85em;text-align:center}
.empty{color:var(--dim);text-align:center;padding:40px;grid-column:1/-1}
.top-pick{border-left:3px solid var(--green)}
h2.sec{margin:26px 0 14px;font-size:1.3em}
h2.sec small{color:var(--dim);font-weight:400;font-size:.6em;margin-left:10px}
@media(max-width:600px){h1{font-size:1.6em}.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<header><div class="wrap">
<h1><span class="oh">Oh My</span> Magpie</h1>
<p class="sub">magpie 商店有 478 个 MCP、772 个技能、140 个插件——绝大多数人选不下去。这里用中文告诉你每个是干嘛的、哪个适合你、哪些是坑，安装命令复制即用。</p>
<div class="stats">
<div class="stat"><b>__ST_MCP__</b><span>MCP 条目</span></div>
<div class="stat"><b>__ST_CUR__</b><span>已人工策展</span></div>
<div class="stat"><b>__ST_REC__</b><span>实测推荐</span></div>
<div class="stat"><b>__ST_SKILLS__</b><span>技能</span></div>
</div>
</div></header>
<div class="wrap">
<nav class="scenarios" id="scenNav"></nav>
<div class="tabs">
<div class="tab active" data-tab="mcp">MCP 服务器</div>
<div class="tab" data-tab="skills">技能仓库</div>
<div class="tab" data-tab="plugins">插件</div>
<div class="tab" data-tab="guide">设置与路由</div>
<div class="tab" data-tab="conflicts">冲突避坑</div>
</div>
<div style="background:#1c1207;border:1px solid #9e6a03;border-radius:8px;padding:10px 14px;font-size:.85em;color:#e3b341;margin-bottom:4px">
💡 复制命令前请确认 <code>magpie</code> 已加入 PATH（App 内 Settings › About › Command line）；否则 Mac 上用 <code>/Applications/magpie.app/Contents/MacOS/magpie</code> 替代命令开头的 <code>magpie</code>。<code>agents=</code> 后可按你实际用的 Agent 增减（如 claude,codex,omp,pi）。
</div>
<div class="toolbar">
<input id="search" placeholder="搜索名称 / 描述…">
<div class="fbtns" id="verdictBtns"></div>
<div class="fbtns">
<button class="fbtn" data-keyless="true">免Key</button>
<button class="fbtn" data-keyless="false">需Key</button>
</div>
</div>
<div class="grid" id="grid"></div>
<section class="conflicts" id="conflictSec" style="display:none">
<h2 class="sec">冲突组：这些别同时开</h2>
<div id="conflictList"></div>
</section>
</div>
<footer><div class="wrap">
数据生成于 __GEN__ · 策展基于实机验证（macOS · magpie 0.1.4987）· 非官方社区项目，与 usemagpie.ai 无隶属关系<br>
star 数为目录收录时 GitHub 数据 · 免Key 指无需 API Key/账号即可使用
</div></footer>
<script>
const DATA = __PAYLOAD__;
const SCENARIOS = [
["all","全部"],["general","通用必备"],["ios","iOS/macOS 开发"],["frontend","前端"],
["research","论文/调研"],["multi-provider","多供应商玩家"],["reverse","逆向/安全"],
["devops","运维部署"],["database","数据库"],["writing","写作"],["productivity","效率办公"],["video","视频"],["marketing","营销"]
];
const VNAMES={recommended:"推荐",optional:"按需",caution:"有坑",skip:"不推荐",uncurated:"未策展",duplicate:"重复"};
let state={tab:"mcp",scen:"all",q:"",verdicts:new Set(),keyless:null};
const grid=document.getElementById("grid"),conflictSec=document.getElementById("conflictSec");
const scenNav=document.getElementById("scenNav");
SCENARIOS.forEach(([k,n])=>{
  const d=document.createElement("div");d.className="scen"+(k==="all"?" active":"");d.textContent=n;
  d.onclick=()=>{state.scen=k;document.querySelectorAll(".scen").forEach(x=>x.classList.remove("active"));d.classList.add("active");render()};
  scenNav.appendChild(d);
});
const vb=document.getElementById("verdictBtns");
["recommended","optional","caution","skip"].forEach(v=>{
  const b=document.createElement("button");b.className="fbtn";b.textContent=VNAMES[v];
  b.onclick=()=>{state.verdicts.has(v)?state.verdicts.delete(v):state.verdicts.add(v);b.classList.toggle("active");render()};
  vb.appendChild(b);
});
document.querySelectorAll("[data-keyless]").forEach(b=>{
  b.onclick=()=>{const v=b.dataset.keyless==="true";state.keyless=state.keyless===v?null:v;
    document.querySelectorAll("[data-keyless]").forEach(x=>x.classList.remove("active"));
    if(state.keyless!==null)b.classList.add("active");render()};
});
document.querySelectorAll(".tab").forEach(t=>{
  t.onclick=()=>{document.querySelectorAll(".tab").forEach(x=>x.classList.remove("active"));t.classList.add("active");
    state.tab=t.dataset.tab;render()};
});
document.getElementById("search").oninput=e=>{state.q=e.target.value.toLowerCase();render()};
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function fmtStars(n){return n>=1e6?(n/1e6).toFixed(1)+"M":n>=1000?(n/1000).toFixed(1)+"k":n}
function pass(item){
  if(state.verdicts.size&&!state.verdicts.has(item.verdict))return false;
  if(state.keyless!==null&&item.keyless!==state.keyless)return false;
  if(state.scen!=="all"&&!(item.scenarios||[]).includes(state.scen))return false;
  if(state.q){const hay=(item.title+" "+item.id+" "+item.zh+" "+item.desc+" "+(item.repo||"")).toLowerCase();
    if(!hay.includes(state.q))return false}
  return true;
}
function mcpCard(e){
  const badges=[`<span class="badge v-${e.verdict}">${VNAMES[e.verdict]||e.verdict}</span>`,
    e.keyless?`<span class="badge keyless">免Key</span>`:`<span class="badge needkey">需Key</span>`];
  if(e.tools)badges.push(`<span class="badge tools">实测 ${e.tools} 工具</span>`);
  return `<div class="card${e.verdict==="recommended"?" top-pick":""}">
  <div class="ctop"><span class="ctitle">${esc(e.title)}</span><span class="stars">★${fmtStars(e.stars)}</span></div>
  <div class="badges">${badges.join("")}</div>
  <div class="zh">${esc(e.zh)||esc(e.desc)||""}</div>
  ${e.zh&&e.desc?`<div class="en">${esc(e.desc)}</div>`:""}
  ${e.warning?`<div class="warn">⚠ ${esc(e.warning)}</div>`:""}
  ${e.skipReason?`<div class="skipr">✕ ${esc(e.skipReason)}</div>`:""}
  ${e.install?`<div class="install"><code>${esc(e.install)}</code><button class="copy" onclick="copyCmd(this)">复制</button></div>`:""}
  </div>`;
}
function skillCard(r){
  const badges=[`<span class="badge v-${r.verdict}">${VNAMES[r.verdict]||r.verdict}</span>`,
    `<span class="badge tools">${r.count} 技能</span>`];
  if(r.official)badges.push(`<span class="badge keyless">官方</span>`);
  return `<div class="card${r.verdict==="recommended"?" top-pick":""}">
  <div class="ctop"><span class="ctitle">${esc(r.repo)}</span><span class="stars">${fmtStars(r.installs)}装</span></div>
  <div class="badges">${badges.join("")}</div>
  <div class="zh">${esc(r.zh)}</div>
  ${r.warning?`<div class="warn">⚠ ${esc(r.warning)}</div>`:""}
  <div class="en">热门：${r.top.map(esc).join(" · ")}</div>
  </div>`;
}
window.copyCmd=btn=>{
  const code=btn.parentElement.querySelector("code").textContent;
  navigator.clipboard.writeText(code).then(()=>{btn.textContent="✓ 已复制";setTimeout(()=>btn.textContent="复制",1500)});
};
const PKIND={middleware:["中间件","在每个请求上运行——改模型名、注入提示词、裁历史、拒请求。权力最大,只装看得懂的"],tools:["工具","给所有 Agent 增加 MCP 工具,经 /mcp/magpie/tools 入口调用"],page:["页面","在 magpie 窗口里加一个页面tab"],agent:["Agent 桥接","把 magpie 不认识的 Agent 接入网关,用了对应 Agent 才需要装"],provider:["供应商桥接","登录第三方服务变成供应商。用了这个服务才装,不用就是死重"]};
const PVERDICT={recommended:["推荐","#3fb950"],optional:["按需","#8b949e"],caution:["有坑","#d29922"],skip:["不推荐","#f85149"]};
function pluginsHTML(){
  const order=["middleware","tools","page","agent","provider"];
  const groups={};
  DATA.plugins.forEach(p=>{(groups[p.kind]=groups[p.kind]||[]).push(p)});
  let q=state.q.toLowerCase();
  return order.map(k=>{
    let items=(groups[k]||[]).sort((a,b)=>(a.verdict==="recommended"?0:1)-(b.verdict==="recommended"?0:1)||a.name.localeCompare(b.name));
    if(q)items=items.filter(p=>(p.name+p.zh+p.package+(p.note||"")).toLowerCase().includes(q));
    if(!items.length)return"";
    const [kn,kd]=PKIND[k]||[k,""];
    return `<div class="cgroup" style="margin-bottom:20px">
    <h2 class="sec" style="margin-top:0">${kn} <span style="color:var(--dim);font-size:.6em;font-weight:400">${items.length} 个</span></h2>
    <p style="color:var(--dim);font-size:.85em;margin-bottom:10px">${kd}</p>
    ${items.map(p=>{
      const [vn,vc]=PVERDICT[p.verdict]||PVERDICT.optional;
      return `<div style="border-top:1px solid var(--border);padding:10px 0">
      <div style="display:flex;align-items:baseline;gap:8px;flex-wrap:wrap">
        <span style="font-weight:600">${esc(p.name)}</span>
        <span style="color:${vc};font-size:.75em;border:1px solid ${vc};border-radius:4px;padding:0 5px">${vn}</span>
        <span style="color:var(--dim);font-size:.78em">${esc(p.package)}</span>
      </div>
      <div style="font-size:.88em;margin:4px 0">${esc(p.zh)}</div>
      ${p.note?`<div style="font-size:.85em;color:#d29922;margin-bottom:4px">◆ ${esc(p.note)}</div>`:""}
      <div class="install"><code>${esc(p.install)}</code><button class="copy" onclick="copyCmd(this)">复制</button></div>
      </div>`}).join("")}
    </div>`;
  }).join("");
}
function guideHTML(){
  return DATA.guide.map(sec=>`
  <div class="cgroup" style="margin-bottom:20px">
    <h2 class="sec" style="margin-top:0">${esc(sec.title)}</h2>
    <p style="color:var(--dim);font-size:.9em;margin-bottom:12px">${esc(sec.intro)}${sec.link?` <a href="${sec.link}" target="_blank" style="color:var(--acc)">官方文档 ↗</a>`:""}</p>
    ${sec.items.map(it=>`
    <div style="border-top:1px solid var(--border);padding:12px 0">
      <div style="font-weight:600;margin-bottom:4px">${esc(it.title)}</div>
      <div style="font-size:.9em;margin-bottom:6px">${esc(it.zh)}</div>
      ${it.warning?`<div class="warn" style="margin-bottom:6px">⚠ ${esc(it.warning)}</div>`:""}
      ${it.command?`<div class="install"><code style="white-space:pre-wrap">${esc(it.command)}</code><button class="copy" onclick="copyCmd(this)">复制</button></div>`:""}
    </div>`).join("")}
  </div>`).join("");
}
function render(){
  conflictSec.style.display=(state.tab==="conflicts"||state.tab==="guide"||state.tab==="plugins")?"":"none";
  grid.style.display=(state.tab==="conflicts"||state.tab==="guide"||state.tab==="plugins")?"none":"grid";
  if(state.tab==="guide"){
    document.querySelector("#conflictSec h2.sec").style.display="none";
    document.getElementById("conflictList").innerHTML=guideHTML();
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
     `<div class="cgroup"><h3>${esc(g.name)}</h3><p>${esc(g.advice)}</p></div>`).join("");
    return;
  }
  let items,fn;
  if(state.tab==="mcp"){items=DATA.mcps;fn=mcpCard}else{items=DATA.skillRepos;fn=skillCard}
  const order={recommended:0,caution:1,optional:2,skip:3,uncurated:4,duplicate:5};
  const shown=items.filter(pass).sort((a,b)=>(order[a.verdict]-order[b.verdict])||((b.stars||b.installs)-(a.stars||a.installs)));
  grid.innerHTML=shown.length?shown.slice(0,200).map(fn).join(""):`<div class="empty">没有匹配的条目</div>`;
}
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
    .replace("__ST_SKILLS__", str(s["skills_total"]))
    .replace("__GEN__", data["generated"]))
out = os.path.join(BASE, "site", "index.html")
open(out, "w").write(HTML)
print("site/index.html:", len(HTML)//1024, "KB")
