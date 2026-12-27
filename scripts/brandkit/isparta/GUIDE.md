# 仓库视觉规范 v1.0 · iSparta 基准

已确认的首个基准为 iSparta。主页内的顺序固定为 Banner、贡献农场、近期活动、项目卡片。发布说明头图与分享封面保存在本目录，分别为 release.png 和 social.png。提交模板本身不会改动目标仓库的 Release 正文或分享设置。

## 接手入口

只需先读本文件与 project.json，再看三张样图。复制本目录到新项目的独立草稿目录，不要覆盖基准。复用布局、字号、动画节奏与导出流程。每个项目只设计一组能讲清产品用途的图形，三处共用。

1. 核对项目官网、仓库 README 和最新正式 Release。Logo 用项目官方矢量稿。iSparta 来源为 F:/iSparta/landing/assets/icon-brand.svg，强调色 #C8F542。当前 logo.svg 需 1024 × 1024 画布、内部路径自包含。换其他画布时同步调整 mark()。
2. 修改 project.json。name、repo、owner、accent 属于品牌，card、zh、tagline、formats、input、output 属于功能，stars、version、release 属于当期数据。示例中的 5 星及 v3.12.0 是本地快照，来源为 assets/stats/iSparta-next.svg 和 https://github.com/yancongya/iSparta-next/releases/tag/v3.12.0 。发版前重新核对。
3. 只在功能发生变化时替换 build.py 的 art()、frames() 及相应动画。图形坐标为 400 × 272。当前用落日影像、叠帧、扫描和缩短的条形表示批量动图转码。条形不代表实测压缩率。其他产品不要直接套用 GIF 文案或落日图。先画单张卡片确认概念，再批量生成另两处。
4. Windows 需要 Python 3、Playwright 和 Edge。进入本目录运行 python build.py，再运行 python preview.py，打开 http://127.0.0.1:8778/ 。脚本离线生成，覆盖本目录同名输出。用其他端口时可运行 python preview.py 8780。

## 固定设计规则

主页优先使用官网导航的动态 Logo。iSparta 的 logo-motion.svg 来自 F:/iSparta/landing/assets/isparta-next-media-state-cycle-loop.svg。原样内嵌 3.2 秒循环，独立于右侧 5.5 秒演示。只有减少动态效果、Release PNG、分享 PNG 使用静态 logo.svg。换项目时同步更换两个文件，无动态稿时移除旧 logo-motion.svg。验收要单独比对左上角不同时间的帧，不能只看右侧动画。

|场景|输出|信息与限制|
|---|---|---|
|个人主页 Projects|profile.svg 与 profile-zh.svg，392 × 126|左侧 Logo、名称、短描述、星标和版本。右侧一段 5.5 秒循环，保持 14px 圆角、浅深色和减少动态效果支持。为给动画留空间省略更新时间。|
|Release 说明首图|release.png，1280 × 432|左上为品牌标识，版本号为第一层，下面只用两行概括一项真实变更。版本专属文件按 releases/版本号/banner.png 归档，避免覆盖历史。正文开头用 Markdown 引用公开图片。无法定制 GitHub 信息流原生外框。|
|仓库分享|social.png，1280 × 640|左侧项目名与用途，底部列格式或平台。去掉版本、星标和日期。上传到仓库 Settings → Social preview。控制在 1 MB 以下。|

大图背景 #101419，右侧低对比点阵与刻度。左右留白至少 5%。场景统一使用官方强调色和同一图形。短英文优先，中文使用短动词。检查长名称、版本名、标点和格式行是否溢出，不要缩小整张图来容纳长文案。

## 验收和接入

主页嵌入须沿用 index.html 的 picture 与 source。减少动态效果时直接引用 profile-still.svg 或 profile-zh-still.svg。部分浏览器不能把媒体偏好传到 img 内部。

- 浏览器检查 392px 卡片以及 360px 窄屏。切换语言、浅深色和减少动态效果。确认首尾帧、遮挡、可读性。检查 PNG 原尺寸及 50% 缩略图，禁止将模拟数据当实测指标。
- SVG 自包含，不嵌脚本、远程资源或外部字体。用 XML 解析所有 SVG。PNG 由 Edge 直接渲染 SVG。分享图要求见 https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview 。
- 主页每日构建按 scripts/generate-profile-data.py、scripts/releases.py、scripts/localize-profile.py 顺序执行。第一步直接调用本目录 build.card()，传入实时星标，第二步通过 id="release" 同步两种 SVG 的版本，第三步生成中文。改短描述时同步更新翻译表。不要手改 assets/stats 下的生成文件。日常更新只依赖 Python 标准库，Playwright 仅用于本地导出大图。
- 版本更新仅需核对 version、stars 和 release。确认 social.png 没有版本信息，无需再次上传。只在用户明确批准后发布对应场景。
