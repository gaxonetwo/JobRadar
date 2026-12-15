# JobRadar — AI 求职搜索 Agent
## 项目技术开发说明（Development Specification）

**项目版本：** MVP 1.0
**开发方式：** Fork ThePlator/JobRadar 二次开发
**核心技术：** Python + LangGraph + SQLite + FastAPI + LiteLLM
**产品形态：** 单用户本地 Web 应用
**核心目标：** 构建一个能够理解用户求职需求、动态搜索招聘信息、监测订阅公司、评估岗位并主动推送的 AI Agent 产品。

---

# 一、项目背景与目标

## 1.1 项目定位

JobRadar 是一个 AI 驱动的求职信息发现与管理系统。

用户可以设置：
- 关注的企业，例如 OpenAI、字节跳动、腾讯等。
- 求职关键词，例如 AI 产品实习、产品经理、Agent 产品。
- 求职方向，例如 AI 产品、产品运营、技术产品。
- 地点、实习时长、每周到岗天数等偏好。

系统通过招聘数据源持续监测岗位，并利用 LangGraph Agent 动态调整搜索策略。

当发现符合用户需求的新岗位时，系统自动完成信息提取、去重、匹配和推送。

## 1.2 核心产品流程

用户配置订阅
→ Agent 制定搜索计划
→ 选择招聘来源
→ 执行搜索
→ 检查搜索结果
→ 必要时重新规划
→ 提取岗位信息
→ 去重与匹配
→ 主动通知
→ 用户反馈
→ 优化后续搜索。

## 1.3 开发原则

1. 以 JobRadar 为工程底座，不重写成熟的招聘采集和任务队列。
2. 参考其他项目的成熟模块，不直接拼接多个仓库。
3. 使用一个主控 LangGraph Agent，不在 MVP 阶段开发复杂多 Agent 协作。
4. LLM 负责不确定性判断，Python 负责确定性业务执行。
5. 所有 Agent 决策都必须可以追踪、评估和复现。
6. 第一版只实现单用户，不开发多租户和复杂权限体系。

---

# 二、参考开源项目与模块复用

本项目采用一个主仓库、四个辅助参考项目的模式。

## 2.1 主仓库：ThePlator/JobRadar

GitHub：https://github.com/ThePlator/JobRadar

作为主要开发底座。

优先保留：

| 原有模块 | 复用方式 |
|---|---|
| ATS Readers | 保留招聘来源适配器 |
| BoardWatcher | 保留企业招聘板监测 |
| PageWatcher | 保留招聘页面监测 |
| TaskQueue | 保留持久化任务队列 |
| Fetcher | 保留网页抓取 |
| Ingest | 保留统一信息入口 |
| Extract | 扩展中文招聘信息提取 |
| Deduplication | 扩展中文去重 |
| LiteLLM | 保留模型调用封装 |
| Match Provider | 扩展个性化岗位匹配 |
| SQLite Repository | 保留数据访问架构 |
| FastAPI + Jinja2 | 保留 Web 技术栈 |

重点改造：
- 原来的静态公司配置。
- 印度地域及技术岗位过滤。
- 用户求职画像。
- 岗位评分规则。
- 招聘监测与用户订阅之间的关系。

## 2.2 Agent 架构：Joblyst

GitHub：https://github.com/k-Rohit/Joblyst

重点参考：
- LangGraph State。
- Planner。
- 多来源搜索。
- Conditional Routing。
- 搜索结果评估。
- 搜索策略调整。
- Trace 和 Eval。

需要实现的能力：

当某个招聘来源没有返回有效结果时，Agent 可以判断是否需要切换来源、扩展关键词或结束搜索。

不要将 Joblyst 整个架构复制到 JobRadar，应优先提取其 Graph 编排和动态搜索设计。

## 2.3 招聘数据：Job Forager

GitHub：https://github.com/nipunsomani/job-forager

重点参考：
- 多招聘来源适配。
- ATS 识别。
- 统一 JobRecord 数据结构。
- 并发采集。
- 数据标准化。
- 多源岗位去重。

目标是建立统一的招聘来源接口，避免 Agent 直接依赖某一个招聘网站的实现。

