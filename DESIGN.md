---
name: ztocc-design
description: 设计、实现或验收中通冷链官网、鲸天中台或客户门户的页面与原型时使用。
---

# ZTOCC 界面设计规范

[完整规范](design/ztocc/DESIGN.md) · [小程序规范](design/ztocc/mobile/DESIGN.mobile.md) · [AI 规则](design/ztocc/AI-RULES.md) · [带来源的设计变量](design/ztocc/ztocc-tokens.json) · [主题 CSS](design/ztocc/globals.css) · [已知缺口](design/ztocc/GAPS.md)

下方是给产品经理、研发和 `uier` 共用的速查。桌面三站与小程序来自团队提供的 2026-12-04 提取包；小程序是 uni-app 静态扫源码，不是真机。本项目另用 ego lite 核对了官网首页、客户登录表单和鲸天会话过期提示。

<!-- bundle:start -->
## ZTOCC：先自动判断三种风格，再选组件

不用先让用户报产品端。根据项目文件、依赖、路由和页面结构自动判断：**移动端小程序 / 后台管理 / 官网**。判断不了时写明假设，不硬套。手机端 H5 页面（浏览器里打开的手机页）归到移动端这一端，规范参照小程序规范，`rpx` 按 375 宽换算（1rpx = 0.5px）。

**默认按 ZTOCC 规范从严核对。** 只要用户没有明说「这不是 ZTOCC 项目」「不套 ZTOCC 规范」，页面就按所属端的规范逐项核对，不符合的每一处都进【有问题】，写清「现状 → 应改成什么」。存量页面里的历史偏差照样报，只是来源标「既有」，不算本次引入。已批准的设计稿与规范不一致时也报，注明「设计稿如此」，交产品确认。业务原型跟随它要模拟的产品，不因“是原型”就换绿色；只有 AxureZtocc 原型平台自身或明确指定 `ztoccui` 时，才用 `#268F61` 绿系。

| 怎么认 | 风格 | 框架和组件 | 不要混用 |
|---|---|---|---|
| `pages.json`、`uni.scss`、`rpx`、`uni-ui` | 移动端小程序（手机端 H5 参照） | 设计宽 750、单位 `rpx`：正文 28rpx、次要 24rpx、页边 32rpx；主按钮 88rpx 高、44rpx 圆角；卡片 20rpx 圆角、16rpx 内边距。 | 不搬桌面 32px 控件、`el-table` 或 `ztoccui` 绿系；`88rpx` 只在 375px 宽视口等于 44px。 |
| 登录后应用、侧栏 + 顶栏、表格/表单密集；`jt.ztocc.com/dashboard`、`/app/#/scanning/manage`；`el-table`、深青侧栏 | 后台管理 · 鲸天 | 业务壳顶栏 56px、深青侧栏 220px，侧栏底 `#00263C`（标准值；旧框架变量 `#1F2D3D` 不再用）。扫描查询用 `el-table`：表头 `#FAFAFA`、14px/600，表头和数据行约 40px；行线 `#EBEEF5`。常规输入高 32px，网点录单的密集输入用 24px。 | 会话过期的 `.el-message-box` 宽 420px、圆角 4px，不是业务弹窗模板。不要用客户门户的白侧栏或虚拟表头来验鲸天。 |
| 登录后应用、侧栏 + 顶栏、表格/表单密集；`my.ztocc.com/`、`/#/logisticsTracking/orderInquiry`；`el-table-v2`、白侧栏 | 后台管理 · 客户门户 | 登录后顶栏 68px、白侧栏 210px、选中底 `#E4EEF6`，页签上圆角 8px。订单查询用 `el-table-v2`：**白表头**、14px/700，样本高 39px，空态文字 `#606266`。 | 账号登录是独立场景：`.submit-btn` 高 40px、圆角 100px，`.el-input__wrapper` 高 42px、圆角 20px；不要推广到下单按钮和普通业务表单。 |
| 公开营销页、全幅 Hero、品牌青导航、无登录侧栏；`ztocc.com/home` | 官网 | `.ztoHeader` 高 68px、底 `#00BEBE`；`.tabItem` 白字 14px/500。营销首页有全幅主视觉；`.industryModuleTitle` 为 20px/30px、600。 | 不把官网留白、图片或大标题套给作业列表。 |

