# 绘图参考与素材

入口 `/#/figure-assets?view=references` 按 Teaser/方法图浏览五张作者授权的参考预览，可放大、逐图下载并核SHA。参考图只用于信息职责、构图与视觉语言比较，不是SciTaste实验结果。预览移除文件元数据，原图像素保留；范围与权利说明见 `web/assets/figure-references/NOTICE.md`。未包含原论文工程、私有成绩图表、来源路径或未认可的候选图稿。

`/#/figure-assets` 是本安装的可复用图标库，空安装初始为空。用 `python workspace/scripts/figure_assets.py register --help` 查看登记参数；相同SHA合并，登记名称、用途、来源、许可、署名和使用位置。来源引用留在本地 `workspace/private/figure_assets/`，不会输出到网页。不能因下载过或出现在旧稿中就将许可标为已核。

预览/下载只接受已登记ID，核路径和SHA，不接受任意文件路径；页面读取不会下载外站、调用模型或启动实验。公开参考图由逐文件人工审阅及 `manifest.json` 的内容SHA约束，新增或替换须重新审阅。用户本地新增素材不自动进入公共仓库。

制作流程见根目录 `skills/research-writing-figures/`：文字/结构优先原生制作，素材独立使用，实际导出按图意、视觉语言和版面三维复看。公开参考集合不是固定模板，风格偏好也不等于科学有效性。
