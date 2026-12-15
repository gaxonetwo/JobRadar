# JobRadar 开发工作记录

## 0. 初步分析（2026-12-08）

- 工作目录目前只有 `DEVELOPMENT_SPEC.md`，没有原项目代码或 Git 仓库。
- 规格要求基于 ThePlator/JobRadar 分阶段改造；原项目 README 显示已有 ATS 招聘板、页面监测、SQLite 队列、去重、匹配、邮件提醒、本地 Dashboard，以及 Applications 看板。需要以源码和测试进一步核实。
- 简化建议：保留原有 Today、Applications、邮件与匹配链路；第一轮只增加对 AI 产品实习有用的订阅、来源选择和可解释的有限搜索重规划。不复制四个参考仓库，也不预先建立一套平行岗位模型。
- 数据来源风险：Greenhouse/Lever/Ashby 是企业招聘板，不等于覆盖国内招聘网站。先验证实际可用的目标公司来源；“搜索成功但无岗位”与“数据源失败”必须分开。
- Agent 价值验证：固定工作流作为基线；只有重规划带来更好的有效岗位发现，才在产品展示中强调 Agent 收益。

## 执行步骤

| 步骤 | 工作 | 状态 | 结果与验证 |
|---|---|---|---|
| 1 | 读取本地规格，核对上游仓库与许可证 | 完成 | 仅有 `DEVELOPMENT_SPEC.md`；主仓库为 MIT，参考仓库只借鉴设计 |
| 2 | 获取上游源码，固定基线提交，阅读 AGENTS.md、目录与测试 | 完成 | `JobRadar/` 克隆提交 `6009d67425b71e2fecfd459fccdeff46447ab5ee`，工作分支 `feat/ai-product-radar`；已阅读 `AGENTS.md` |
| 3 | 运行原项目测试并形成基线审查 | 完成 | `JobRadar/docs/BASELINE_AUDIT.md`；750 通过、9 失败，均发生于功能改动前，主要是 Windows 环境差异 |
| 4 | 确定最小改动范围及数据模型，写出可验收设计 | 完成 | 先复用现有 `Job`、`FeedBoard`、`Alert`、队列与 Applications；首项改动是可选中国产品实习过滤模式 |
| 5 | 实现订阅与搜索能力，逐步测试并记录 | 进行中 | 中国产品实习过滤、动态公司订阅和 Freehire `apply_url` 兼容已完成；关键词订阅与真实来源覆盖验证未完成 |
| 6 | 实现有限重规划、追踪与评估，逐步测试并记录 | 待做 | |
| 7 | 完成回归、启动说明和交付复核 | 部分完成 | 公司订阅阶段全量回归 769 个通过、3 个已知 Windows 基线用例排除；Freehire 兼容改动另有 21 个针对性测试通过 |

## 决策与阻碍

- 原项目源码已取得；规格里的目标目录和表结构只作为计划，改动前以实际源码为准。
- 不自动推送 Git 或合并到主分支。

## 1. 基线源码审查

- 上游已有 `BoardWatcher`，支持 Greenhouse、Lever、Ashby、SmartRecruiters、Workday、Oracle；`FeedBoard` 保存每个招聘板的已见岗位、错误和检查时间。其 `BoardUnavailable` 与 `BoardGone` 分开处理，不能改成空列表。
- 上游已有 `FreehireWatcher` 和招聘页面监测；新来源应复用 `IncomingMessage -> Ingest` 管线和 `Job` 表。
- 上游已有 Today、All Jobs、Applications 页面和邮件提醒；规格 Phase 5 的基础看板与状态流程已存在。此阶段不重写这些页面。
- `sources/boards/filters.py` 将地点写死为印度、岗位写死为技术岗；中国 AI 产品实习会被前置过滤。这是首个实际阻碍，需要引入可配置模式，同时保留原项目默认行为。
- `BoardWatcher` 的公司列表来自启动时读取的 YAML；已有 `jobradar boards add/remove` 可以编辑配置，但尚无运行时的 SQLite 订阅管理。应先保证过滤与实际来源可用，再做 Dashboard 动态订阅。
- `Joblyst` 的搜索扩展只适合支持关键词查询的来源；企业 ATS 板只支持按公司读取。Agent 必须按来源能力选择工具。

