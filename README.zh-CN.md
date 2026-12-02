<p align="center"><img src="site/assets/scitaste-mascot.png" width="200" alt="SciTaste：手持热咖啡与科研笔记本的研究者"></p>

# SciTaste：科研工作流与编程助手接入

SciTaste 提供11个独立技能、可选本地科研工作台和原生研究运行时。**只使用技能无需启动平台、安装模型或配置API。** [English README](README.md) · [完整接入说明](docs/integrations/AI_ASSISTANTS.md)

## 最快接入 Codex

需要 Git 与 Python 3.9+。`--project` 指你自己的目标项目，不是技能库目录。

```bash
git clone https://github.com/Dustzx/SciTaste.git
cd SciTaste
python3 scripts/install_skills.py install --tool codex \
  --project /你的项目目录 --preset writing
```

在 Codex 打开目标项目，通过 `/skills` 查找，或发送：

```text
$research-writing-figures 根据已有稿件和参考图打磨引言与teaser，不启动实验。
```

`writing` 安装写作绘图、补充材料和科研汇报三项技能；文件进入目标项目的 `.agents/skills/`。只复制所选技能及其参考/脚本，不改项目 AGENTS.md、客户端设置或已安装的技能。若列表未刷新，重启客户端。

Claude Code 使用 `--tool claude`，安装后用 `/research-writing-figures`；Cursor 使用 `--tool cursor`。其他支持 Agent Skills 的客户端可显式提供 `--dest <技能目录>`。插件模式、个人安装、版本更新与客户端差异见[接入说明](docs/integrations/AI_ASSISTANTS.md)。没有实际客户端运行记录时，不把文件复制验收称为端到端能力验证。

## 选择、校验与更新

```bash
python3 scripts/install_skills.py list
python3 scripts/install_skills.py install --tool codex \
  --project /你的项目目录 --skill research-report
python3 scripts/install_skills.py verify --tool codex \
  --project /你的项目目录 --preset writing
```

`research` 预设包含论文迭代、汇报、知识关联；`runtime` 包含实验执行、GPU协调、管理端监督。可用 `--all` 显式选择全部，但通常先选本次需要的技能。更新先 `git pull --ff-only`，再对同一安装命令加 `--update`；仅更新本工具管理且未被本地修改的副本，有冲突则停止，保留原文件。安装不会执行脚本、联网或授予实验权限。

## 可选：运行本地平台

平台需要 Python 3.12，工作台安装包含元数据视图需要的 NumPy，无需完整研究或训练依赖：

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -e '.[workspace]'
.venv/bin/python workspace/scripts/serve_web.py --host 127.0.0.1 --port 8765
```

Windows 使用 `.venv\Scripts\python.exe`。访问 <http://127.0.0.1:8765>，Ctrl+C 停止前台服务。

- `/#/skills`：11项技能、按需任务入口及完整ZIP。
- `/#/figure-assets?view=references`：5张授权构图参考，不是平台实测结果。
- `/#/program`：场所资料快照，具体截止应再核官方来源。
- `/#/progress`：接入自己的报告后展示，空安装不预装私有项目。

技能可独立使用，平台特定操作须先配置自己的接入。可选浏览器、PDF工具和GPU依赖仅在相关工作需要时安装。公开版不带维护者实验、资源、登录或费用授权。

## 当前状态

这仍是研究预览。独立技能安装和工作台有专项验收；完整历史研究测试集尚未全绿，已观察到的冻结合同/哈希失败在上游基线也存在。具体检查范围、已知缺口与验证命令见[公开状态](docs/operations/PUBLIC_RELEASE_STATUS.md)。仓库历史稿件与投稿目标不代表当前已投稿、录用或证明科研有效性。

[文档导航](docs/README.md) · [工作台接入](workspace/README.md) · [贡献说明](CONTRIBUTING.md) · [许可证](LICENSE)