### 技术栈是硬规定

| 端 | 标准技术栈 |
|---|---|
| 后台管理 · 鲸天、客户门户、官网 | Vue 3 + `@zto/ztocc-ui`（0.2.7 验证基线；Element Plus 可共存，存量 `el-*` 页面按需求迁移） |
| 移动端小程序、手机端 H5 | uni-app + uni-ui（H5 的规范参照小程序） |

检查第一步先看技术栈：`package.json`、入口 HTML 引了哪些脚本、有没有 `.vue` 文件。把 Vue 和 `@zto/ztocc-ui` 以文件形式放在 `vendor` 里引入也算标准栈；存量项目只有 Element Plus 不算技术栈不符合，但新写的页面和组件应优先用 `@zto/ztocc-ui`，报告里写清迁移范围。不是上表的栈（手写 HTML/JS、jQuery、React、别的组件库）时，报告最上面单列【技术栈不符合】：现在是什么、标准是什么、要迁的是一个页面还是整个前端，并在结论里直接问用户「要不要迁到 Vue 3 + @zto/ztocc-ui」。用户明确说不迁，才按现有栈继续往下查；不要默认让手写页面保留原样。实现请求遇到非标准栈的页面，先问清要不要迁，再动手。Axure 导出的原型、设计稿演示页不是产品页面，不提迁移；只对要上线的页面提。

### 官方组件库：@zto/ztocc-ui（新页面优先）

桌面端（鲸天、客户门户、官网）统一从公司私库安装 `@zto/ztocc-ui`，当前验证基线 `0.2.7`。包名必须带 `@zto/` 作用域，写成 `ztocc-ui` 会 404；文档站：`http://ztocc-ui.ztll-jcyy.ft.ztoeco.com/router/install.html`。

- **安装**：私库 `https://npm.dev.ztoeco.com/`。Yarn 项目 `yarn add @zto/ztocc-ui@0.2.7 --exact`，npm 项目 `npm install @zto/ztocc-ui@0.2.7 --save-exact`；沿用项目现有包管理器，不混用，不写死账号或 Token。
- **注册**：入口 `main.ts` 里 `app.use(ZtoccUi)`，必须在 `app.mount()` 之前；微前端每个 `createApp` 实例都要注册。
- **样式**：必须全局引入一次 `@zto/ztocc-ui/dist/style.css`；只注册插件不会加载组件 CSS。需要 `.ztocc-page`、`.ztocc-list-page` 或冷链主题变量时再加 `@zto/ztocc-ui/style/index.scss`；两者职责不同，不能互相替代。引入 SCSS 需要 Sass 编译能力。
- **组件**：模板用 `z-button`、`z-input`、`z-tag`、`z-table`、`z-pagination`、`z-dialog`、`z-form` 等 Z 前缀组件；业务列表用 `ZtableColumn`，查询区用 `ZheaderSearch`，通用表单用 `ZmodelForm`。不要假设每个全局组件都有根包命名导出，也不要照搬 Element Plus 的 unplugin Resolver 配置。
- **函数式 API**：`import { ZMessage, ZMessageBox, ZNotification, ZLoading } from "@zto/ztocc-ui"`；Options API 用 `this.$zmessage` 等。TypeScript 项目优先命名导入。
- **图标**：从 `@zto/ztocc-ui/icons` 按需导入组件，如 `import { Search } from "@zto/ztocc-ui/icons"`，再传给 `z-icon`；不要写 `ztocc-ui/icons`（少 `@zto` 会解析失败），不要全局注册全部图标，不要用 `prefix-icon="Search"` 字符串。项目原有 Element Plus 图标可以继续独立使用，不必再装 `@element-plus/icons-vue`。
- **与 Element Plus 共存**：`el-*` 和 `z-*` 可以同时注册；保留 Element Plus 自身样式，同时补 `dist/style.css`；项目业务覆盖样式最后引入，不在没有视觉回归时调整第三方样式顺序。新需求用 ztocc-ui，存量 `el-*` 页面只在需求触及时迁移，不做无收益的批量替换；引入 `style/index.scss` 后重点回归 Element Plus 的主题色、表格、按钮、弹窗、下拉和 Loading。
- **迁移**：先盘点旧组件注册、`zui/...` 导入、全局样式、工具函数和组件 API；有历史深层导入时用 `zui` 别名指向 `node_modules/@zto/ztocc-ui`，新代码直接用 `@zto/ztocc-ui`；不要机械把 `zui/utils/tools` 换成 `@zto/ztocc-ui/utils/tools`（当前只公开 `@zto/ztocc-ui/utils`）。Vite 2 项目可加 `optimizeDeps.exclude: ["@zto/ztocc-ui"]`；只有确认重复 Vue 运行时才加 `resolve.dedupe: ["vue"]`。确认新包覆盖使用中的能力后，再移除旧全局注册，避免同一 Vue 应用内两套同名组件互相覆盖。
- **验收**：`npm ls @zto/ztocc-ui vue --depth=0` 版本符合；`ZButton` / `ZInput` / `ZTag` 渲染正常；`v-model`、清空、点击事件正常，控制台无组件未注册；`ZMessage` 等函数式 API 正常；图标从 `@zto/ztocc-ui/icons` 正常；表格、表单、查询、弹层、`selectTable` 回归；与 Element Plus 共存页面没有主题色和布局回归；生产构建通过。`ZmodelForm` 的 `selectTable` 是 0.2.7 补回的，存量项目以 0.2.7 起步，重点回归搜索、单选/多选、分页和回显。
### 青色只有两个（以后台为准）

