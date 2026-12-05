# pmskill.ztocc.work 部署

主页在 `index.html`；C 服务器上是 `/opt/pmskill-site`。

## 设计依据

按本机风格卡 `claude-site-web`「Claude 暖陶纸感官网」实现，不是凭印象画的：

| 项 | 值 |
|---|---|
| 底色 | `#FAF8F4` |
| 主色 | `#B84B2A`（白字对比度 5.15:1） |
| 主文字 / 次要 | `#1C1917` / `#57534E` |
| 边框 | `1px #E5DFD5` |
| h1 | 衬线 `Georgia, "Songti SC", serif`，600 |
| 正文 | 系统无衬线 15.5px / 1.7（卡片、步骤、FAQ、链接、按钮同用这一档，不另设相近字号） |
| 导语 | 无衬线 16px / 1.7，次要文字色 |
| 小节标题 | 无衬线 19px / 600 / 1.4；卡片标题同字号，但用衬线 |
| 步骤小标题 | 无衬线 16px / 600 |
| 小字 | 12px / 1.5（卡片标签、图注、页脚） |
| 等宽文字 | 13px（安装命令、行内代码、文件名；窄屏安装命令 12px） |
| 深主色 | `#9E3D21`，只用于 12–13px 的小字和悬停态（在 `#F2EEE6` 上 5.78:1） |
| 按钮圆角 | 10px |
| 卡片圆角 | 20px + `0 12px 32px -14px rgba(28,25,23,.08)` |

字体全部走系统栈，不加载 webfont。中文标题落在宋体（Songti SC），这正是 Claude 中文观感的来源。

风格卡位置：`/Users/houpe/Documents/artdesign/styles/claude-site-web/DESIGN.md`。

## 部署

站点同时对外提供五样东西，改了哪个就传哪个：

```bash
scp index.html root@43.142.62.70:/opt/pmskill-site/
scp install.sh root@43.142.62.70:/opt/pmskill-site/
scp -r design/ztocc/assets/brand root@43.142.62.70:/opt/pmskill-site/brand
scp -r <报告目录> root@43.142.62.70:/opt/pmskill-site/sample-report
scp -r assets root@43.142.62.70:/opt/pmskill-site/
```

- `install.sh`：主页上那条安装命令就是从这里取的，必须与仓库里的逐字节一致。
- `brand/`：官方 logo 与 favicon。`uier` 换 logo 时从这里取官方文件，`install.sh` 的远程模式也从这里不取（它走 GitHub 镜像）。
- `sample-report/`：主页「看样例报告」链到这里的 `report.html`。用 `uier` 在 `tests/evals/ztocc-list/fixture` 上跑一次生成，整目录上传（含 `shots/`）；换样例就整目录覆盖，报告里的截图路径是相对 `shots/` 的。
- `assets/`：首页首屏的两张报告截图，都存 2 倍图（桌面 `report-preview.webp` 1120×386、窄屏 `report-preview-m.webp` 414×532，写的是 CSS 像素）。换样例报告后要重截：在线上报告页先隐藏报告页的 `header .meta`（否则标题条下是一段元数据小字），再用 2 倍像素截首屏，桌面从标题条截到统计块下沿，窄屏 414 宽截到第一行统计卡（390 宽会让报告标题末字孤行）；压成 WebP 后替换，并同步改 `index.html` 里 `<picture>` 的宽高和窄屏的 `aspect-ratio`。

站点由 `pmskill-site` nginx 容器（shared_edge 网络）提供，Caddy 站点块在 `/opt/caddy/Caddyfile` 末尾。
改完 Caddyfile 执行 `docker exec caddy caddy reload --config /etc/caddy/Caddyfile`。

## 自检

改完必须开真实浏览器量，不能只看代码：

- 1280 与 375 两个宽度无横向溢出
- 主按钮白字对比度 ≥ 4.5:1
- h1 在桌面与窄屏都保持 2 行以内
- 页面文本里没有 em-dash
- 页面实际用到的字号与上表一一对应，不出现表外字号（h1 的 `clamp` 区间除外）
- 区块之间不画通栏线，分隔线与内容列同宽
- 命令、路径、带连字符的产品名不从词中间断行（窄屏安装命令只允许在 `/` 后面断）
- 窄屏 390×844 首屏内能看到报告预览图里红色「技术栈不符合」块的标题
