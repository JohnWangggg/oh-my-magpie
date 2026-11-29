# Oh My Magpie

> **[magpie](https://usemagpie.ai) 商店的 478 个 MCP、772 个技能、140 个插件，逐条评估完毕。**
> 每个是干嘛的、谁该装、哪些是坑——中文人话，安装命令复制即用。
>
> **网站：[johnwangggg.github.io/oh-my-magpie](https://johnwangggg.github.io/oh-my-magpie/)**（中英双语 / bilingual zh·EN，右上角切换）
>
> 非官方社区项目，与 usemagpie.ai 无隶属关系。

![hero](docs/screenshots/hero.png)

## 这是什么

magpie 的商店很大，但官方目录只有一句话英文简介。**你真正缺的不是安装手段，是判断**：这个东西是干嘛的？免不免 Key？和我的场景合不合？装了会不会有坑？哪些互相冲突只该留一个？

这个网站回答这些问题：

- **逐条中文点评**：干嘛的、适合谁，人话，不是翻译腔
- **四级徽章**：`推荐` 几乎人人都该装 / `按需` 特定人群有用 / `有坑` 有用但要注意 / `不推荐` 别装（附理由）
- **免Key/需Key 标注**：SaaS 需要账号的都如实标出，不照抄目录元数据
- **复制即用的安装命令**：锁版本（发布超 7 天的稳定版）、带 agents 参数
- **实测坑警告**：目录里看不到的——`xcodebuildmcp` 不带 `mcp` 子命令是空壳、`scrapling` 缺 `[ai]` extra 启动即死、165 个工具的 MCP 会撑爆上下文
- **冲突组**：记忆/浏览器/抓取/代码智能，哪些重叠只该留一个
- **链接可分享**：标签页、场景、插件类型、徽章筛选、搜索词、语言都写进 URL（`#tab=mcp&q=serena&v=recommended`、`#tab=plugins&kind=provider`），发给谁打开就是同一视图；`/` 聚焦搜索，`Esc` 清空
- **中英双语**：每条点评都有英文版，右上角切换，首次按浏览器语言自动选

## 五个板块

| 板块 | 内容 |
|---|---|
| **新手必读** | 源自真实用户痛点：心智模型、三分钟上手、多账号正确姿势、封号风险实话、报错速查 |
| **MCP 服务器** | 478 条全评估：32 推荐 / 368 按需 / 51 有坑 / 10 不推荐 / 17 重复条目 |
| **技能仓库** | 97 个仓库全评估（含 6 个 superpowers 刷榜克隆的甄别），可按场景/徽章筛选 |
| **插件** | 140 个按官方五类型分组：中间件/工具/页面/Agent 桥接/供应商桥接，可按类型/徽章/关键词筛 |
| **设置与路由** | 7 大板块 26 条：路由组、意图路由、effort=auto、隐形开关、RTK、备份回滚、防坑指南——全部经实机验证，附官方文档链接 |
| **冲突避坑** | 功能重叠的 MCP 该留谁 |

![插件](docs/screenshots/tab-plugins.png)

![设置与路由](docs/screenshots/tab-guide.png)

## 数据的可信度

- **头部条目经实机验证**（2026-11-28，macOS，magpie 0.1.4987）：对每个 MCP 实际执行 `initialize` + `tools/list` 握手，工具数是真实返回值不是文档抄的
- **长尾条目为 agent 辅助初评 + 统一口径校验**：verdict/keyless/scenarios 按同一套规则产出，人工抽查
- **keyless 判断全部人工级复核**：Zapier、Gmail、语雀这类"不写 requiredEnv 但实际要账号"的都如实标为需 Key
- 版本一律锁定**发布超过 7 天**的稳定版（防供应链投毒）

## 数据管道（可重跑）

```
scripts/extract_catalog.py   从 magpie 二进制提取全量目录 → data/raw/
data/curation.json           策展层（核心资产，人工维护的唯一文件）
data/i18n/i18n-out-*.json    英文点评（双语站的唯一数据源，随仓库走；in-*.json 是派生的批次输入，不入库）
scripts/make_i18n_inputs.py  列出仍缺英文的条目，切成批次输入 data/i18n/in-D*.json
data/batches/                多代理批次策展的输入输出
scripts/merge_batches.py     批次合并进策展层（人工策展优先）
data/guide.json              「设置与路由」讲解内容
scripts/build_entries.py     合并 raw + curation → entries.json（去重+统计）
scripts/build_site.py        entries.json + guide.json → site/index.html
docs/index.html              site 的拷贝，GitHub Pages 服务此目录
```

更新流程：改 `curation.json` 或 `guide.json` → `python3 scripts/build_entries.py && python3 scripts/build_site.py` → `cp site/index.html docs/index.html` → push。

## 多代理策展实战（2026-11-28）

438 个 MCP 分 8 批 + 84 个技能仓库 1 批，9 个子代理并行，统一口径输出 JSON。
子代理抓出的典型问题：claude-flow 87 工具撑爆上下文、remove-ai-watermarks 合规风险、
godot-mcp 165 工具、洗 AI 痕迹的违规条目、目录内 17 组重复条目。

## 路线图

- [x] 全量目录提取管道
- [x] 478 个 MCP 全部评估
- [x] 97 个技能仓库全部评估
- [x] 140 个插件全部评估
- [x] 设置与路由讲解（对照官方文档校正）
- [x] GitHub Pages 部署
- [ ] 二期：自适应安装器（探测你的供应商清单，`magpie group template` 生成路由组）
