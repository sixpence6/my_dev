---
name: design
description: 讨论软件需求、交互或技术取舍，按轮记录已确认的目标与验收。适合设计新功能或修订既有方案。
disable-model-invocation: true
---

# 工程设计

> **原则** 有共识就增量写入本地设计。未决取舍继续讨论，用户明确只讨论时才跳过记录。

按[适用范围](../dev/references/documents.md)核对已有决定，仅标明本轮取代的条款。沿用本轮目标和仍有效的决定，包括 `$grilling` 已确认的结论。仍有影响体验、成本、业务规则或架构的取舍且未委托代选时，读 [grilling](../grilling/SKILL.md) 接着同一场访谈，只问新增分歧。回答后回到当前设计，保留其余共识。局部可逆细节按项目约定处理。按需参考以下指南。

- 方向有歧义时借用 [reframe](../reframe/SKILL.md) 澄清问题，目标清楚但缺少判断依据时借用 [sharpen](../sharpen/SKILL.md) 补齐验收方法。
- 界面方向与视觉层级见 [frontend-design](../frontend-design/SKILL.md)。[产品与交互](references/product.md)适用于明确用户任务、边界和界面反馈。复杂项目跨会话接续时可用[决策地图](references/map.md)。
- [架构与接口](references/architecture.md)适用于决定职责、数据归属和兼容方式。
- [研究与原型](references/explore.md)和[原型比较](../prototype/SKILL.md)适用于缺少依据或需要亲手试用才能判断的取舍。

把每个关键目标落到具体场景。给出起始条件、操作、可观察的结果以及重要例外。例如保存成功后重新打开能看到新内容，保存失败时仍能找回输入。说明范围外事项，区分确认的要求与代选假设。

按[共识记录](../grilling/references/decisions.md)增量维护本地设计。只讨论、只核对已有材料、明确不写或没有新增共识时保持文件原样。交付已确认结论、未决事项和记录位置。只委托设计就到此为止。

验收场景明确后，受托拆分或需要安排交付依赖时才读 [plan](../plan/SKILL.md)。已委托开发且无需再拆分时，带着同一份场景读 [implement](../implement/SKILL.md)。