## 2.4 订阅和调度：JobAggregator

GitHub：https://github.com/SammyUrfen/JobAggregator

重点参考：
- Dashboard 配置招聘关键词。
- 动态管理招聘来源。
- 定时任务。
- 地区与岗位过滤。
- 搜索记录。
- 岗位过期管理。

将静态 YAML 配置逐步转换为 Web 页面和 SQLite 动态管理。

## 2.5 求职管理：Job Application Tracker

GitHub：https://github.com/waddington/job-application-tracker

重点参考：
- 岗位收藏。
- 申请状态。
- Kanban 看板。
- 面试轮次。
- Follow-up 提醒。
- Offer 管理。

这部分作为岗位发现功能之后的产品扩展。

**注意：** 在复制任何辅助仓库的代码之前，必须检查其当前 LICENSE、依赖版本、实际实现和兼容性。第一版优先借鉴架构和接口设计。

---

# 三、整体技术架构

采用分层架构。

## 3.1 用户需求层

负责管理用户的求职需求。

功能：
- 公司订阅。
- 关键词订阅。
- 求职画像。
- 地区偏好。
- 实习类型。
- 通知偏好。

## 3.2 Agent 决策层

采用 LangGraph 实现主控 Agent。

负责：
- 理解搜索目标。
- 生成搜索计划。
- 选择招聘来源。
- 执行搜索。
- 判断结果是否充分。
- 动态调整搜索策略。
- 决定是否结束本轮搜索。

## 3.3 招聘数据层

负责：
- ATS 数据读取。
- 招聘页面监测。
- 搜索结果标准化。
- 岗位信息提取。
- 去重。
- 数据入库。

## 3.4 业务处理层

负责：
- 用户画像匹配。
- 岗位评分。
- 推送决策。
- 邮件通知。
- 岗位收藏。
- 申请进度管理。

## 3.5 数据与评估层

负责：
- SQLite 持久化。
- Agent Trace。
- 搜索效果评估。
- 模型调用成本统计。
- 用户反馈记录。

---

# 四、LangGraph Agent 设计

这是项目最重要的技术模块。

## 4.1 Agent 定位

第一版采用一个主控 Agent。

不采用多个 Agent 自由讨论的架构。

Agent 的自主权限定为：
- 选择搜索来源。
- 选择搜索关键词。
- 判断是否需要继续搜索。
- 判断是否需要补充岗位信息。
- 根据失败结果调整搜索策略。

Agent 不负责：
- 直接操作数据库。
- 直接修改招聘数据。
- 直接计算最终匹配分数。
- 绕过去重逻辑。
- 自主发送邮件。
- 构造未经验证的招聘网址。

## 4.2 Graph 节点

新增：

src/jobradar/agent/

包含：

- state.py
- graph.py
- nodes.py
- planner.py
- tools.py
- trace.py

### 节点一：Load Target

输入：
- 公司订阅。
- 关键词订阅。
- 用户画像。

输出：
- 本次搜索目标。
- 搜索约束。
- 可用招聘来源。

### 节点二：Plan Search

由 LLM 生成结构化搜索计划。

例如：

用户目标：
AI Product Intern

Agent 生成：

- 目标岗位：AI 产品实习生。
- 扩展关键词：AI 产品、Agent 产品、AI Product Intern。
- 优先来源：订阅公司的官方 ATS。
- 备用来源：已配置的招聘目录。
- 最大搜索来源数量：3。

计划必须经过 Pydantic Schema 校验。

### 节点三：Select Source

从 SearchSourceRegistry 中选择来源。

判断依据：
- 是否支持公司查询。
- 是否支持关键词搜索。
- 是否支持目标地区。
- 是否需要 API Key。
- 来源是否可用。
- 是否达到请求限制。

不能让 LLM 随意选择未经注册的工具。

### 节点四：Execute Search

调用已有招聘来源适配器。

执行：
- ATS 查询。
- 招聘页面检查。
- 招聘目录搜索。

所有结果进入原有 Ingest 管线。

### 节点五：Evaluate Results

