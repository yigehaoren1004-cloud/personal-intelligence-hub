# Personal Intelligence Hub / Demo 01

## 现在可以用什么
打开 `site/index.html`（不需要服务器）。支持分类、搜索、已读/收藏、本地保存、英语练习句及系统朗读、原文链接、来源状态。初始快照于 2026-12-01 由公开网页人工核验；不是自动抓取结果。生活亲子无真实输入，保持空白。

## 执行安排（唯一主开发者：Codex）
- ChatGPT：产品/验收。Codex：个人本地仓库唯一整合者、部署及缺陷修复。Antigravity：独立验收，不并行写主分支。Muse：提供真实内容候选，暂不接自动写入；无需调用它来定时抓取。
- 在个人电脑独立目录解压。不能访问或上传雇主的 Radar 源码、内部资料、服务器凭证和数据；如有授权，再选择通用适配器复用。当前没有实际读取这些旧仓库代码，因此只能复用架构与已知经验。
- Python 3.11+，无第三方依赖。`python -m unittest -v`；`python collect.py` 更新；`python -m http.server 8000 --directory site` 本地访问。已有初始页面不需要先运行脚本。
- 个人公开 GitHub 仓库仅发布公开来源。默认分支为 `main`，在 Settings > Pages > Source 选择 GitHub Actions，首次在默认分支手动运行 Update and publish PIH。此工作流串行运行，每次从最新默认分支采集，提交数据和页面后直接部署 Pages。计划每天北京时间 08:23 / 20:23 运行，实际启动时间以 GitHub 为准。
- 静态站是第一版唯一生产目标；Firebase/ChatGPT Sites 不同时维护，只有 Pages 确实不可用时才迁移。无额外 AI API、常驻服务器或付费数据库。

## Codex 接手任务（复制即用）
读取本 README、sources.json、collect.py、test_collect.py 和 site/index.html。以已经可打开的页面为基线，直接实测现有自动采集、修复真实失败、部署可访问 URL。优先复用已有适配器（仅限个人或明确授权的代码），不要把这版扩展成企业 Radar。禁止新建重复门户、任务台账、消息队列、Agent Hub 或多套写入链路。不要只交计划、测试报告或防御性框架；交真实 URL 和一次云端成功采集结果。采集失败必须保留旧数据并显式标记 DEGRADED_SOURCE_GAP；不得标记无更新。URL 幂等去重只解决同链接，不声称已解决跨源事件级去重。每次改动针对可复现问题，必要修复完成后停止。

## 验收
1. 本地页面真实数据可浏览；搜索、分类、已读和收藏可用；刷新后浏览器本地状态保留。
2. 实际运行至少一个官方来源采集，记录 HTTP/解析情况；同一数据重复采集不新增同链接；失败源显示缺口，旧数据仍在。
3. GitHub Actions 实跑成功并发布站点，验证手机实际访问、下一次自动运行；如果大陆网络不稳定，才考虑单一替代托管环境。
4. Antigravity 独立验证页面和运行日志，提交具体复现与最小修复建议，由 Codex 合并；不直接部署。
5. Muse 按周输出候选源、实际条目和证据链接，先以 Markdown/JSON 交给 Codex 审核，不配置自动互调。

## 实采记录
- 2026-12-01 在 Codex Cloud 工作区实采：Federal Register BIS API、OFAC 官方页面、Google AI RSS、Codex Atom 和 GitHub Blog RSS 均返回 HTTP 200，分别解析 20、10、20、10、10 条。两次采集后均为 76 条唯一链接。IMF、Google Arts & Culture、BBC Learning English 保留人工维护。

## 使用边界
- 初始快照中的英语句为自写练习，非原文引述。自动采集默认只发布标题、日期和原文链接，不冒充自动摘要；不复制付费内容。
- 未配置跨设备同步、登录或个人云端数据。公开站点不适合个人健康或公司数据。
- 单元测试是解析/幂等测试，不等同于线上成功。没有实机 iOS 浏览和朗读测试。
- GitHub Pages 免费资源及网络适用性待验证；未开通账单或任何云服务。
