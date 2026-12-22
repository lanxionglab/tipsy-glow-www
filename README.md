# tipsy-glow-www

Tipsy Glow（微醺）多语言官网，自定义域名 `tipsyglow.corebug.top`，GitHub Pages 托管（仓库根目录即站点根）。

- 12 种语言：`/en/ /zh/ /zh-hant/ /ja/ /ko/ /es/ /fr/ /de/ /pt/ /ru/ /ar/(RTL) /id/`，根 `/` 为 x-default，按浏览器语言自动跳转（爬虫不跳，手动选择会记住）。
- 生成：`python3 scripts/build.py`（依赖仅 Python 3；文案在 `scripts/l10n.py`，样式在 `scripts/style.css`），产物已提交。
- 校验：`python3 -m http.server 8791` 后运行 `python3 scripts/check.py`（404、hreflang、sitemap）。
- 隐私政策**不在本仓库**：页脚链接指向 https://lanxionglab.github.io/tipsy-glow/ （`tipsy-glow` 仓库，不要给它绑自定义域名，否则旧地址会被 301）。
- 截图仅使用 afterglow 仓库 `store/google-play/` 中的公开商店素材。