| 名称 | 值 | 用在哪 |
|---|---|---|
| 淡青（品牌青） | `#00BEBE` | 顶栏、主按钮、选中态、链接、分页当前页 |
| 深青 | `#00263C` | 后台侧栏底、深色块 |

官网、鲸天、客户门户、小程序都用这两个值。`#00B9B9`、`#01BEBE`、`#06B0B0`、`#00DDDD`、官网底条的 `#004B64`、旧框架侧栏的 `#1F2D3D` 都不合规，见到就报，建议换成上表对应的值。悬停 `#4ED5CC`、浅底 `#E8FFFB` 是品牌青的色阶，不算第三个青。

### 小程序（uni-app）是独立一套

`ztocc-wx-webapp` 与 PC 的 `@zto/ztocc-ui`（Element Plus 可共存）不通用，组件只用 `uni-ui`，青色与桌面用同两个值。新设计取：主色 `#00BEBE`，渐变 `270deg, #4ED5CC 0%, #00BEBE 100%`，页面底 `#F5F5F5`；语义色 success `#00B90B`、warning `#FF7300`、error `#F00000`。现网四个青（`#00B9B9` 142 处、`#00BEBE` 35、`#01BEBE` 27、`#00DDDD` 25）里只有 `#00BEBE` 合规，其余三处按既有偏差报，不算本次引入。白字配品牌青的对比度约 2.31:1，品牌命中不等于普通正文可读。完整值见[小程序规范](design/ztocc/mobile/DESIGN.mobile.md)。

### 新界面采用什么