## 2. 缩减后的实施顺序

1. 原项目基线测试、启动核查与审查文档。
2. 增加明确的“中国 AI 产品实习”过滤配置与测试，打通已有来源到 Ingest。默认继续沿用原印度技术岗规则，避免上游功能回退。
3. 找到并验证至少一个符合目标岗位的可用来源；无真实来源时标记为阻碍，不能虚构招聘结果。
4. 动态关键词及公司订阅，优先复用现有 BoardWatcher、队列和 SQLite。
5. 有界搜索重规划、Trace、固定工作流对照 Eval。
6. 已有页面上补充订阅、运行记录与反馈；保留现有 Applications。

## 3. 本轮代码改动与测试

- 修改 `src/jobradar/config.py`：为 `BoardsConfig` 与 `FreehireConfig` 增加 `filter_mode`，默认 `india_tech`，可选 `cn_product_intern`。
- 修改 `src/jobradar/sources/boards/filters.py`：增加中国城市及产品实习标题的前置过滤；缺失地点保持候选，交给后续匹配判定。
- 修改 `src/jobradar/sources/boards/watcher.py` 与 `freehire.py`：沿用现有读板、去重和 Ingest 流程，只把配置模式传给过滤器；Freehire 的 `non_tech` 分类不再错误排除中国产品实习。
- 修改示例配置与过滤测试。21 个过滤相关测试通过，ruff check 通过，mypy 对 98 个源码文件通过。
- 定向测试最初在 Windows 沙箱内卡于 `asyncio` 事件循环的本地 socket 创建；按测试所需权限重跑后 84 个测试通过。
- 全量回归用 `PYTHONUTF8=1`，排除 3 个已确认的 Windows 权限/LaTeX 环境用例后，765 通过、3 排除，耗时 126 秒。上游最初基线为 750 通过、9 失败；其中 GBK 相关失败由 UTF-8 环境解决。未将基线环境问题算作新功能缺陷。
- `uv run` 曾因当前机器的包索引重写 `uv.lock` 的下载地址；已恢复该工具生成的文件变动，源码改动未因此丢失。

## 4. 尚未完成的产品步骤

1. 选定并验证可持续获得国内 AI 产品实习岗位的真实来源，记录覆盖率和限制；当前只验证了适配器行为，未声称已找到真实岗位。
2. 把公司和关键词订阅保存到 SQLite，并让运行中的监测器安全读取，Dashboard 可增删改。
3. 为支持关键词搜索的来源做能力注册；企业 ATS 板只能按公司查询。
4. 构建有限重规划的 LangGraph、运行 Trace 和固定流程对照 Eval；必须先有可用来源和标注样本。
5. 将匹配画像、通知阈值与反馈调成 AI 产品实习场景，完成端到端真实数据验证。

## 5. 2026-12-10 继续开发：公司订阅

- 已重新阅读 `JobRadar/AGENTS.md`，确认当前分支上的上轮改动未丢失。
- 本步计划修改 `db/models.py`、`db/repo.py`、`sources/boards/watcher.py`、`app.py`、`web/app.py` 与模板，并补仓库、监测器、Web 测试。
- 复用 `BoardRef` 验证支持的招聘板链接，`READERS` 读取岗位，`FeedBoard` 保存已见状态，`IncomingMessage -> Ingest` 处理新岗位，`TaskQueue` 调度。SQLite 仅保存动态订阅配置，不新建岗位模型。
- 运行时规则：静态 YAML 招聘板与动态启用的订阅合并；停用或删除后，下一次调度不再读该板；已排队的检查在执行时再次核对订阅状态。
- 已新增 `CompanySubscription` 表及 Repo 增删改查；`init_db()` 原有的 `create_all` 会为旧库创建新表，不修改已有 Job 与 FeedBoard 行。
- 已修改 `BoardWatcher` 在每轮调度和执行已排队任务前刷新 SQLite 订阅；`Pipeline` 在 YAML 无静态公司时也启动已启用的招聘板监测器。
- 已新增本地 `/subscriptions` 页面，使用现有页面 token 和 Host 检查；可添加、暂停、恢复、删除企业招聘板。静态 YAML 板继续由配置文件管理。
- 已补充持久化、动态刷新、暂停后跳过已排队任务、表单安全与非法链接测试；针对性测试正在运行。
- 文档更新：`README.md`、`CHANGELOG.md`、`PLAN.md`、`docs/COMMANDS.md`，新增 `docs/SUBSCRIPTIONS.md` 记录迁移和边界。
- 针对性招聘板与 Web 测试 112 个通过；格式、ruff、mypy 均通过；全量回归 769 个通过、3 个既有 Windows 环境用例排除。
- 官方 Freehire API 文档显示公开搜索支持 `q`，但结果可能只有 `apply_url`。已修复现有适配器只接受 `url`、因而丢弃此类结果的问题；Freehire 的 21 个本地测试通过。尚未验证中国 AI 产品实习岗位覆盖率，不能宣称真实搜索已可用。
- 曾直接调用公开 API 查询 `q=product&countries=CN&seniority=intern`；本机沙箱请求超时，按需重试后传输层返回意外 EOF。未得到有效响应，因此未把空输出当成“零岗位”；这项真实来源覆盖验证仍待完成。
- 最终复查：`ruff check`、`ruff format --check`、`mypy` 和 `git diff --check` 均通过。没有推送、提交或运行实际通知。