检查：
- 是否找到岗位。
- 新岗位数量。
- 岗位相关性。
- 信息完整程度。
- 数据源是否异常。
- 是否仍有可用备用来源。

注意区分：
- 搜索成功但没有岗位。
- 搜索失败。
- 搜索结果不足。
- 搜索结果充分。

### 节点六：Replan / Finalize

根据评估结果进行条件路由。

搜索结果不足：
- 扩展关键词。
- 切换招聘来源。
- 再次搜索。

搜索结果充分：
- 结束搜索。

达到最大迭代次数：
- 强制结束并记录原因。

## 4.3 Graph 流程

Load Target
→ Plan Search
→ Select Source
→ Execute Search
→ Evaluate Results

Evaluate Results：
- insufficient → Replan → Select Source
- sufficient → Finalize
- error → Fallback / Finalize

每次运行最大重规划次数为 2。

## 4.4 SearchState

使用 TypedDict：

- run_id
- target_type
- target_id
- keywords
- expanded_keywords
- available_sources
- selected_sources
- attempted_sources
- search_results
- iteration
- max_iterations
- should_replan
- decision_reason
- errors
- final_status

## 4.5 SearchSourceRegistry

新增统一数据源注册中心。

每个数据源实现统一接口：

search(query, company, location, limit)

返回统一格式：

SearchResult：
- source_id
- jobs
- total_found
- success
- error
- duration_ms

数据源能力描述：
- source_id
- source_type
- supports_company_search
- supports_keyword_search
- supported_regions
- requires_auth
- rate_limit
- enabled

第一版优先实现：
- Greenhouse。
- Lever。
- Ashby。
- 原有招聘页面 Reader。
- 原有 Freehire 数据源。

不能把只支持企业招聘板读取的接口伪装成全网关键词搜索。

---

# 五、数据库设计

沿用 JobRadar 原有 SQLite 和 SQLModel。

第一版不增加 User 表。

## 5.1 新增表

### CompanySubscription

字段：
- id
- company_name
- normalized_name
- source_type
- source_url
- enabled
- check_interval
- last_checked
- created_at
- updated_at

### KeywordSubscription

字段：
- id
- keyword
- expanded_keywords_json
- target_role
- location
- employment_type
- enabled
- created_at
- updated_at

### AgentRun

字段：
- id
- target_type
- target_id
- status
- started_at
- completed_at
- total_iterations
- result_count
- error_count
- summary

### AgentEvent

字段：
- id
- run_id
- node_name
- event_type
- input_summary
- output_summary
- decision_reason
- latency_ms
- created_at

### UserFeedback

字段：
- id
- job_id
- feedback_type
- feedback_reason
- created_at

## 5.2 原有表复用

继续使用：
- Job
- Source
- RawMessage
- JobSource
- Task
- FeedBoard
- WatchedPage
- MatchResult
- Alert
- LLMCache

避免创建重复的岗位数据模型。

数据库修改必须考虑原有数据库兼容性，并为必要的表结构变化提供迁移脚本。

---

# 六、岗位匹配与通知

## 6.1 岗位匹配

保留原有 Match Provider 接口。

新增适合实习岗位的评分维度：

| 维度 | 初始权重 |
|---|---:|
| 岗位方向匹配 | 35% |
| 技能匹配 | 25% |
| 实习条件匹配 | 20% |
| 地点和工作方式 | 10% |
| 经验要求匹配 | 10% |

采用规则过滤 + LLM 结构化判断。

硬性条件不能仅依赖 LLM 判断。

每个匹配结果保存：
- 总分。
- 各维度分数。
- 匹配理由。
- 不匹配原因。
- 模型置信度。

权重为初始配置，后续根据标注数据进行调整。

## 6.2 通知机制

复用原有 Email Notification。

推送条件：
- 岗位通过基本质量检查。
- 岗位符合用户偏好。
- 尚未发送过提醒。
- 满足推送阈值。

第一版先支持邮件和 Dashboard 提醒。

暂不开发微信自动推送和短信通知。

---

# 七、Dashboard 产品设计

继续使用 FastAPI + Jinja2，不重写前端框架。

新增页面：

