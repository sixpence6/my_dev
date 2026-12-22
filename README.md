# Engineering Workflow Skills

一套面向 Codex 和 Pi 的中文软件工程 Skills。它结合 [Matt Pocock 的 Skills](https://github.com/mattpocock/skills) 与 [pstack](https://github.com/backnotprop/pstack) 的核心思想，把方案推敲、工程交付和验证整理成可独立调用的入口。

工作流先明确需求、关键取舍和验收标准，再按任务需要拆分和实施。开发者决定关键取舍，Agent 在授权范围内执行，并用实际结果说明完成情况与验证缺口。

## 选择入口

| 你想做的事 | Skill |
| --- | --- |
| 调查现状，确定下一步 | [`dev`](skills/dev/SKILL.md) |
| 建立或补齐工程环境 | [`init`](skills/init/SKILL.md) |
| 讨论需求、交互或技术取舍 | [`design`](skills/design/SKILL.md) |
| 拆分里程碑和工单 | [`plan`](skills/plan/SKILL.md) |
| 实现功能、修复缺陷并复验 | [`implement`](skills/implement/SKILL.md) |
| 核实行为并报告实测结果 | [`verify`](skills/verify/SKILL.md) |
| 独立检查改动和回归风险 | [`review`](skills/review/SKILL.md) |
| 复盘返工并改进工程流程 | [`improve`](skills/improve/SKILL.md) |
| 通过追问推敲方案 | [`grilling`](skills/grilling/SKILL.md) |
| 逐轮讨论并记录已确认的共识 | [`grill-with-docs`](skills/grill-with-docs/SKILL.md) |
| 澄清真正要解决的问题 | [`reframe`](skills/reframe/SKILL.md) |
| 把已知目标写成可执行任务 | [`sharpen`](skills/sharpen/SKILL.md) |

## 安装和调用

克隆仓库后，把 `skills/` 内的 Skill 文件夹复制到目标项目的 Skill 目录。建议保留整套文件夹结构，方便各入口读取同套指南。安装前先检查目标项目中是否已有同名 Skill。

| 工具 | 项目目录 | 调用示例 |
| --- | --- | --- |
| Codex | `.agents/skills/` | `$dev 看看已有材料，建议下一步` |
| Pi | `.pi/skills/` | `/skill:dev 看看已有材料，建议下一步` |

如技能列表没有刷新，Codex 可以开启新会话，Pi 可以执行 `/reload`。

## 致谢

感谢 Matt Pocock 与 Lauren Tan。上游项目的版权与许可声明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
