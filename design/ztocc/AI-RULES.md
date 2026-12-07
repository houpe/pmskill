# ZTOCC UI 规则（给 AI 编码助手）

> 放到项目根目录，命名 `AGENTS.md` / `CLAUDE.md` / `.cursorrules` 均可，与 `DESIGN.md` 同级。
> 精简版硬规则；完整依据见 `DESIGN.md`，色值真值见 `ztocc-tokens.json`。
> 目标项目若已有 `AGENTS.md` / `CLAUDE.md`，合并而非无脑覆盖。
>
> 先自动判断三种风格：官网 / 后台管理 / 移动端小程序。本文件的桌面硬规则只用于**后台管理**；小程序见 `mobile/DESIGN.mobile.md`，官网不套后台密度。

## 你必须遵守

1. **青色只有两个，以后台为准**：淡青（品牌青）`#00BEBE`、深青 `#00263C`（后台侧栏底）。禁止出现 `#409EFF`、`#79BBFF`、`#A0CFFF`、`#C6E2FF`、`#D9ECFF`、`#ECF5FF`（Element 默认蓝及色阶），也禁止 `#00B9B9` / `#01BEBE` / `#06B0B0` / `#00DDDD`（非标准青）和 `#004B64` / `#1F2D3D`（非标准深青）。
2. **颜色只走变量**：`var(--el-color-primary)` / `var(--ztocc-brand)`，不写字面量。
3. **卡片公式**：白底 + `1px solid #EBEEF5` + 圆角 8px + **无阴影**。阴影只给弹窗、下拉、门户登录卡。
4. **正文 14px / 行高 22px**，最小字号 12px。不要用 300 及以下字重。
5. **布局间距只用 4 的倍数**（4/8/12/16/20/24/32/40）。控件自身内距有实测例外（输入框 `8px 15px`、表格 td `2px 0`、弹窗 body 10px、分组卡 `margin-bottom 15px`），只用于对应控件，不回流成布局间距；不要 5px、7px、13px、14px、33px。
6. **页面底色只有一种**：业务页 `#F3F9FE`，纯表单页 `#F2F3F5`。不要 `#F9F9F9`、`#F0F2F5`。
7. **控件高 32px**（大 40 / 小 24），按钮内距 `8px 15px`，圆角 4px。
8. **文字三级**：`#303133` 标题 / **`rgba(0,0,0,0.8)`** 正文（JT 已覆写，比 `#606266` 更黑） / `#909399` 辅助。品牌青不做正文色（对比度不足）。
9. **看板三色 `#07C007` / `#FF932E` / `#FF0000` 只许出现在看板与告警组件内**，不得进入表格、表单、普通卡片。
10. **动效按角色分档**：hover / 颜色 150ms（`ease`）、输入框 focus 200ms（`cubic-bezier(0.645,0.045,0.355,1)`）、弹窗 / 页签 / 展开折叠 300ms；spinner 例外（旋转 2s `linear` 循环）。禁止 `infinite`（spinner 除外），禁止超过 400ms。
11. **中台骨架**固定：顶栏 56px 品牌青、侧栏 220px `#00263C`、内容区内边距 16px。
12. **表格（两套实现，别混）**：JT `el-table` 表头 `#FAFAFA`（600、居中、40px）；MY 门户 `el-table-v2` 表头白底 `#FFFFFF`（700、居中、39px）。行线 `#EBEEF5`、hover `#F3F9FE`；JT < 1024px 横向滚动，**不隐藏列**。
13. **链接**：表格/表单内操作链接用品牌青、**无下划线**；禁止出现浏览器默认蓝 `rgb(0,0,255)` + 下划线（现有页面 D6 就是这样）。
14. **输入框**：高 32px、圆角 4px；描边用 `box-shadow: 0 0 0 1px #DCDFE6 inset`（**不是 border**），focus 换 `#00BEBE`。
15. **按钮 hover 是变浅不是变深**：`#4ED5CC`（官方 color-5）；按压回 `#00BEBE`（`dark-2 #00999E` 只是色阶，不是按钮按压色）。别按"hover 加深"的直觉改。
16. **JT `el-table` 的 th 和 td 都是 40px 高**（MY 门户 `el-table-v2` 表头 39px），td 内距 `2px 0`。只设 th 会让行高塌。
17. **卡片用 `.ztocc-page`**（padding 12px / 圆角 8px / 白底），外层交给 `.app-container`（16px）。不要自己再包 padding，按钮间距用官方 16px 不是 12px。
18. **色阶只取官方 10 级**（`--ztocc-color-2`…`-10`），不要 lighten/darken 现算——`color-2` 偏绿，算不出来。
19. **灰阶全用 `rgba(0,0,0,x)`**，不用 hex；官方序列没有 `grey-8`，不是漏抄。
20. **语义色用官方值**：green `#00B90B`、red `#F00000`、orange `#FF7300`、yellow `#FFDE00`、sea-blue `#0092FF`。不是 Element 的 `#67C23A` / `#F56C6C`。
21. **浮层只有两种形态**：多开关无确认 → popover（4px 圆角 / `0 0 12px rgba(0,0,0,.12)`）；有表单要确认 → 960 弹窗（8px / 双层阴影）。**jt 没有侧滑抽屉**，长表单拆成分步页面。
22. **组件只用本端这套**：桌面端新页面/新组件用 `@zto/ztocc-ui` 的 Z 前缀组件（`ZButton`、`ZInput`、`ZTag`、`ZTable`、`ZPagination`、`ZDialog`、`ZForm`，业务列表 `ZtableColumn`，查询区 `ZheaderSearch`，通用表单 `ZmodelForm`）；存量 Element Plus 页面（`el-table`、`el-pagination`、`el-form`、`el-dialog`、`el-icon`）和客户门户 `el-table-v2` 可共存，只在需求触及时迁移。小程序用 `uni-ui`。别的组件库（Ant Design、Vant、TDesign、Naive UI、iView、Arco）和手写仿制的表格、分页、弹窗都不合规，报出来并写明换成本端哪个组件。
23. **logo 与 favicon 用官方文件**：官网 `ztocc-logo.png`、客户门户 `my-logo@2x.png`、中台 `jt-logo.png`，按 180×40 显示，不拉伸、不改色、不用文字或自绘图代替；favicon 用青色圆环版。文字 logo、色块 logo、拉伸变形都报。
24. **官方组件库 `@zto/ztocc-ui`**：包名必须带 `@zto/` 作用域（写成 `ztocc-ui` 会 404）；从公司私库 `https://npm.dev.ztoeco.com/` 安装，0.2.7 为验证基线。入口 `app.use(ZtoccUi)` 必须在 `app.mount()` 之前，并全局引入一次 `@zto/ztocc-ui/dist/style.css`；需要 `.ztocc-page` / 主题变量时再加 `@zto/ztocc-ui/style/index.scss`，两者不能互相替代。函数式 API 用 `ZMessage` / `ZMessageBox` / `ZNotification` / `ZLoading` 命名导入；图标从 `@zto/ztocc-ui/icons` 按需导入组件，不全局注册，不用 `prefix-icon="Search"` 字符串。Element Plus 可共存；新需求用 ztocc-ui，存量 `el-*` 页面按需求迁移，不做无收益的批量替换。