## 7.1 Today

展示：
- 最新发现岗位。
- 匹配分数。
- 匹配理由。
- 公司名称。
- 岗位链接。
- 发布时间。
- 申请截止日期。

## 7.2 Subscriptions

支持：
- 添加公司。
- 删除公司。
- 暂停公司监测。
- 添加关键词。
- 编辑关键词。
- 设置地区。
- 设置实习类型。

## 7.3 Agent Runs

展示：
- Agent 运行时间。
- 搜索计划。
- 选择的数据源。
- 工具调用记录。
- 重规划原因。
- 搜索结果。
- 错误和回退过程。

## 7.4 All Jobs

展示全部发现岗位。

支持：
- 关键词搜索。
- 公司过滤。
- 地区过滤。
- 匹配分数排序。
- 岗位收藏。

## 7.5 Applications

参考 Job Application Tracker。

支持：
- Interested。
- Applied。
- Interviewing。
- Offer。
- Rejected。

---

# 八、Trace 和 Eval

这是项目工程质量的重要部分。

## 8.1 Trace

每次 Agent 执行记录：

- session_id
- run_id
- node_name
- tool_name
- tool_input
- tool_output_summary
- decision
- decision_reason
- latency_ms
- error

不要记录 API Key、完整简历或其他不必要的敏感信息。

## 8.2 Eval

准备 30–50 条人工标注岗位数据。

测试：
1. 正常搜索。
2. 无结果搜索。
3. 数据源不可用。
4. 关键词扩展。
5. 搜索来源切换。
6. 重复岗位。
7. 中文岗位提取。
8. 匹配错误。
9. LLM 失败。
10. 最大迭代次数。

评估指标：

| 指标 | 目的 |
|---|---|
| Search Recall | 岗位发现能力 |
| Precision@K | 推荐相关性 |
| Duplicate Rate | 去重效果 |
| Extraction Accuracy | 信息提取准确率 |
| Discovery Latency | 岗位发现速度 |
| Replan Success Rate | 重规划有效性 |
| Cost per Useful Job | 单个有效岗位发现成本 |

另外增加 Agent 与固定 Workflow 的对照实验。

相同数据、相同搜索预算下比较：
- 找到的有效岗位数量。
- 召回率。
- 搜索耗时。
- API 成本。

只有当动态 Agent 确实改善搜索效果，才能证明引入 Agent 的价值。

---

# 九、逐阶段开发计划

## Phase 0：原项目审查

任务：
- Fork JobRadar。
- 固定基线 Commit。
- 阅读目录结构。
- 运行原有测试。
- 输出 BASELINE_AUDIT.md。

验收：
- 原项目能够正常启动。
- 原有测试结果已记录。
- 已明确所有需要改造的文件。

## Phase 1：招聘数据层

参考 Job Forager。

任务：
- 建立 SearchSourceRegistry。
- 统一招聘数据结构。
- 扩展中文岗位提取。
- 支持中文去重。
- 保留原有 Ingest 管线。

验收：
- 至少三种招聘来源可用。
- 不同来源返回统一 Job 数据。
- 重复岗位不会重复入库。

## Phase 2：订阅与调度

参考 JobAggregator。

任务：
- 增加 CompanySubscription。
- 增加 KeywordSubscription。
- 改造 BoardWatcher。
- 支持动态监测。
- 保留原有 TaskQueue。

验收：
- 可以通过 Dashboard 添加公司。
- 可以动态修改关键词。
- 重启程序后订阅仍存在。

## Phase 3：LangGraph Agent

参考 Joblyst。

任务：
- 创建 Agent 模块。
- 实现六个核心节点。
- 实现条件路由。
- 实现有限重规划。
- 实现数据源切换。
- 增加异常回退。

验收：
- Agent 能够根据搜索结果选择下一步。
- 数据源失败时能选择备用来源。
- 搜索结果充分时可以提前结束。
- 最大迭代次数能够生效。

## Phase 4：匹配与通知

参考原 JobRadar。

任务：
- 修改岗位匹配规则。
- 增加实习条件匹配。
- 增加匹配理由。
- 增加邮件推送。
- 实现通知幂等。