- **颜色与状态**：品牌青 `#00BEBE` 用语义变量，不散写字面量。框架主按钮悬停**变浅**为 `#4ED5CC`，按下的背景回到 `#00BEBE`；`#00999E` 是 `dark-2` 色阶。浅底 `#E8FFFB`。不要混入 Element 默认蓝 `#409EFF` 及其浅色阶。现网能见到 `#00B9B9`（鲸天提示按钮）、`#01BEBE`（客户门户根变量）、`#06B0B0`（鲸天分页），都不是标准值，见到就报（来源标既有）。看板告警色不当作通用标签色。
- **密度与排版**：业务页浅底 `#F3F9FE`；白卡片、1px `#EBEEF5` 描边、8px 圆角，不用浮层阴影。外层 `.app-container` 内边距 16px，卡片 `.ztocc-page` 内边距 12px。正文 14px/22px，辅助文字不小于 12px。常规业务控件高 32px、圆角 4px；输入描线为 1px 内阴影。间距采用 4px 标尺，不强改已有组件的专用内边距。
- **浮层与反馈**：鲸天政策汇总与门户业务弹窗样本均为 960px、圆角 8px、双层阴影、半透明黑遮罩；标题分别为 18px/700 和 18px/600。无需确认的快捷设置用 popover；不要默认给鲸天增加抽屉。空列表通常写「暂无数据」。新设计颜色过渡 150ms、输入聚焦 200ms、弹窗/页签 300ms；加载旋转不套普通过渡时长。图标沿用现有填充式图标库，不混用另一套描边图标。
- **无障碍与窄屏**：白字配 `#00BEBE` 的对比度约 **2.31:1**，品牌命中不等于可读性通过。普通正文按 4.5:1 检查；需要改变字色或底色时标为改进方案，不能说是现行标准。鲸天桌面样本 1024px 未见横滚、800px 出现横滚；客户登录按钮在 390px 模拟视口曾左溢 150px。这不是三站的统一断点。真机、暗色和减弱动效未获同等证据。

### 实现界面时怎么落组件

先看目标项目的技术栈，不要先写 CSS：

- **组件只用本端这套**：桌面端新页面/新组件用 `@zto/ztocc-ui` 的 Z 前缀组件（`ZButton`、`ZInput`、`ZTag`、`ZTable`、`ZPagination`、`ZDialog`、`ZForm`，业务列表 `ZtableColumn`，查询区 `ZheaderSearch`，通用表单 `ZmodelForm`）；存量 Element Plus 页面（`el-table`、`el-pagination`、`el-form`、`el-dialog`、`el-icon`）和客户门户 `el-table-v2` 可以共存，只在需求触及时迁移。小程序用 `uni-ui`。出现别的组件库（Ant Design、Vant、TDesign、Naive UI、iView、Arco）或手写仿制的表格、分页、弹窗，判为不符合规范，建议换成本端组件；不要再手写一套表格，或拿 CSS 假装分页。
- **用户明说不迁的手写页面**：才保留现有类名和数据逻辑，只补缺失结构；表格要有工具条、表头、行、空态、分页。
- **表格**：表头 `#FAFAFA`、14px/600、行约 40px、行线 `#EBEEF5`；工具条和分页放在表格卡片内。
- **分页**：必须有总数、页码、每页条数；分页条高 38px，当前页品牌青底白字、圆角 2px、`min-width: 32px`，禁用态 `#C0C4CC`；切页只重渲染表格，不整页刷新。
- **图标**：用项目 iconfont 导出的填充式 SVG（`viewBox 0 0 1024 1024`、单 path、`fill: currentColor`、不加 stroke），尺寸只有 12 / 13 / 14 / 18 四档；`@zto/ztocc-ui` 的图标从 `@zto/ztocc-ui/icons` 按需导入组件（`import { Search } from "@zto/ztocc-ui/icons"`），再传给 `z-icon`，不要写 `ztocc-ui/icons`、不要全局注册全部图标、不要用 `prefix-icon="Search"` 字符串；Element Plus 图标同属填充式，可以继续独立使用。不要用 emoji、「＋」「⋯」文字代替，也不要引入 Lucide / Feather 这类 24 网格描边图标。
- **logo 与 favicon**：用所属端的官方文件——官网 `ztocc-logo.png`、客户门户 `my-logo@2x.png`、中台 `jt-logo.png`，统一按 180×40 显示，不拉伸、不改色、不用文字或自绘图代替；favicon 用青色圆环版。官方文件在仓库 `design/ztocc/assets/brand/`，安装后在本技能目录的 `brand/`，线上在 `https://pmskill.ztocc.work/brand/`。
- **按钮/标签/弹窗/表单**：主按钮 32px、4px 圆角；弹窗 8px 圆角、双层阴影、遮罩；输入 32px、聚焦品牌青。
- **验收**：实现后必须用真实浏览器量表头色、行高、分页状态、图标尺寸、logo 尺寸、弹窗位置和 375px 窄屏；只报代码不算完成。

