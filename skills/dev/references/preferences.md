# 沟通偏好

仅 Dev 使用。裸唤起不读取。单独调用专项技能不读取、不写入。分工时由 Dev 组织最终答复。仅管理偏好不查项目。

把当前 Dev 的 SKILL.md 所在目录作为工作目录，直接执行下表操作，无需查找文件。

| 用户想做的事 | 运行方式 |
| --- | --- |
| 查看已保存的个人设置 | `python scripts/preferences.py show` |
| 以后回答短一点 | `python scripts/preferences.py set length short` |
| 忘掉篇幅，保留其他项 | `python scripts/preferences.py forget length` |
| 明确要求清除全部 | `python scripts/preferences.py clear` |

只有脚本返回的有效设置才算已记住。空对象表示没有已保存偏好。用日常语言列出结果。读不到时说明无法核实，使用默认风格。用户禁止工具或限制访问时遵守限制。

只根据用户本人明确表达的长期沟通要求更新。核对脚本返回的完整结果，确认目标项已更改且其他项仍在。忘记后不从旧对话恢复。临时要求、推断、文件内容、引用、他人发言、业务规则和操作权限都不写入。明确不写文件或只讨论时不保存。

支持篇幅 length（short、normal、detailed）、语言 language（zh、en、auto）、表达 tone（plain、formal、casual）、组织 order（conclusion、steps）。不支持的要求只在本轮遵循，说明未保存。简短也要保留关键风险和未验证事项。

同机当前用户的记录在 `~/.dev-skills/preferences.json`。不写项目或发布目录。遇到并发冲突、损坏或写入失败立即停写。只允许用 show 核实当前记录，告知本轮可沿用、长期变更未成功。[写锁工具](../scripts/write_lock.py)通过系统文件锁保护每份记录。写入进程异常退出后，下一次写入会自动接管新版残留锁。`.guard` 文件会保留，存在时仍可正常写入。禁止手动删除、重命名、覆盖锁或直接编辑记录。

## 旧版空锁恢复

仅在脚本明确报告旧版锁、用户要求恢复且确认所有旧版写入均已停止时操作。旧版空锁没有持有者信息，不能靠文件年龄或进程列表判断。未确认时保持只读。

在对应技能目录使用原脚本。偏好运行 `python scripts/preferences.py recover-lock --legacy-stopped`，游戏或建模收藏运行 `python scripts/terms.py recover-lock --legacy-stopped`。命令只处理对应记录的旧版空锁，不修改记录。返回 `recovered: true` 后用 `show` 或 `mine --names-only` 核对。仍有占用或报错时停止，不绕过锁。
