# my_dev 中文软件工程助手

my_dev 是一套面向 Codex 和 Pi 的中文软件工程 Skill 套件。dev 是总入口，帮助理解项目现状、判断下一步，并在已有授权内衔接需要的工作阶段。设计、计划、实施、验证和审查也都可以按任务直接调用。

## 适合什么任务

| 目标 | 调用入口 |
| --- | --- |
| 查看项目进展并判断下一步 | [dev](skills/dev/SKILL.md) |
| 了解已有项目的现状和影响范围 | [explore](skills/explore/SKILL.md) |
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

直接用 $dev 描述目标即可。已有项目会先按任务规模了解相关现状，再根据当前缺口读取对应技能。已经谈妥的决定和适用的设计会沿用。

- 需求开放时，$grilling 每轮讨论一个关键取舍。仅委托讨论时停在共识。
- 新产品、完整业务功能、界面重设计和复杂架构调整由 $design 说明具体行为、边界和验收场景。需要分阶段交付或协调依赖时，$plan 再按结果拆分，确认后才形成正式计划。
- 开发新项目时，$design 明确首条业务路径和必要架构，再由 $init 搭建骨架，$verify 检查启动、构建和适用的基础检查。要求先看计划时，确认前不搭建。
- 维护项目时，沿用现有架构，只设计变化部分。缺少本轮必需的工程能力才补齐。工程基础未通过验证时，暂停依赖它的开发。
- 明确小改直接用 $implement。每个可验收的成果都用 $verify 对照原场景实测。
- 要求审查或涉及权限、迁移、公共契约等风险时，$review 接着检查差异与回归风险。修复后先复验再复审。有复发、严重失误或关键漏检等证据，或你明确要求时，$improve 才复盘。

可以单独委托任何环节。例如「$dev 只审查这次迁移」只交付审查结论。「$dev 先设计归档功能，分两期做，拆分我确认后再实施」会在提交拆分建议后等你回答。

## 项目经验怎么积累

完整开发交付时，dev 会检查哪些做法值得下次复用。首次成功且能重放的操作可以补进验证说明，反复确认的项目取舍写回设计，能自动捕获的问题优先用测试覆盖。只在授权范围内更新，已有依据足够时不重复记录。下次接手先核对相关记录是否仍适用，再用于设计或验收。

可以直接问「$dev 这个项目已经沉淀了什么，给我看依据」。只询问时不改文件。项目经验不会自动写入全局技能。

## 安装和调用

使用总入口时，将 skills/ 下的全部技能目录一起复制到目标项目的 Skill 目录，保留同级关系。只复制 dev 会缺少它引用的专项技能。安装前检查是否已有同名 Skill。

| 工具 | 项目 Skill 目录 | 调用方式 |
| --- | --- | --- |
| Codex | .agents/skills/ | $dev 看看项目进展，建议下一步 |
| Pi | .pi/skills/ | /skill:dev 看看项目进展，建议下一步 |

如 Skill 列表未刷新，Codex 可以开启新会话，Pi 可以执行 /reload。

## 设计约定

用户纠正时先核对上轮理解和实际操作，区分遗漏、误解与需求变化。用[对话回归](tests/dev-dialogue.md)检查纠正后执行的范围和跨会话复用的效果。运行 `python tests/check_skills.py` 可检查入口与引用，真实行为另用新会话验证。

套件区分当前实现说明、本轮目标、长期决策和历史材料。文档与实现冲突时先核实适用范围和变更依据，再区分需求变化、实现偏差和过期说明。套件内链接的指南随 Skill 一起发布。

改动按实际场景验证，提交、合并、推送和发布按各自授权执行。

## 致谢

感谢 Matt Pocock 与 Lauren Tan。上游项目版权与许可声明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