验收：
- 新岗位可以自动匹配。
- 不合适岗位不会错误推送。
- 重复岗位不会重复提醒。

## Phase 5：求职管理

参考 Job Application Tracker。

任务：
- 岗位收藏。
- 求职进度看板。
- 面试记录。
- Follow-up 提醒。

验收：
- 用户可以管理岗位申请状态。
- 状态变化可以持久化。

## Phase 6：Trace、Eval 和部署

任务：
- 完善 Agent Trace。
- 建立 Eval 测试集。
- 对比 Agent 和固定 Workflow。
- 优化搜索成本。
- 完善 README。
- 准备 Docker 或本地启动方案。

验收：
- 能展示一次完整 Agent 搜索过程。
- 能通过自动化测试验证关键节点。
- 能展示 Agent 相比固定流程的效果差异。

---

# 十、最终项目目录

在原有目录上新增和修改：

src/jobradar/
- agent/
  - state.py
  - graph.py
  - nodes.py
  - planner.py
  - tools.py
  - trace.py
- sources/
  - registry.py
  - boards/
  - pages/
- db/
  - models.py
  - repo.py
- pipeline/
  - extract.py
  - dedupe.py
  - match.py
  - decide.py
- queue/
- web/
  - app.py
  - views.py
  - templates/
    - subscriptions.html
    - agent_runs.html
    - applications.html

tests/
- test_agent_graph.py
- test_agent_tools.py
- test_source_registry.py
- test_subscriptions.py
- test_job_extraction.py
- test_deduplication.py
- test_matching.py
- test_notifications.py
- test_agent_eval.py

docs/
- BASELINE_AUDIT.md
- AGENT_DESIGN.md
- DATABASE.md
- SOURCE_REGISTRY.md
- EVALUATION.md
- DEVELOPMENT_LOG.md

以上是目标结构，Codex 必须先核对原仓库实际目录，不能为了符合示例而删除或移动原有模块。

---

# 十一、Codex 执行规范

开发必须分阶段执行，不允许一次性重写整个仓库。

每个阶段必须：

1. 阅读 AGENTS.md 和相关源码。
2. 先说明准备修改哪些文件。
3. 明确复用哪些原有函数。
4. 编写或更新单元测试。
5. 实现代码。
6. 运行相关测试。
7. 运行完整回归测试。
8. 更新开发文档。
9. 汇报实际完成情况和未完成事项。

禁止：
- 删除原有功能。
- 未经确认更换核心技术栈。
- 把固定 Workflow 伪装成 Agent。
- 让 LLM 直接修改数据库。
- 使用虚构的招聘数据冒充真实搜索结果。
- 跳过测试。
- 自动推送 Git 或合并到 main。

模型建议：
- 架构审查、LangGraph 和数据库改造：优先选择 Codex 界面中最新的高推理代码模型。
- 普通页面开发：可使用中等推理模型。
- 最终回归审查：使用高推理模型。

以 Codex 实际可选模型为准。

---

# 十二、MVP 最终交付标准

最终需要交付：

1. 可运行的 JobRadar Web 应用。
2. 动态公司订阅。
3. 动态关键词订阅。
4. 多招聘来源接入。
5. LangGraph 动态搜索 Agent。
6. 岗位结构化提取和去重。
7. 个性化匹配。
8. 邮件和 Dashboard 推送。
9. 求职进度管理。
10. Agent Trace 和 Eval。
11. 完整 README。
12. 可复现的测试与启动说明。

**最终产品定位：**

JobRadar 不只是一个招聘信息聚合器，而是一个以用户求职目标为中心、能够动态规划搜索策略、持续监测招聘变化、理解岗位匹配程度并帮助用户管理求职过程的 AI Job Search Agent。

项目的核心技术亮点是：

- 多源招聘信息标准化。
- LangGraph 动态搜索与条件路由。
- 用户反馈驱动的搜索优化。
- 可追踪、可评估的 Agent 决策机制。

项目的核心产品价值是：

**让用户不必每天手动搜索招聘信息，JobRadar 自动帮用户发现值得关注的机会。**
