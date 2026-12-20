# 可移植核心技能

`/#/skills` 浏览和下载仓库根目录 `skills/catalog.json` 登记的14个流程技能。主入口保持任务选择、关键决策和必要边界；细节位于有明确读取条件的references，脚本按需执行。

| 用途 | 技能 |
| --- | --- |
| 简报、进度与预测诊断展示 | research-report |
| 主张、完整稿、独立审阅与实测重写 | research-paper-iteration |
| 已授权实验执行、等待与接续 | experiment-autopilot |
| 共享GPU准入与释放 | gpu-resource-coordination |
| 明确启用后的运行管理 | research-progress-supervision |
| 已投稿作者回复 | research-rebuttal |
| 来源关联与科学签名判重 | research-knowledge |
| 正文、teaser与方法图 | research-writing-figures |
| 正文冻结后的补充修订 | research-supplement |
| 同项目跨窗口版本交接 | project-collaboration |
| 已授权浏览器登录复用 | browser-session-reuse |
| 参考选择与个人偏好 | research-taste-iteration |
| 反馈归纳与技能维护 | feedback-to-skills |
| 转投与版面迁移 | research-resubmission |

## 安装到编程助手

无需运行平台：在仓库根目录执行 `python3 scripts/install_skills.py install --tool codex --project <目标项目> --preset writing`。Codex、Claude Code、Cursor、显式目录、版本更新及插件入口见[完整接入说明](../../docs/integrations/AI_ASSISTANTS.md)。安装不会改本机已有技能、项目指令或权限；有同名副本时拒绝覆盖。

## 交接与按需读取

任务Markdown包含用户项目/目标数据、所选SKILL.md及全部支持文件路径/SHA；不会再粘贴所有参考、脚本源码或其他技能。ZIP仍携带完整支持文件与MANIFEST，便于离线使用。执行助手先读入口，再按当前子任务读取引用；只有Markdown且不能访问引用时应明确材料缺口。关联技能单独选择，不自动进入当前授权。

```bash
python workspace/scripts/platform_skills.py list
python workspace/scripts/platform_skills.py task research-writing-figures --project ./my-project --output figure-task.zip
```

任务与ZIP绑定同一完整修订SHA；参考或脚本变化会使旧任务失效，下载须重新准备。用户目标作为数据，不改写流程权限。`GET /api/skills` 提供目录；`skill=<id>&format=task` 准备，`task-zip`/`task-markdown` 下载，`zip` 下载独立技能。准备材料无模型调用，不创建实验、资源预约或远端写入。

## 公开版维护

公开版为单独审阅的精简版本，版本号与源文件SHA独立绑定；本地工作安装不自动回写或覆盖。减少重复应保留关键判别与脆弱流程的操作契约，不以字符上限作为质量目标。私有研究、资源和经验原文留在安装内。