## 6. 2026-12-10 开发可视化系统

- 重新阅读 `AGENTS.md` 并检查 Today、Subscriptions、Applications、现有图表组件、手机底栏和 Repo 统计接口。
- 发现 Today 已有 14 天岗位趋势与来源图，Applications 已有投递漏斗；新增总览页将复用这些真实数据，补充招聘板健康状态与队列状态，不伪造尚未实现的 Agent 运行记录。
- 准备修改 `web/views.py`、`web/app.py`、模板、少量 CSS 和测试；数据库仅调用已有 `get_board`、`company_subscriptions`、`task_counts` 等方法，无需迁移。
- 手机底栏保持原来的 6 个主要入口，新总览页从 Today 链接访问；桌面侧栏增加 Radar 入口。
- 已增加 `Repo.boards_by_key()` 一次读取招聘板状态，避免按板逐条查询；`views.radar_boards()` 把真实记录映射为 Watching、Needs attention、Late、Not checked、Paused。
- 已增加 `/radar` 页面与响应式样式，复用现有 14 天趋势、来源统计和投递漏斗；任务队列与板健康状态来自 SQLite。无数据时展示明确空状态，不展示虚构 Agent 运行记录。
- 新增两项 Web 页面测试，覆盖空状态、真实岗位趋势、未检查、成功检查及错误状态，均通过。
- 用独立临时 SQLite 启动本地预览，确认 `/radar` 返回 200；在桌面、390px 手机视口和深色主题中检查布局。手机底栏保持 6 个入口，无横向溢出；预览未读取真实 `config/` 或 `data/jobradar.db`。
- 代码门禁：`ruff check`、`ruff format --check` 和 `mypy src` 通过。直接运行完整测试为 765 通过、10 失败；其中 GBK 默认编码、Windows 权限、LaTeX 环境与本地 HTTP 连接限制均已在基线审查中出现。这次运行未设置 `PYTHONUTF8=1`，不能把环境失败直接记为功能回退。
- 本轮相关的招聘板、Freehire 和 Web 测试单独运行，134 个通过；另有 1 个需要本地 HTTP 连接的已知 Windows 沙箱测试未运行。`git diff --check` 通过。完整测试的 10 个失败需在具备 UTF-8、LaTeX 和本地连接权限的环境继续核对，不能据此宣称全量回归通过。

## 7. 2026-12-10 可视化系统中文化

- 用户明确要求中文页面。将 Dashboard 的公共导航、搜索总览、今日、公司订阅、投递进度、全部岗位、岗位详情、技能、摘要、个人资料、初始设置和错误页的界面文案改为简体中文，并设置 `html lang=zh-CN`。
- 新增 `web/locale.py`，只翻译系统生成的状态、时间、来源、漏斗和匹配说明；公司名、岗位原文和用户填写内容保留原语言。表单字段名、状态值、URL 与数据库结构不变。
- 翻译浏览器端主题、筛选、快捷搜索、触摸提示、简历上传和 Toast 文案；POST 返回的操作提示改为中文。同步更新对应 Web 测试断言。
- 已用独立临时数据库在浏览器检查搜索总览的桌面和 390px 手机视口，以及浅色、深色主题；中文没有造成横向溢出，手机底栏保持 6 个入口。
- Web 定向测试 47 个通过，1 个需要本地 HTTP 连接的 Windows 沙箱用例未运行；`ruff check`、`ruff format --check`、`mypy src`、`node --check` 和 `git diff --check` 均通过。未运行实际通知，也未改动真实 `config/` 或 `data/jobradar.db`。