仓库里的 `design/ztocc/recipes/` 有完整示例；安装包内以本节为准。

### 如何验收

`uier` **只有被点名才运行**。审查请求只校验、不改代码；用户明确要求设计、修改或新增界面时才写代码，改完仍用 ego lite 在真实浏览器里自检。用 ego lite 在目标组件和状态上读 `getComputedStyle`、可见边界与交互结果，不只读 `:root`（鲸天微前端有多层变量）。报告记录「路由、视口、选择器、状态、同端参照、预期 → 实测、影响」。规范项逐条核对：两个青、禁用蓝、间距是不是 4 的倍数、字号下限、卡片无阴影、圆角、动效、图标样式、组件类名（`z-*` / 存量 `el-*` / `uni-ui`）、组件库接入（`app.use(ZtoccUi)`、`dist/style.css`、`@zto/ztocc-ui/icons`）、logo 文件与尺寸；不符合就进【有问题】并写「现状 → 改成什么」。缺依据写「规格缺口」；没权限、没看到或无法判图写「未验证」。旧缺陷标「既有」，仍然要报；静态检查命中不算渲染证据，要到浏览器确认。

静态检查器随 `ztocc-design` 技能安装。定位并运行（一条命令，可直接粘贴）：`D="${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}/skills/ztocc-design"; [ -f "$D/check.mjs" ] || D="$HOME/.agents/skills/ztocc-design"; node "$D/check.mjs" <页面所在目录或改动文件> --json`；工作区自带 `design/ztocc/check.mjs` 时优先用工作区的。退出码 0 表示扫描完成且无严重命中（仍可能有警告），1 表示有严重命中，2 表示没有完成扫描。输出里的 `summary` 是各规则的真实条数，`findings` 每条规则最多列 40 条。🚫 级命中到浏览器确认渲染后再进【有问题】。两处都没有检查器才只靠上面的依据，不联网取。没有浏览器则只报实际完成的静态检查，不声称实测通过。

### 什么时候不套 ZTOCC 规范

只有用户明说「这不是 ZTOCC 项目」「不套 ZTOCC 规范」时，ZTOCC 规范才只作参考、不判缺陷，改按**项目自身**的需求、设计稿和现有组件提修改建议，缺依据写「规格缺口」。自动判断只用来分辨是哪一端（小程序 / 鲸天 / 客户门户 / 官网），分辨不出就写明假设，不因此放宽。

<!-- bundle:end -->

## 团队怎么用

- **产品经理**：「用 `ztocc-design` 设计**客户门户**订单查询的空状态，保留现有表头和页签。」
- **研发**：先查[同端组件规格](design/ztocc/DESIGN.md)，实现时复用目标项目已有组件，只用本端这套组件库。`globals.css` 是可选实现参考，含 Element 全局规则；不要为校验旧页面直接全局引入。
- **验收**：「用 `uier` 校验**鲸天**扫描查询的表头和分页，给出目标组件的实测值，区分历史偏差与本次回归。」
- **安装与维护**：`./install.sh` 将上述速查注册为 `ztocc-design` 的技能文件，并随带 `check.mjs`、`AI-RULES.md` 与官方 logo（`brand/`）；`uier` 清单也内置同一段。只手动导入 marketplace JSON 时，校验规则仍在，但不会装设计技能、检查器和 logo。更新速查时同步到下一个未发布的 `uier` 包，并跑 `python3 -B -m unittest discover -s tests -p test_manifests.py -v`。仓库只分发设计资料，不分发原始业务页、账号、二维码或订单截图。
