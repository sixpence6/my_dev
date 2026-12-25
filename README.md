# my_dev 中文软件工程助手

my_dev 是一套面向 Codex 和 Pi 的中文软件工程 Skill 套件。dev 是总入口，帮助理解项目现状、判断下一步，并在已有授权内衔接需要的工作阶段。设计、计划、实施、验证和审查也都可以按任务直接调用。

## 适合什么任务

| 目标 | 调用入口 |
| --- | --- |
| 查看项目进展并判断下一步 | [dev](skills/dev/SKILL.md) |
| 从口语查游戏效果、辨析术语、收藏个人叫法 | [game-terms](skills/game-terms/SKILL.md) |
| 为游戏、动漫设计造型，制作、修改并验收 3D 模型 | [器灵 · modeler](skills/modeler/SKILL.md) |
| 按现象查建模术语，让 Dev 和器灵共用个人词汇 | [modeling-terms](skills/modeling-terms/SKILL.md) |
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

直接用 $dev 描述目标即可。已有项目会先按任务规模了解相关现状。新开发委托包括小改，Dev 会用专业术语和白话复述目标、范围和验收场景，等你确认后再动手。同一需求确认一次，变更时只重问变化部分。单纯咨询、查词或单独验证无需开工确认。

- 需求开放时，$grilling 每轮讨论一个关键取舍。仅委托讨论时停在共识。
- 新产品、完整业务功能、界面重设计和复杂架构调整由 $design 说明具体行为、边界和验收场景。需要分阶段交付或协调依赖时，$plan 再按结果拆分，确认后才形成正式计划。
- 开发新项目时，$design 明确首条业务路径和必要架构，再由 $init 搭建骨架，$verify 检查启动、构建和适用的基础检查。要求先看计划时，确认前不搭建。
- 维护项目时，沿用现有架构，只设计变化部分。缺少本轮必需的工程能力才补齐。工程基础未通过验证时，暂停依赖它的开发。
- 明确小改确认后直接进入 $implement。单独调用 $implement 仍可从明确委托开始。$verify 统一验收，已有结果对应相同版本、条件和场景时沿用，只补缺口或应重测的部分。
- 要求审查或涉及权限、迁移、公共契约等风险时，$review 接着检查差异与回归风险。修复后先复验再复审。有复发、严重失误或关键漏检等证据，或你明确要求时，$improve 才复盘。

可以单独委托任何环节。例如「$dev 只审查这次迁移」只交付审查结论。「$dev 先设计归档功能，分两期做，拆分我确认后再实施」会在提交拆分建议后等你回答。

## 用自己的话查游戏术语

打开[游戏制作词汇库](skills/game-terms/references/terms.md)先看分类目录，点进某一类再看词条。用 $game-terms 或 $dev 描述画面和操作也能查。比如「体素切割」只需要[体素技术](skills/game-terms/references/topics/voxels.md)。追问「切下来的部分会掉吗」再看[物理破坏](skills/game-terms/references/topics/destruction.md)中的悬空块分离。想让切面露出木纹可查[程序化几何](skills/game-terms/references/topics/geometry.md)，想让重进游戏时墙上的洞还在可查[动态环境](skills/game-terms/references/topics/dynamic-environment.md)。

| 想做的事 | 可以直接说 |
| --- | --- |
| 反查效果 | $game-terms 角色不动时清楚，背后的风景是糊的，这叫什么？ |
| 分清近义词 | $dev 自发光和泛光有什么区别？我想让霓虹字外面有一圈柔光。 |
| 收藏或增加别名 | $dev 记住土狼时间，以后我也叫它「踩空补跳」。 |
| 查看积累 | $game-terms 列出我收藏的词，给我各举一个例子。 |
| 调用收藏开工 | $dev 给这款平台游戏加踩空补跳，保持现有的空中跳跃次数。 |

收藏由 Python 工具存到当前用户的 `~/.dev-skills/game-terms.json`，同机换项目仍可用。只有明确要求记词才写入。口语查询根据中英文词名和别名匹配候选，查详情时才读命中分类里的解释与例句。

维护内置库时只编辑对应分类页。增删分类时同步更新目录。更改词名、别名或分类后，从项目根目录执行 `python -X utf8 skills/game-terms/scripts/terms.py rebuild-index` 生成 `references/lookup.tsv`。只有重建索引和全库校验需要读取全部分类。运行 `python -X utf8 tests/test_game_terms.py` 可检查目录、索引一致性、实际读取范围、口语查词和收藏兼容性。

## 让器灵和 Dev 一起做 3D 资产

单独做模型可直接说「$modeler 做一只动漫风游戏宝箱，交付带独立箱盖的 GLB 和可编辑来源」。器灵负责造型、制作、材质、绑定和资产验收，按用途选择工具。能使用 Godot 4 时，可用[回读脚本](skills/modeler/scripts/inspect_gltf.gd)核对导出的网格、层级与材质，动作和画面按[验收指南](skills/modeler/references/acceptance.md)另测。

联合开发可以说「$dev 给场景加一只靠近就能开合的宝箱」。Dev 统一确认玩法与外观，器灵交回箱体、箱盖、转轴和开合检查结果。Dev 负责代码、引擎接入和实机验收。具体见[分工与交接](skills/modeler/references/handoff.md)和[对话回归](tests/modeler-dialogue.md)。

[建模词汇库](skills/modeling-terms/references/terms.md)先列分类，再看某一类的中英文词名，选中后才展开释义和例句。可以直接问「$modeling-terms 胳膊弯起来手肘瘪了，这叫什么？」。

- 说「$modeler 记住倒角，以后我叫它磨边」，换项目后用「$dev 给我解释磨边」能查回同一条。也可从 Dev 记词，由器灵查回。
- 说「$dev 把桥接循环边加到建模库的拓扑与布线类」，再用「$modeler 看看我收藏的拓扑与布线词汇」。新词可归到已有分类，个人叫法不改内置词表。

建模收藏独立存到当前用户的 `~/.dev-skills/modeling-terms.json`。两个入口都使用 [modeling-terms 的脚本](skills/modeling-terms/scripts/terms.py)，保留同级 game-terms 目录以复用查词逻辑。更新内置建模分类或别名后运行 `python -X utf8 skills/modeling-terms/scripts/terms.py rebuild-index`。用 `python -B -X utf8 -m unittest discover -s tests -p "test_*terms.py"` 同时检查两个词库。

要验证模型回读，运行 `python -B -X utf8 tests/test_modeler_gltf.py "Godot 4 可执行文件的完整路径"`。测试在临时目录核对网格实例、父子变换、尺寸和材质，并检查无几何或损坏的输入会报错。

## 查词和保存遇到问题时

查词先查正式名称和别名，再按同一词条的多个叫法匹配片段。描述中的「的时候」等常用语不单独作为依据。匹配不足时返回空，换用具体的动作或现象再查。制作网格、关节形变用建模库，运行时效果用游戏库。水面倒影变形可以描述为水面反射，具体算法需要另行核实。

两个词库保存时都需要同级 `dev/scripts/write_lock.py`。新版偏好和收藏写入使用系统锁，并在同一目录用硬链接兼容旧脚本。用户数据目录所在文件系统需要支持硬链接。写入进程异常退出后可直接重试。旧版空锁需先确认旧版写入已全部停止，再按[恢复说明](skills/dev/references/preferences.md)操作。运行 `python -B -X utf8 tests/test_write_lock.py` 可在临时目录验证互斥与异常退出恢复。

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
