"""Build the Chinese profile after the public data and releases refresh."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
BASE = "https://github.com/yancongya/yancongya/blob/main/"
COPY = {
    "Preview PAG, SVGA &amp; video": "空格预览 PAG、SVGA 和视频",
    "Sync skills across AI tools": "跨工具同步 AI 技能",
    "Summarize chats on Mac": "搜索和整理微信聊天记录",
    "Clear Mac dev caches": "清理 Mac 开发缓存",
    "Vault access for AI agents": "让 AI 助手访问密码库",
    "Build pages with cursors": "用一群光标搭建网页",
    "Rigging in After Effects": "AE 角色绑定中文教程",
    "Motion design, desktop tools and agent skills.": "烟囱鸭的动画作品、桌面工具和 Agent Skills。",
    "Convert &amp; compress": "\u52a8\u56fe\u8f6c\u6362\u4e0e\u538b\u7f29",
    "yancongya · Motion designer and developer": "烟囱鸭 · 做动画，也写代码",
    "Projects ↗": "我的项目 ↗",
    "## Stack": "## 技术栈",
    "## Connect": "## 联系我",
    "Batch convert and compress animated images": "批量转换与压缩动图",
    "QuickLook Plugin Manager": "QuickLook 插件管理器",
    "Manage Windows previews for PAG, SVGA &amp; video": "管理 Windows 上的 PAG、SVGA 和视频预览插件",
    "Sync AI Agent Skills across coding tools": "在多个编程工具间同步 AI Agent Skills",
    "Search and summarize WeChat chats on macOS": "在 Mac 上搜索微信记录、整理群聊摘要",
    "Clear development caches on macOS": "清理 macOS 开发缓存",
    "Manage Bitwarden vaults with AI agents": "用 AI 助手管理 Bitwarden 密码库",
    "Rebuild web pages with a swarm of cursors": "用一群光标逐步重建网页",
    "Duik Docs": "Duik 中文文档",
    "Chinese guide to rigging in After Effects": "After Effects 角色绑定与动画指南",
    "Updated ": "更新于 ",
    "Recent GitHub activity": "近期 GitHub 动态",
    "Contribution farm": "贡献农场",
    "Public activity over 29 days": "最近 29 天的公开活动",
    "Stack: ": "技术栈：",
    "Scallion Duck and a tip jar": "烟囱鸭和打赏碗",
    "I animate and write code.": "做动画，也写代码。",
    "I just wanted fewer clicks.": "本来只想少点几下鼠标。",
    "Est. 2020": "2020 加入",
    ">yancongya</text>": ">烟囱鸭</text>",
    ">Desktop<": ">桌面工具<",
    ">repos<": ">仓库<",
    ">followers<": ">粉丝<",
    ">following<": ">关注<",
    "Demos & downloads": "演示与下载",
    "← Profile": "← 返回主页",
    "| Project | Demo | Latest release |": "| 项目 | 演示 | 最新版本 |",
    "[Watch]": "[观看]",
    "QuickLook plugins": "QuickLook 插件合集",
    "Select a file in Windows File Explorer and press Space to preview it.": "在 Windows 文件资源管理器中选中文件，按空格预览。",
    "| Plugin | Formats | Download |": "| 插件 | 格式 | 下载 |",
    "PAG animations": "PAG 动画",
}
LABELS = {
    "Activity": "公开动态",
    "Star": "标星",
    "Push": "推送",
    "Issue": "议题",
    "PR": "拉取请求",
    "Comment": "评论",
    "Review": "审阅",
    "Create ref": "创建引用",
    "Create repo": "创建仓库",
    "Create branch": "创建分支",
    "Create tag": "创建标签",
    "Delete": "删除",
    "Release": "发布",
    "Other": "其他",
    "No recent public events": "暂无公开动态",
}


CHINESE_CARDS = {
    "bilibili": '<picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/contact/card-bilibili-dark.png?v=card-v7" /><source media="(prefers-reduced-motion: reduce)" srcset="assets/contact/card-bilibili-light.png?v=card-v7" /><source media="(prefers-color-scheme: dark)" srcset="assets/contact/card-bilibili-dark.webp?v=card-v7" /><img src="assets/contact/card-bilibili-light.webp?v=card-v7" width="412" height="84" alt="B 站 · 烟囱鸭，动画区养老，更新看缘分" /></picture>',
    "rednote": '<picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/contact/card-rednote-dark.png?v=card-v7" /><source media="(prefers-reduced-motion: reduce)" srcset="assets/contact/card-rednote-light.png?v=card-v7" /><source media="(prefers-color-scheme: dark)" srcset="assets/contact/card-rednote-dark.webp?v=card-v7" /><img src="assets/contact/card-rednote-light.webp?v=card-v7" width="412" height="84" alt="小红书 · 烟囱鸭，图比话多，偶尔发疯" /></picture>',
    "site-mail": '<picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/contact/card-site-mail-dark.png?v=card-v7" /><source media="(prefers-reduced-motion: reduce)" srcset="assets/contact/card-site-mail-light.png?v=card-v7" /><source media="(prefers-color-scheme: dark)" srcset="assets/contact/card-site-mail-dark.webp?v=card-v7" /><img src="assets/contact/card-site-mail-light.webp?v=card-v7" width="412" height="84" alt="站点邮箱，正经事，走这边" /></picture>',
    "qq-mail": '<picture><source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="assets/contact/card-qq-mail-dark.png?v=card-v7" /><source media="(prefers-reduced-motion: reduce)" srcset="assets/contact/card-qq-mail-light.png?v=card-v7" /><source media="(prefers-color-scheme: dark)" srcset="assets/contact/card-qq-mail-dark.webp?v=card-v7" /><img src="assets/contact/card-qq-mail-light.webp?v=card-v7" width="412" height="84" alt="QQ 邮箱，摸鱼聊天，敲门就好" /></picture>',
    "alipay": '<picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/support/card-alipay.png?v=support-v2" /><img src="assets/support/card-alipay.webp?v=support-v2" width="272" height="166" alt="支付宝收款码：请我喝杯冰美式" /></picture>',
    "wechat": '<picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/support/card-wechat.png?v=support-v2" /><img src="assets/support/card-wechat.webp?v=support-v2" width="272" height="166" alt="微信收款码：发个红包也不嫌少" /></picture>',
    "afdian": '<picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/support/card-afdian.png?v=support-v2" /><img src="assets/support/card-afdian.webp?v=support-v2" width="272" height="166" alt="爱发电赞助页：想长期投喂，走这边" /></picture>',
}


def translate(text):
    for en, zh in COPY.items():
        text = text.replace(en, zh)
    return text


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(re.sub(r"[ \t]+\n", "\n", text), encoding="utf8", newline="\n")


def main():
    for name in ("README", "PROJECTS"):
        src = (ROOT / f"{name}.md").read_text(encoding="utf8").split("\n\n", 1)[1]
        back = (
            "https://github.com/yancongya" if name == "README" else BASE + "PROJECTS.md"
        )
        src = src.replace(
            "(https://github.com/yancongya)", f"({BASE}README.zh-CN.md)"
        ).replace(BASE + "PROJECTS.md", BASE + "PROJECTS.zh-CN.md")
        src = re.sub(
            r"assets/(profile-hero|stats/|github-public-activity|github-activity-grid)",
            r"assets/zh-CN/\1",
            src,
        )
        if name == "README":
            src = re.sub(
                r'<img src="assets/(?:support|contact)/card-([a-z-]+)\.svg"[^>]*>',
                lambda m: CHINESE_CARDS[m[1]],
                src,
            )
        write(
            ROOT / f"{name}.zh-CN.md",
            f'<p align="right"><a href="{back}">English</a>  /  <strong>简体中文</strong></p>\n\n'
            + translate(src),
        )
    for pattern in (
        "profile-hero*.svg",
        "stats/*.svg",
        "github-public-activity*.svg",
        "github-activity-grid.svg",
    ):
        for file in ASSETS.glob(pattern):
            src = file.read_text(encoding="utf8")
            if file.name.startswith("github-"):
                for en, zh in LABELS.items():
                    src = src.replace(f">{en}</text>", f">{zh}</text>").replace(
                        f"UTC · {en} ·", f"UTC · {zh} ·"
                    )
                src = (
                    re.sub(r"(\d+) events", r"\1 条记录", src)
                    .replace("through ", "截至 ")
                    .replace("No data", "暂无数据")
                )
            else:
                src = translate(src)
            write(ASSETS / "zh-CN" / file.relative_to(ASSETS), src)


if __name__ == "__main__":
    main()