## 你不是在设计什么

- 不是玻璃拟态、不是霓虹渐变、不是大圆角卡片流。冷链物流的专业感靠**留白 + 描边 + 克制的青**，不靠装饰。
- 不是营销页。后台页面不做全幅大图、不做滚动视差、不做循环粒子。
- 不是绿色体系。看到 `#268F61`、Bootstrap 毛玻璃导航 → 那是**原型平台**页面，规则不同，别在这里套用。

## 动效（2026-12-04 实测补充）

- **缓动只用两条**：`cubic-bezier(0.645, 0.045, 0.355, 1)`（进场/输入框）、`ease`（颜色/按钮）。`linear` 只给 spinner。
- **按角色分档**：hover / 颜色变化 **150ms**；输入框 focus（`box-shadow`）**200ms**；弹窗 / 页签 / 展开折叠 **300ms**。现网按钮硬编码 0.1s（D20），与输入框 0.2s 不同步，新代码不要复制。
- **spinner 例外**：旋转 **2s 一圈**（`linear`）、dash **1.5s**（`ease-in-out`），是唯一的 infinite 循环。
- 不要写 `animation: ... infinite`（spinner 除外），也不要写 `animation-delay`。

## 图标

- 图标是 **iconfont 导出的 SVG**：`viewBox="0 0 1024 1024"`、单 `<path>`、**纯 fill 无 stroke**。
- **不要加 `stroke`**，1024 网格填充路径描边会糊成一坨。
- 尺寸只有 **12 / 13 / 14 / 18** 四档，**没有 16 和 20**，不要引入。
- 不要混用 24 网格描边图标（Lucide / Feather），视觉重量差一档。
- 颜色用 `fill: currentColor` 跟随文字，不要单独指定色值。

## 加载与空态

- loading 遮罩统一 **`rgba(255,255,255,0.5)`**（现网 0.9 与 0.5 并存，D19）。
- spinner 固定 **42×42**、`stroke-width: 2`、颜色跟 primary；**不带「加载中」文案**。
- **不要自己加骨架屏** —— jt 中台已扫页面 0 个（未采 my 门户，别推断全站）。要加就整站一起加。
- 空态统一「**暂无数据**」四字，不要写「暂无内容」「没有数据」。

## 文案

- **全中文、不中英混排、不加标点**（句号、冒号、感叹号都不加）。
- 按钮 **2–4 字**，动词开头（新增 / 保存 / 返回首页）或纯名词（政策汇总）。不写「请」「点击」，不加省略号。
- 表单 label **2–5 字，不带冒号**（冒号由样式补）。
- 页签用动宾「**录X单**」。
- 校验错误写用户能改的动作（「参数不能为空」），**不写技术原因**，不带句号。

## 字距

- **不要写 `letter-spacing`**。jt 中台全页 0 处非 `normal`，中文靠字号与字重分层。西文确需微调请限定 `:lang(en)`。

## 交付前自检

核对 `DESIGN.md` §11 检查清单逐条过。自检：以本文件所在目录为基准运行 `node check.mjs <目录或文件> --json`（只读静态启发式，扫硬编码色值/非标间距/小字号/非 ZTOCC 组件库依赖；`install.sh` 会把脚本随 `ztocc-design` 技能一起装）。布局节奏、视觉重心、组件状态仍需人工看。