## 8. 2026-12-10 对照 DEVELOPMENT_SPEC.md 复核进度

- 复核范围：本地开发说明、`PLAN.md`、当前源码和 `docs/BASELINE_AUDIT.md`。此步只做代码与记录核查，未运行真实招聘源、通知或全量测试。
- Phase 0 基线审查已完成：固定上游提交，记录原有能力和 Windows 测试基线；未完成的是目标用户的冷启动实测。
- Phase 1 招聘数据层部分完成：沿用原有多 ATS Reader、Freehire、页面监测、Ingest 和去重，新增可选 `cn_product_intern` 前置过滤及 Freehire `apply_url` 兼容；`SearchSourceRegistry`、专门的中文提取与去重验证、国内目标岗位来源覆盖实测尚无。
- Phase 2 订阅与调度部分完成：`CompanySubscription` 已持久化，Dashboard 可添加、暂停、恢复、删除；BoardWatcher 每轮从 SQLite 刷新。实际表结构沿用 `key/ats/company/name/enabled/created_at/updated_at`，检查间隔仍由全局配置控制，检查状态在 `FeedBoard`，没有逐订阅间隔字段。`KeywordSubscription` 与关键词调度未实现。
- Phase 3 LangGraph Agent 未实现：不存在 `src/jobradar/agent/`、SearchSourceRegistry、规划/重规划节点和 Agent 运行表；现有定时采集是固定工作流，不能称为动态搜索 Agent。
- Phase 4 匹配与通知部分沿用上游：已有结构化提取、去重、评分、阈值邮件和 Digest；AI 产品实习的专门画像、实习条件评分权重、中文样本验证、真实端到端推送均未完成。Radar 是数据总览，不是浏览器实时推送。
- Phase 5 求职管理基础可用：上游已有收藏、状态持久化、Kanban、跟进提醒及简历；文档设想的独立面试轮次记录和 Offer 对比没有实现。
- Phase 6 Trace/Eval 未实现：没有 AgentRun、AgentEvent、UserFeedback 表或 Agent 对固定工作流的评估集与对照实验；已有任务队列与页面统计不能替代 Agent Trace。
- 本阶段已交付中文 Dashboard 和 `/radar` 搜索总览，但尚未达到开发说明第十二节的 MVP 最终交付标准。下一优先级应是验证国内真实来源，再接关键词订阅与可测量的有限重规划。

## 9. 2026-12-10 北京 AI 产品与 AI 销售订阅

