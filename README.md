# oh-my-magpie（数据层先行）

> 帮助 magpie（usemagpie.ai）用户从 478 个 MCP、772 个技能、140 个插件中**选对**东西的项目。
> 一期：策展数据库 + 静态网站（场景导航 + 复制即用安装命令）；二期：自适应安装器。
> 非官方社区项目，与 usemagpie.ai 无隶属关系。

## 数据管道

```
scripts/extract_catalog.py   从 /Applications/magpie.app 二进制提取全量目录
                             （478 MCP + 772 技能）+ 拷贝插件市场缓存 → data/raw/
data/curation.json           人工策展层（核心资产）：中文一句话、免Key验证、
                             实测工具数、锁版本安装命令、坑与冲突警告、skip 理由
scripts/build_entries.py     合并 raw + curation → data/entries.json（建站数据源）
```

重跑更新：`python3 scripts/extract_catalog.py && python3 scripts/build_entries.py`

## 策展数据的来源

`data/curation.json` 中 `verified` 的条目全部经过实机验证（2026-11-28, macOS, magpie 0.1.4987）：
对每个 MCP 实际执行 `initialize` + `tools/list` 握手，工具数为真实返回值；
版本一律锁定发布超过 7 天的稳定版；记录的坑（缺 `mcp` 子命令、缺 `[ai]` extra 等）
都是真实踩出来的，不是文档抄的。

## verdict 口径

- `recommended` 实测通过、免配置、适用面广 —— 直接推荐
- `optional`   有价值但有前提（需特定场景/依赖/Key）—— 按需
- `caution`    可装但有明显坑或重叠 —— 警告前置
- `skip`       明确不推荐（空壳/重叠/依赖过重）—— 给出理由
- `uncurated`  尚未策展 —— 后续按 star 数和用户反馈滚动补充

## 当前进度

- [x] 全量目录提取管道（可重跑）
- [x] 158 个 MCP 策展（31 人工实测 + 120 多代理批次 + 10 重复目标记）：28 推荐 / 96 按需 / 17 有坑 / 7 不推荐
- [x] 97 个技能仓库全部策展：13 推荐 / 70 按需 / 14 刷榜 skip
- [x] 4 组冲突关系（记忆/浏览器/抓取/代码智能）
- [x] 静态站点生成器 `scripts/build_site.py` → `site/index.html`（单文件、零依赖、场景导航+搜索+复制即用）
- [ ] 滚动策展剩余 320 个 uncurated 长尾（star < 1500，按需）
- [ ] 部署 GitHub Pages
- [ ] 二期：自适应安装器 install.sh

## 多代理策展流程（2026-11-28 实战）

头部 120 个 MCP（star ≥ 1500）分 4 批 + 84 个技能仓库 1 批，5 个子代理并行策展，
每批要求 verdict/zh/scenarios/keyless 按统一口径输出 JSON，合并时人工策展优先。
子代理抓出的典型问题：claude-flow 87 工具撑爆上下文、remove-ai-watermarks 合规风险、
6 个 superpowers 刷榜克隆、目录内 10 组重复条目。
