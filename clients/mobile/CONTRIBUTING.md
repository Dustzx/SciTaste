# 参与功能共创

在原版「社区 → 共创榜」或 Open「社区 · 功能共创榜」中查找相似提案。没有合适的提案时，说明使用场景、期望效果和验收方法，选择双端、Open、原版或工作站。尚未开发的建议也可提交。离线时能保存本机草稿，示例不参与排名。

## 从提案到 PR

1. 从提案详情复制开发说明，记下提案编号。仓库发布前请在本地分支试做，代码许可和对外发布安排另行确认。
2. 修改 Android 客户端可从 android/app/src/main/java 开始。共创榜组件为 org.scitaste.community.FeatureBoard，通过 Transport 接入不同后端。它不读取工作站密钥。修改工作站助手时从 agents.py 的 Agent.start、ask、close 及 test_mobile.py 的模拟助手开始。新平台优先走 ACP 的参数数组，不从帖子或模型文本启动程序。
3. 使用隔离账号、虚构会话和模拟模型。按 ANDROID.md 构建。运行 python3 -B -m unittest -v。涉及界面时提供窄屏截图、正常流程和失败恢复步骤。不要提交个人配置、设备信息、签名、聊天原文或密钥。
4. 在项目仓库创建 PR，标题注明提案编号。把 PR 地址关联到对应提案。链接为用户提交，应用不执行代码，也不代表维护者认可。
5. 同一投票身份对每项只能投一票，可以撤票。热门榜按票数降序，同票优先新提案。维护者优先评审高票项，对照权限、兼容性、测试、可维护性和许可作决定。投票不触发自动合并。合并或暂缓时在榜单给出理由。

## 给维护者

本机启动器使用本机榜库，一个工作站视为一个投票身份。原版以登录的研究岛角色为单位。共用同一系统用户和数据目录时，两版读取同一 SQLite 数据库。各独立部署默认不互通，角色与工作站身份也不自动关联。正式公开前还需统一身份、反滥用和仓库归属校验。

需要在不同工作站之间共用榜单时，在独立主机上运行 python3 features.py serve。将反向代理的 HTTPS /features 指向回环端口 8991，只提供榜单接口，不公开助手接口。用 python3 features.py invite 昵称 生成独立成员凭据，私下提供给对应工作站管理员。Open 工作站设置 SCITASTE_BOARD_URL 和 SCITASTE_BOARD_TOKEN。不要把成员凭据嵌入 App 或传入助手。默认数据目录是 ~/.local/share/scitaste-open，可用 SCITASTE_BOARD_DIR 指定持久化位置。

在榜库所在主机执行以下命令查看热门项及生成评审清单。最后一条会实际改变状态，仅在人工核对提案和 PR 后执行。

```sh
python3 features.py rank
python3 features.py rank | python3 examples/review_queue.py
python3 features.py review 12 评审中 "已复现，等待兼容性测试"
```

状态可选「征集中」「评审中」「已合并」「暂缓」。已合并需有关联 PR。应用显示最近十个链接，不自动向 GitHub 写入。不要使用真实成员数据测试。

共创榜支持图文提案。请参照 [AI 提案模板与示例](AI_PROPOSALS.md)，并在 PR 中注明提案编号和验证边界。
