# my_dev 中文软件工程助手

my_dev 是一套面向 Codex 和 Pi 的中文软件工程 Skill 套件。dev 是总入口，帮助理解项目现状、判断下一步，并在已有授权内衔接需要的工作阶段。设计、计划、实施、验证和审查也都可以按任务直接调用。

## 适合什么任务

| 目标 | 调用入口 |
| --- | --- |
| 查看项目进展并判断下一步 | [dev](skills/dev/SKILL.md) |
| 比较可操作的方案 | [prototype](skills/prototype/SKILL.md) |
| 设计界面并检查渲染效果 | [frontend-design](skills/frontend-design/SKILL.md) |
| 初始化或补齐项目协作环境 | [init](skills/init/SKILL.md) |
| 讨论产品需求、交互或技术取舍 | [design](skills/design/SKILL.md) |
| 将目标拆成里程碑和工单 | [plan](skills/plan/SKILL.md) |
| 实现功能或修复问题并验证 | [implement](skills/implement/SKILL.md) |
| 单独核实产品行为 | [verify](skills/verify/SKILL.md) |
| 独立审查改动与回归风险 | [review](skills/review/SKILL.md) |
| 复盘返工、改进工程流程 | [improve](skills/improve/SKILL.md) |
| 通过访谈澄清方案 | [grilling](skills/grilling/SKILL.md) |
| 访谈并记录已确认的共识 | [grill-with-docs](skills/grill-with-docs/SKILL.md) |
| 重新界定问题 | [reframe](skills/reframe/SKILL.md) |
| 将目标整理为可执行任务 | [sharpen](skills/sharpen/SKILL.md) |

## 增加需求时怎么选

已有项目文档和代码时，Agent 会先核对当前需求、项目约定与实际实现。

- 目标清楚、范围较小，可以直接调用 $implement，并写明要实现的行为和验收结果。
- 需求或交互仍有重要取舍，先调用 $design。
- 需要分阶段、安排依赖或拆工单，先用 $design 确认目标，再用 $plan，之后调用 $implement。
- 不确定从哪开始时，调用 $dev 调查并推荐路径。

例如，$implement 增加游客浏览商品的能力。请先检查现有设计和代码，再实现并验证游客浏览与购买登录要求。

## 安装和调用

克隆仓库后，将 skills/ 内需要的 Skill 目录复制到目标项目的 Skill 目录。保留目录结构，以便入口读取同套指南。安装前检查是否已有同名 Skill。

| 工具 | 项目 Skill 目录 | 调用方式 |
| --- | --- | --- |
| Codex | .agents/skills/ | $dev 看看项目进展，建议下一步 |
| Pi | .pi/skills/ | /skill:dev 看看项目进展，建议下一步 |

如 Skill 列表未刷新，Codex 可以开启新会话，Pi 可以执行 /reload。

## 设计约定

套件区分当前实现说明、本轮目标、长期决策和历史材料。文档与实现冲突时先核实适用范围和变更依据，再区分需求变化、实现偏差和过期说明。套件内链接的指南随 Skill 一起发布。

改动按实际场景验证，提交、合并、推送和发布按各自授权执行。

## 致谢

感谢 Matt Pocock 与 Lauren Tan。上游项目版权与许可声明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
