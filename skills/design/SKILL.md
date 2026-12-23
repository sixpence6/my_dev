---
name: design
description: 讨论软件需求、交互或技术取舍，按轮记录已确认的目标与验收。适合设计新功能或修订既有方案。
disable-model-invocation: true
---

# 工程设计

> **原则** 有共识就增量写入本地设计。未决取舍继续讨论，用户明确只讨论时才跳过记录。

按[适用范围](../dev/references/documents.md)核对已有决定，仅标明本轮取代的条款。沿用本轮目标和仍有效的决定，包括 `$grilling` 已确认的结论。仍有影响体验、成本、业务规则或架构的取舍时，接着这场[访谈](../grilling/references/interview.md)讨论。局部可逆细节按项目约定处理。按需参考以下指南。

- 方向有歧义时借用 [reframe](../reframe/SKILL.md) 澄清问题，目标清楚但缺少判断依据时借用 [sharpen](../sharpen/SKILL.md) 补齐验收方法。
- 界面方向与视觉层级见 [frontend-design](../frontend-design/SKILL.md)。[产品与交互](references/product.md)适用于明确用户任务、边界和界面反馈。复杂项目跨会话接续时可用[决策地图](references/map.md)。
- [架构与接口](references/architecture.md)适用于决定职责、数据归属和兼容方式。
- [研究与原型](references/explore.md)和[原型比较](../prototype/SKILL.md)适用于缺少依据或需要亲手试用才能判断的取舍。

按[共识记录](../grilling/references/decisions.md)维护本轮相关文档。用户要求总结已确认内容时也应记录，无需再问是否保存。只核对已有材料、明确不写或没有新增共识时保持文件原样。小任务用目标和验收场景即可。交付已确认结论、未决事项和记录位置。设计确认后按已有委托决定是否继续。