- 用户要求订阅北京的 AI 产品岗、AI 销售岗。按此前实习求职背景，检索优先实习，同时包含适合初级求职者的正式岗位；不自行限定公司。
- 现有 Dashboard 只能订阅企业 ATS 招聘板，`cn_product_intern` 前置过滤会排掉 AI 销售岗；当前项目服务未在 8899 端口运行。因此先建立并核验每小时运行的提醒任务，任务编号 `30805d7d-6c2a-4e82-a1e9-a913c77109c0`，仅在发现可核实的北京新岗位时推送，并按链接或公司加岗位去重。
- 官方 freehire API 文档确认 `/jobs/search` 支持全文 `q` 和城市 `cities`，且地理条件为 OR 组，城市查询时不能同时加 `countries=CN`；公开读取无需密钥，商业用途需要相应许可。本地真实 API 可用性及北京岗位覆盖率仍未实测。
- 下一步为 JobRadar 增加关键词订阅的持久化、页面管理和安全的来源查询验证；不得把尚未验证的来源标成已覆盖。
- 已增加 `KeywordSubscription` SQLite 表及 Repo 增删改查；关键词与城市规范化后生成稳定键，重复添加只会恢复同一订阅。每条订阅使用独立的 `FeedBoard` 游标。
- 已让 FreehireWatcher 对启用的关键词订阅发送 `q` 与单独的 `cities` 参数；北京标准化为 `Beijing`。关键词查询不受原有中国产品实习前置过滤约束，返回后仍做城市、职位类型、明显资深岗位和旧岗位检查。暂停或删除时，读取完成后再次核对订阅状态，避免继续投递。
- Dashboard 的中文 `/subscriptions` 页面现可添加、暂停、恢复、删除关键词与城市订阅，并显示首次检查、成功、错误和累计新增岗位。表单沿用页面 token、Host 防护；添加或恢复后向运行中的 worker 排入立即检查。企业招聘板订阅仍保留。
- 相关文档已同步：`README.md`、`PLAN.md`、`CHANGELOG.md`、`docs/SUBSCRIPTIONS.md`、`docs/COMMANDS.md`。没有修改真实 `config/`、`.env` 或 `data/jobradar.db`。
- 使用独立测试数据库验证北京 AI 产品与 AI 销售订阅、API 参数、首读基线、非技术类销售岗位、暂停恢复和 Web 安全；相关招聘板、Freehire、Web 测试 141 通过。`ruff check` 与 `mypy src` 通过；格式检查发现一处条件表达式排版，已格式化，待最后复查。
- 使用独立临时 SQLite 的本地预览，在中文页面添加两条演示订阅，并检查桌面、390px 手机、浅色和深色。发现原有订阅表单缺少主题样式，已补充响应式输入框、按钮和列表样式；预览服务随后关闭，演示数据随临时数据库删除。
- 实际提醒由本聊天的每小时自动任务承担。JobRadar 中的两条记录仅在临时预览里验证，未写入真实数据库，也未运行真实 Freehire 搜索、用户画像评分或邮件通知；不能声称本机的 JobRadar 已开始实际监测。
- 最终复查：158 个 Python 文件格式检查通过，`ruff check`、`mypy src`（99 个源码文件）、`git diff --check` 通过；关键词流程最后 4 个针对性测试通过。仓库 `data/jobradar.db` 不存在，无法将两条订阅加入正式运行实例；每小时提醒任务已通过应用的任务卡核验为启用状态。

## 10. 2026-12-15 上传到用户 GitHub

- 用户明确要求将当前项目上传到自己的 GitHub。核对发现本地 `origin` 指向原作者 `ThePlator/JobRadar`，当前连接账号为 `gaxonetwo`，对原作者仓库只有读取权限。因此上传目标应是用户账号下的仓库，不能推送到原作者仓库。
- 复查工作分支 `feat/ai-product-radar`，确认本地配置、数据库、虚拟环境和密钥文件均不在待提交清单。改动通过 `git diff --check`、`ruff check`、`mypy src`，招聘板、Freehire 和 Web 相关测试 141 项通过。
- 将本工作记录复制到项目仓库并随代码提交，保留原项目的 MIT 许可和来源信息。GitHub 网页当前未登录；完成本地提交后需登录并在用户账号下建立仓库，再推送功能分支并核对远程提交。
- 用户完成 GitHub 登录后，已在 `gaxonetwo/JobRadar` 建立公开 Fork，保留 `ThePlator/JobRadar` 原项目归属；本地新增 `fork` 远程，`origin` 仍指向上游。
- 已将 `feat/ai-product-radar` 推送到用户 Fork。发现本机 Git 邮箱进入首个公开提交后，立即将此仓库的提交邮箱改为 GitHub 隐私邮箱，重写功能提交并覆盖更新远程；功能提交为 `e0f1e8e912db5adef3646ce279d3b4996b08bf63`。
- GitHub API 已核对远程功能分支与本地提交一致。Fork 的 `main` 仍是上游原版，当前功能应从 `feat/ai-product-radar` 分支访问；该分支相对最新上游 `main` 落后 30 个提交，后续合并前需要处理版本差异。
- 已在用户仓库建立草稿 PR `https://github.com/gaxonetwo/JobRadar/pull/1`，说明功能、验证结果和待处理的上游版本差异。GitHub 当前判定 PR 不可直接合并；本次上传以功能分支和草稿 PR 交付，不修改 `main`。
