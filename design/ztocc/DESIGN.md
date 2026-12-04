# ZTOCC / 中通冷链 设计系统

> 从 **ztocc.com**（官网）、**my.ztocc.com**（客户服务平台）、**jt.ztocc.com**（鲸天系统中台）三个真实运行环境提取（2026-12-04 实测）。
> 小程序（uni-app）是独立体系，见 [`mobile/DESIGN.mobile.md`](mobile/DESIGN.mobile.md)。
> 原始采集证据本地留存、未随项目分发；机器可读值见 `ztocc-tokens.json`。
> 本文档供 **产品经理写需求、UI 做设计检查、研发写代码** 三方共用同一套判据。

---

## 0. 先读这一节：三种界面风格

同属 ztocc 品牌，但按界面风格只分三种：**官网 / 后台管理 / 移动端小程序**。后台管理再分鲸天与客户门户两端，组件细节不互判。判断从项目文件、依赖、路由和页面结构来，不需要用户先报产品端；判断不了时写明假设。

| 风格 | 对应站点 | 视觉基调 | 主色 | 技术栈 | 怎么认 |
|---|---|---|---|---|---|
| 官网 | ztocc.com | 全幅大图 + 品牌青导航 + 深青底条 | `#00BEBE` / `#004B64` | Vue + Element 组件 + 自研布局 | 公开营销页、全幅 Hero、无登录侧栏 |
| 后台管理 · 鲸天 | jt.ztocc.com | 深青侧栏 + 白色内容区 + 数据看板 | `#00BEBE` / 侧栏 `#00263C` | Element Plus + micro-app 微前端 | 登录后应用、侧栏 + 顶栏、`el-table`、深青侧栏 |
| 后台管理 · 客户门户 | my.ztocc.com | 浅色插画背景 + 白色浮起登录卡 | `#01BEBE` | **Vue 3 + Element Plus**（实测 `[data-v-app]` 存在、`window.Vue` 不存在、用 `el-table-v2`） | 登录后应用、白侧栏、`el-table-v2` |
| 移动端小程序 | ztocc 小程序 | 轻量、单列、触控优先 | `#01BEBE` | uni-app + uni-ui | `pages.json`、`uni.scss`、`rpx`、`uni-ui` |

**例外**：`ztoccui`（AxureZtocc 原型平台，品牌绿 `#268F61`、Bootstrap 5、毛玻璃导航）是原型评审平台，不算第四种产品风格。只有明确是原型平台自身或指定 `ztoccui` 时，才用绿系。

> 检查 UI 时先自动判断三种风格；后台管理再按 `el-table` / `el-table-v2` 和侧栏颜色区分鲸天与客户门户。两边混判必出错。

---

## 1. 视觉主题与氛围

- **品牌调性**：冷链物流的专业感 + 轻科技。冷色青蓝为主，大量留白，信息密度中等偏上（后台）/ 偏低（官网）。
- **核心关键词**：清爽、可信、克制、数据前置、无装饰性渐变（除数据看板的目标卡）。
- **色彩氛围**：亮色系。白卡片 + 极浅青灰底 + 一点高饱和青作唯一强调色。深色只用于侧栏与页脚，作为"框架"而非"内容"。
- **布局风格**：后台为「固定顶栏 + 固定侧栏 + 可滚动内容区」三区结构；官网为「品牌青导航 + 全幅 Hero + 白底内容带」。
- **装饰特征**：官网用真实冷链商品影像；门户用等距 3D 浅青插画；中台用满屏 ZTO 水印与极小图标。
- **图片风格**：实拍（官网）/ 等距插画（门户）/ 线性图标 FontAwesome 或 Element 内置图标（中台）。
- **不适用场景**：不要把这套青系用于**儿童/食品零售 C 端活动页**（饱和度不足、显冷）；也不要把营销站的深青大色块搬进后台表单页。

---

## 2. 色彩系统

### 2.1 品牌色（唯一真值）

| 名称 | 值 | 用途 | 禁用 |
|---|---|---|---|
| `brand` | `#00BEBE` | 主按钮、导航底、选中态、关键数字强调 | 不做大面积正文背景 |
| `brand-hover` | **`#4ED5CC`** | 悬停 —— **官方是变浅，不是变深** | 别自己调深 |
| `dark-2` | **`#00999E`** | 官方 dark-2 色阶（深一档；**按钮 active 回品牌青，不用此值**） | 不做按钮按压色 |
| `brand-tint` | **`#E8FFFB`** | 选中行浅底、标签底、进度槽 | 不做卡片主背景 |
| `brand-ink` | **`#1F2D3D`** | 侧栏底（官方）；线上 jt 实测为 `#00263C`，见 D9 | 不做正文文字色 |
| `brand-deep` | `#004B64` | 官网底部查询条 | 不做按钮 |

**官方 10 级色阶**（`reference-official-framework/tokens.css`，源 `ztocc-phecda-web/variable.scss`）：

| 级 | 值 | 用途 |
|---|---|---|
| `color` | `#00BEBE` | 主色 |
| `color-2` | `#24C7C2` | 未接进 Element 变量（悬空） |
| `color-3` | `#AFF1E8` | light-7 |
| `color-4` | `#7CE3D9` | light-5 |
| `color-5` | `#4ED5CC` | light-3，**按钮 hover** |
| `color-6` | `#E8FFFB` | light-9，最浅底 |
| `color-7` | `#00999E` | dark-2 |
| `color-8` | `#007A83` | 深色文字 |
| `color-9` | `#005D68` | 更深 |
| `color-10` | `#00424D` | 最深 |

> 色阶不是等比调亮，是手挑的：`color-2` 比主色**亮而偏绿**，`color-7/8/9/10` 是往青绿深处走。自己用 lighten 算会偏。**light-8 是唯一硬编码值 `#D7F8F4`**，其余全走变量（D10）。

**现有三处字面量必须收敛为一个**：`#00BEBE`（官网与中台按钮）、`#00B9B9`（中台 primary 按钮）、`#01BEBE`（门户变量）。三者肉眼无差，但拼页时会出现接缝。

### 2.2 中性色

| 名称 | 值 | 用途 |
|---|---|---|
| `canvas` | `#F3F9FE` | 业务页面底（首选） |
| `canvas-alt` | `#F2F3F5` | 纯表单页底（次选，勿与上者混用于同屏） |
| `card` | `#FFFFFF` | 卡片、面板、弹窗 |
| `text-primary` | `#303133` | 标题、关键数字 |
| `text-regular` | **`rgba(0,0,0,0.8)`** | 正文、表格内容（实测值；白底上混出约 `#333`，比 `#606266` 明显更黑。`#606266` 是 Element 默认，JT 已覆写） |
| `text-secondary` | `#909399` | 辅助说明、字段标签 |
| `text-placeholder` | `#A8ABB2` | 占位符、禁用文字 |
| `border` | `#DCDFE6` | 输入框、卡片描边 |
| `border-light` | `#E4E7ED` / `#EBEEF5` | 卡片内分隔线、表格行线 |
| `on-brand` | `#FFFFFF` | 品牌色底上的文字（唯一允许） |

### 2.3 语义色

| 语义 | 值 | 说明 |
|---|---|---|
| success | `#67C23A` | Element 默认，未覆写 |
| warning | `#E6A23C` | 同上 |
| danger | `#F56C6C` | 表单校验、删除按钮 |
| info | `#909399` | 中性提示 |

**数据看板专用（jt 特有的高饱和三色）**：

| 语义 | 值 | 用在哪 |
|---|---|---|
| 未预警 / 已完成 | `#07C007` + 底 `#CFF3D8` | 红绿灯圆点、进度条 |
| 已经延误 | `#FF932E` | 圆点、数字 |
| 严重延误 | `#FF0000` | 圆点、角标、告警数字 |

> 这套高饱和色**只允许出现在看板与告警**。表格正文、表单标签里出现 `#FF0000` 即判违规——那是 Element 的 `danger` 职责。

### 2.4 三级规范

| 级别 | 规则 |
|---|---|
| ✅ 推荐 | 颜色一律走 CSS 变量（`--el-color-primary` / `--brand`），不写字面量 |
| ✅ 推荐 | new 代码用语义名（`--color-brand`、`--color-text-secondary`），便于后续换皮 |
| ⚠️ 允许 | 看板类页面使用 `#07C007/#FF932E/#FF0000` 三色，但需集中在看板组件内 |
| 🚫 禁止 | 出现 Element 默认蓝 `#409EFF` 及其色阶 `#79BBFF/#A0CFFF/#C6E2FF/#D9ECFF/#ECF5FF`（见 §10 缺陷 D1/D3） |
| 🚫 禁止 | 正文文字用 `brand` 青（对比度 2.4:1，不达标） |
| 🚫 禁止 | 同一屏出现两种页面底色 |

---

## 2.5 官方框架对照（权威源）

来源：`reference-official-framework/tokens.css`
头注释写明「主题变量取自 **ztocc-phecda-web** 的 `variable.scss` / `commonPage.scss` / `zstyle.scss`」。

**这是目前唯一能拿到「级」的源**——线上三站只能逐个元素量，拿不到完整色阶与灰阶。凡与实测冲突，以「线上实测」为渲染真相、以「本文件」为设计意图，冲突项单列（D8/D9）。

### 灰阶（`ztocc-grey-*`，全用 rgba 不用 hex）

| token | 值 | 典型用途 |
|---|---|---|
| `black` | `rgba(0,0,0,0.8)` | 正文（= `--el-text-color-regular`） |
| `grey` | `rgba(0,0,0,0.4)` | 次要文字、标签字 |
| `grey-1` | `rgba(0,0,0,0.02)` | 极浅底 |
| `grey-2` | `rgba(0,0,0,0.08)` | 分割、浅底 |
| `grey-3` | `rgba(0,0,0,0.2)` | placeholder |
| `grey-4` | `rgba(0,0,0,0.3)` | 禁用文字 |
| `grey-5` | `rgba(0,0,0,0.5)` | 图标 |
| `grey-6` | `rgba(0,0,0,0.6)` | 次要标题 |
| `grey-7` | `rgba(0,0,0,0.7)` | 强调次要 |
| `grey-9` | `rgba(0,0,0,0.9)` | 近黑标题 |

> 注意没有 `grey-8`——官方序列本身就跳号，别以为是漏抄。

### 语义色（与 Element 默认不同）

| token | 值 | 说明 |
|---|---|---|
| `red` | `#F00000` | 比 Element `#F56C6C` 更红更硬 |
| `orange` | `#FF7300` | |
| `yellow` | `#FFDE00` | |
| `green` | `#00B90B` | 比 Element `#67C23A` 更绿更饱和 |
| `sea-blue` | `#0092FF` | 信息类 |

### 标签四态（官方 `.el-tag--*` 实测值）

| 类型 | 字色 | 底色 |
|---|---|---|
| primary | `#00BEBE` | `#E8FFFB` |
| success | `#00B90B` | `#EAFFE8` |
| warning | `#FF7300` | `#FFF6E8` |
| danger | `#F55C6C` | 未定义（只有字色，见 D11） |

### 表格（官方 `.el-table` 覆写）

| 项 | 值 |
|---|---|
| th / td 高 | **40px**（两边都是，不是只有表头） |
| td 内距 | `2px 0` |
| 字号 | 14px |
| th 底 | 因 D8，实际是 `#FAFAFA` |
| 空态最小高 | 110px |
| 边框 | `#EBEEF5`（`--el-table-border-color`） |

### 卡片与列表布局（官方公共类）

| 类名 | 规格 |
|---|---|
| `.app-container` | `padding: 16px`（外层留白，业务页不自己加） |
| `.ztocc-page` | `padding: 12px`、白底、圆角 **8px** |
| `.ztocc-page .el-button + .el-button` | 左距 **16px**（不是 Element 默认 12px） |
| `.ztocc-list-page` | `flex column`、`height 100%`、`overflow-y auto` |
| `.ztocc-list-page .tableDivCom` | `flex 1`、纵向 flex（表格撑满剩余高度） |
| `.flex-right` | 右对齐 flex 行 |
| `.list-toolbar` | `margin-bottom: 12px` |
| `.list-pagination` | `padding-top: 4px`（贴卡片底部） |

### 主按钮 hover 方向

官方注释原话：「*hover 使用主题色浅色系，保持品牌色一致*」——`--el-button-hover-bg-color: var(--ztocc-color-5)` = **`#4ED5CC`（变浅）**。
按压反而是 `--ztocc-color`（回到主色）。`dark-2 #00999E` 只是色阶（`--el-color-primary-dark-2`），**不是按钮按压色**。和「hover 加深」的通用直觉相反，**照做，别改**。

### 字体栈（官方 body）

```
Helvetica Neue, Helvetica, PingFang SC, Hiragino Sans GB, Microsoft YaHei, Arial, sans-serif
```

不用 Inter / Roboto。`-webkit-font-smoothing: antialiased` + `text-rendering: optimizeLegibility`。

---

## 3. 字体系统

### 3.1 字族

| 角色 | 值 | 用在哪 |
|---|---|---|
| 后台 UI | `"Helvetica Neue", Helvetica, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "微软雅黑", Arial, sans-serif` | jt 中台全部 |
| 外壳/系统层 | `-apple-system, system-ui, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif, "PingFang SC-Regular", "PingFang SC"` | jt 外壳 body |
| 官网 | `"Microsoft YaHei", SimHei, "PingFang SC", "Hiragino Sans GB", Arial, sans-serif` | ztocc.com |
| 门户 | `Avenir, Helvetica, Arial, sans-serif` | my.ztocc.com |

> 四套栈并存是历史遗留。**新页面统一用第一行（后台 UI 栈）**，它与 macOS/Windows 中文渲染都稳。`Avenir` 只在门户保留，因为它承载了那个页面的轻盈感。

### 3.2 字号层级

| 层级 | 字号 | 行高 | 字重 | 取值来源 |
|---|---|---|---|---|
| 页面大标题 | 20–22px | 28px | 600 | Element `extra-large` 20px |
| 区块标题 | 18px | 26px | 600 | `large` |
| 卡片标题 | 16px | 24px | 500 | `medium` |
| **正文（默认）** | **14px** | **22px** | **400** | `base` 14px + `--el-font-line-height-primary` 24px |
| 次要说明 | 13px | 20px | 400 | `small` |
| 标签/时间 | 12px | 18px | 400 | `extra-small` |
| 看板大数字 | 26–32px | 1 | 600 | 实测看板数值 |

表头与正文同为 14px，靠 `font-weight` 与底色区分层级，**不靠字号放大**。

### 3.3 三级规范

| 级别 | 规则 |
|---|---|
| ✅ 推荐 | 正文 14px，行高 22–24px，中文不加字距 |
| ✅ 推荐 | 数字用等宽对齐（表格数值列 `font-variant-numeric: tabular-nums`） |
| ⚠️ 允许 | 官网 Hero 标题到 48px，但那是营销页专属 |
| 🚫 禁止 | 正文字号 < 12px |
| 🚫 禁止 | 一屏出现 4 种以上字号 |
| 🚫 禁止 | 用 `font-weight: 300` 以下（Retina 下发虚） |

---

## 4. 组件规范

所有尺寸来自实测计算样式，非估计值。

### 4.1 按钮

| 项 | 值 |
|---|---|
| 高度 | 40 / **32（默认）** / 24 |
| 内边距 | `8px 15px` |
| 圆角 | `4px` |
| 字号 | 14px |
| Primary 底 | `#00BEBE`（`#00B9B9` 为现存变体，应收敛） |
| Primary 文字 | `#FFFFFF` |
| Default 底 | `#FFFFFF` + 描边 `#DCDFE6` |
| 禁用 | 底 `#F5F7FA`、文字 `#A8ABB2`、无描边 |

```
btn-primary:  bg-brand text-white rounded-[4px] h-8 px-[15px] text-sm font-normal
btn-default:  bg-white border border-[#DCDFE6] text-[#606266] rounded-[4px] h-8 px-[15px]
btn-text:     bg-transparent text-brand hover:bg-[#E8FFFB] rounded-[4px] h-8 px-2
```
营销站按钮圆角为 `3px`、字重 500，属**例外**，不回流到后台。

### 4.2 输入框 / 表单

| 项 | 值 |
|---|---|
| 高度 | 40 / **32**（实测 `--el-component-size: 32px`）/ 24 |
| 圆角 | 4px（实测 `--el-border-radius-base: 4px`） |
| 描边 | **不用 `border`，用 `box-shadow: inset`**：实测 `box-shadow: 0 0 0 1px #DCDFE6 inset`，`border-width: 0` |
| focus | 描边变 `#00BEBE`（改时同步改 inset 色，不是改 border-color） |
| 占位符 | `#A8ABB2` |
| 标签字 | 14px / `rgba(0,0,0,0.8)` / 右对齐 / 标签列宽 64px（实测） |
| 标签高度 | 与控件同高（40/32/24），右对齐或顶对齐二选一，同表单内不混用 |

> **注**：JT 的输入框边框是用 `box-shadow: 0 0 0 1px <color> inset` 画的，不是 `border`。直接写 `border: 1px solid` 会和现有控件错位 1px；改颜色时改 inset 的色值。

### 4.3 卡片

| 类型 | 规格 |
|---|---|
| 后台面板 | 白底 + `1px solid #EBEEF5` + 圆角 4–8px + **无阴影** |
| 看板数据格 | 白底 + 细描边 + 圆角 6px + 顶部标题行带 16px 图标 + 右侧大数字 |
| 告警卡（红绿灯） | 白底 + 左侧 3px 语义色竖条，标题行染对应浅底 |
| 门户登录卡 | 白底 + 圆角 12px + 轻阴影（唯一允许带明显阴影的容器） |

**卡片公式**：`白底 + 1px 描边 + 圆角 + 无阴影`。阴影只留给浮层（弹窗/下拉/门户卡）。

### 4.4 表格

**以下是实测值**，取自 jt 中台扫描查询页（真实列表数据）。

| 项 | 值 |
|---|---|
| 表头底 | **`#FAFAFA`**（`rgb(250,250,250)`） |
| 表头字 | 14px / 字重 **600** / `rgba(0,0,0,0.8)` / **水平居中** |
| 表头高 | **40px**（`padding: 8px 0`，实测 39.83px） |
| 行底 | `#FFFFFF` |
| 行线 | `1px #EBEEF5`（`rgb(235,238,245)`） |
| 行高 | **40px 固定**（`padding: 8px 0`，`line-height: 20px`） |
| 单元格文字 | 14px / `rgba(0,0,0,0.8)` |
| 列对齐 | 默认居中（见下方注 2） |
| 悬停 | 行底 `#F3F9FE` 或 `#E8FFFB`（二选一，勿混） |
| 选中 | 底 `#E8FFFB` |
| 分页 | 高 38px；当前页底 **`#00BEBE`**（D4 收敛，现网 `#06B0B0` 是偏差）+ 白字 + 圆角 2px + `min-width: 32px` |
| 空态 | 插画 + 一行 `#909399` 说明文字（如"暂无历史查询记录"） |

> **注 1**：表头是 `#FAFAFA` 不是 Element 默认的 `#F5F7FA`——JT 覆写过。用 `#F5F7FA` 会比现有页面深一档，一眼能看出是拼进来的。
>
> **注 3（门户 vs 中台，表格两套实现）**：
> | 项 | my 门户（`el-table-v2` 虚拟表格） | jt 中台（`el-table`） |
> |---|---|---|
> | 表头底 | **`#FFFFFF`**（白，不是灰） | `#FAFAFA` |
> | 表头字重 | **700** | 600 |
> | 表头文字 | 14px / `rgba(0,0,0,0.8)` / 居中 | 14px / `rgba(0,0,0,0.8)` / 居中 |
> | 表头高 | 39px（`padding: 0 8px`），无下边框 | 40px（`padding: 8px 0`） |
> | 空态文字 | 14px `#606266` | 14px `rgba(0,0,0,0.8)` |
>
> 拿 jt 的 `#FAFAFA` 去做门户表头会发灰；拿门户的 700 去做中台会偏粗。

> **注 2**：数字/编号列实测是**居中**，不是右对齐。新页面若改右对齐 + `tabular-nums` 更好读，但存量页保持居中——**同一系统里两种对齐并存比统一居中更糟**，改就整套改。

### 4.5 标签 / 状态

| 类型 | 规格 |
|---|---|
| 圆点状态 | 8px 圆点 + 12px 文字，间距 4px |
| 文字标签 | 高 22px、圆角 4px、浅底 + 同色深字（如 `#E8FFFB` / `#009898`） |
| 计数角标 | 红色 `#FF0000` 背景、白色 12px 数字、右上角贴合 |

### 4.6 导航

**中台顶栏**：高 `56px`，品牌青底，白字，右侧依次为 `引导 / 快捷入口 / 待办 / 消息 / 导出 / 技术支持 / 更多 / 用户`，图标 14px + 文字 14px，间距 24px。

**中台侧栏**：宽 `220px`，底 `#00263C`，文字 `rgba(255,255,255,.85)`，选中项左侧 3px 品牌青竖条 + 底 `rgba(0,190,190,.12)`。菜单树可折叠，底部固定环境切换开关。

**官网导航**：品牌青整条底、白字、字号 14px、间距 32px，右侧登录/注册 + 服务热线。

### 4.7 弹窗 / 抽屉

**实测值**（my 门户下单页「打印必备」引导弹窗）：

| 项 | 值 |
|---|---|
| 宽度 | **960px**（宽弹窗；窄弹窗未采） |
| 圆角 | **8px** |
| 阴影 | **双层**：`0 12px 32px 4px rgba(0,0,0,0.04), 0 8px 20px 0 rgba(0,0,0,0.08)` |
| 底色 | `#FFFFFF` |
| 标题 | **18px / 字重 600 / `#303133`** |
| body 内距 | 10px（实测偏小，内容自带内距） |
| 底部按钮 | 右对齐，主按钮在最右，高 32px |
| 主按钮 | 底 **`#01BEBE`** + 白字 |
| 次按钮 | 白底 + **`#00BEBE`** 描边 + 青字 |
| 遮罩 | **`rgba(0,0,0,0.5)`**（实测 `.v-modal { background: var(--el-popup-modal-bg-color)=#000; opacity: var(--el-popup-modal-opacity)=.5 }`） |

> **坑（D4 延续）**：同一个弹窗里，主按钮是 `#01BEBE`，次按钮描边是 `#00BEBE`。两个青差 1 位十六进制，人眼几乎看不出，但**规范必须只留一个**——建议统一 `#00BEBE`，主按钮 `#01BEBE` 一并改。

**jt 中台实测**（网点录单页「政策汇总」弹窗）：

| 项 | jt 值 | my 值 | 是否一致 |
|---|---|---|---|
| 宽度 | **960px** | 960px | ✅ 完全一致 |
| 圆角 | **8px** | 8px | ✅ |
| 阴影 | `0 12px 32px 4px rgba(0,0,0,.04), 0 8px 20px 0 rgba(0,0,0,.08)` | 同 | ✅ **一字不差** |
| 遮罩 | `rgba(0,0,0,.5)` | 同 | ✅ |
| 标题 | 18px / **700** / `#303133` | 18px / **600** | ⚠️ 字重不同 |
| header 内距 | `20px 32px 10px 0`（左为 **0**） | — | jt 独有 |
| body 内距 | `0 10px 10px` | 10px | 近似 |
| footer 内距 | `16px 0 0`、右对齐 | — | jt 独有 |

> **两站弹窗是同一套公式**：960 + 8px + 双层阴影 + 50% 黑遮罩。这是全站最硬的一条一致性证据——照它做不会错。唯一分歧是标题字重（700 vs 600），新页建议 700（jt 是主系统）。

### 4.7c Popover 气泡面板（jt 专有，做「快捷设置」用）

「录单设置」点开就是这个——**不是弹窗、不是抽屉**，是 `el-popover`。

| 项 | 值 |
|---|---|
| 底 / 圆角 | `#FFFFFF` / **4px** |
| 描边 | `1px solid #E4E7ED` |
| 阴影 | `0 0 12px rgba(0,0,0,0.12)`（**单层柔光，比弹窗轻**） |
| 箭头 | 10×10 |
| 字号 | 12px |
| 说明文字 | 12px / `rgba(0,0,0,0.4)` / 行高 20px |
| 选项行 | checkbox 行高 **32px**，标签 14px / `rgba(0,0,0,0.8)` |
| checkbox 方框 | **14×14**、圆角 2px、描边 `#DCDFE6` |
| 面板宽度 | 约 400px（内容自适应，不设固定宽） |

> 用途判断：**3 个以上开关、且不需要确认动作** → popover；**有表单要填、有确认按钮** → 960 弹窗；**侧滑长表单** → 450 抽屉（jt 不用，见 §4.7d）。

### 4.7d 抽屉：jt 不用

**jt 中台没有侧滑抽屉**（业务同事确认）。

DOM 里那个 `.el-drawer` 宽高为 0、innerHTML 只有 186 字符 —— 是 Element 的预挂载空壳，不是业务组件。所以：

- 不要为 jt 设计抽屉；
- 需要「侧滑长表单」时，**改用 960 弹窗**（§4.7），或拆成分步页面；
- 浮层形态只有两种：**dialog（960）+ popover（自适应约 400）**。

> 此前从空壳读到过 `width: 450px` 与一组阴影值，那是 Element 默认样式，**不是 ztocc 的规范**，已作废。

### 4.7b 页签（胶囊式，my 站专有）

| 项 | 选中 | 未选中 |
|---|---|---|
| 底 | `#FFFFFF` | **`#E4EEF6`** |
| 字 | **`#00BEBE`** | `rgba(0,0,0,0.8)` |
| 圆角 | `8px 8px 0 0` | 同左 |
| 高 | **38px** | 38px |
| 内距 | `0 12px` | `0 12px` |
| 右间距 | 8px | 8px |

配套：下方内容容器 `border-radius: 0 0 8px 8px`，与页签拼合成一张卡。

> `#E4EEF6` 是 my 站的**第三层底色**（浅青灰），同时用于：页签未选中、小标签底、侧栏选中底。不要用 `#F2F3F5` 或 `#F5F7FA` 替代——那是灰，这个是青灰。

---

### 4.8 密集表单页（录单模式）—— 中台第二套密度

来源：jt 中台网点录单页。

**jt 内部存在两套控件密度，不是一套**。拿列表页的 32px 去做录单页，一行放不下六个字段；拿 24px 去做列表页，按钮点不准。

| 项 | 列表 / 工具条（32 档） | **录单密集表单（24 档）** |
|---|---|---|
| 控件高 | 32px | **24px** |
| 输入框内距 | `8px 15px` | **`1px 7px`** |
| 输入框底 | `#FFFFFF` | **`#F5F7FA`**（= 官方 `--el-fill-color-light`） |
| 输入框描边 | `0 0 0 1px #DCDFE6 inset` | **`0 0 0 1px #E4E7ED inset`**（浅一档） |
| label 字号 | 14px | **12px** |
| label 宽 | 自适应 | **100px 定宽、右对齐、右内距 8px** |
| 圆角 | 4px | 4px（不变） |

> 24 档只在「一屏多字段」的录入场景用；列表页、弹窗、按钮一律 32 档。**混用是最常见的还原错误。**

**分组卡片（`card-header` 结构）**

| 项 | 值 |
|---|---|
| 容器 | 圆角 **8px**、描边 `1px solid #E4E7ED`、**无阴影**、`margin-bottom: 15px` |
| 卡头标题 | **16px / 700 / `#2F3031`**（比正文黑，不是 `#303133`） |
| 卡头图标 | **24×24**、字号 16px、透明底（彩色图标是图片/SVG） |
| 卡头右侧操作 | 链接 **14px / `#06B0B0`** / 400 字重，前带图标 |
| 卡内表单 | 三列栅格，label 100px + 控件撑满 |

> 分组卡片按业务语义配色图标：寄件人·收件人·物品·收费·服务·成本各有固定色（青、橙等），标题字色统一 `#2F3031`。

**页签 —— 是 radio-button 组，不是 tabs**

| 项 | 值 |
|---|---|
| 组件 | `el-radio-group` + `el-radio-button`（**不是** `el-tabs`） |
| 选中 | 底 **`#00BEBE`**、字 **`#FFFFFF`**、500 字重、`padding 8px 15px` |
| 圆角 | 首项 `4px 0 0 4px`，其余 0（整组共用一个 4px 圆角） |
| 未选中 | 白底 + `#DCDFE6` 描边 |
| 字号 | 14px |

> 这解释了为什么有的页面「页签」看起来像按钮组：它确实是按钮组。做新页时按 `el-tabs` 做，视觉会完全不同。

**底部固定操作条**

| 项 | 值 |
|---|---|
| 容器 | `el-card.is-always-shadow` 但 **`box-shadow: none`** |
| 高 | **64.67px**（约 64） |
| 内距 | `15px` |
| 上边框 | `1px solid #E4E7ED` |
| 底 | `#FFFFFF` |
| 内容 | 左：成本 `¥0`（16px / 700）+「查看所有费用项」链接；右：`新增` / `保存`（主按钮青） |

---

## 5. 布局与间距

### 5.1 结构

**后台三区**：
```
┌───────────── 顶栏 56px ─────────────┐
├──── 侧栏 220px ────┬─── 内容区 ─────┤
│                    │  面包屑 + 页签  │
│  菜单树             │  筛选条 32px 高 │
│                    │  卡片/表格      │
└────────────────────┴────────────────┘
```
- 内容区内边距：`16px`（紧凑）/ `24px`（常规）
- 顶部页签栏固定，可滚动，关闭按钮 hover 才显示

**官网**：容器 `max-width 1280px` 居中，Section 垂直间距 `60–80px`。

### 5.2 间距标尺

只用 4 的倍数：

| token | 值 | 用途 |
|---|---|---|
| `space-1` | 4px | 图标与文字、标签内距 |
| `space-2` | 8px | 元素间、表单行内 |
| `space-3` | 12px | 按钮组、卡片内元素 |
| `space-4` | 16px | 卡片内边距、内容区边距 |
| `space-5` | 20px | 区块间 |
| `space-6` | 24px | 卡片间、Section 内 |
| `space-8` | 32px | 大区块分隔 |
| `space-10` | 40px | 页面级留白 |

表格数值列右对齐；筛选项每行 3–4 个，标签与控件间距 8px。

### 5.3 三级规范

| 级别 | 规则 |
|---|---|
| ✅ 推荐 | 卡片内边距 16px，卡片间距 16px（一致，不要 16/20 混用） |
| ✅ 推荐 | 筛选区与表格间距 16px |
| ⚠️ 允许 | 官网 Section 间距放宽到 60–80px |
| 🚫 禁止 | 出现 5px / 7px / 13px / 14px 这类非 4 倍数间距（实测 system 里确有 14px、33px，属历史脏值，新代码不得复制） |

---

## 6. 深度、阴影与边框

| 层级 | 用法 | 值 |
|---|---|---|
| 0 | 页面底 | 无阴影，靠底色区分 |
| 1 | 卡片/面板 | **无阴影**，`1px solid #EBEEF5` |
| 2 | 下拉/浮层 | `0 2px 12px rgba(0,0,0,.12)` |
| 3 | 弹窗 | `0 0 12px rgba(0,0,0,.12)` + 遮罩 `rgba(0,0,0,.5)` |
| 4 | 门户登录卡 | `0 8px 32px rgba(0,38,60,.08)` |

- 分割线一律 `1px`，颜色 `#EBEEF5`（浅）/ `#DCDFE6`（强）。
- 禁止彩色阴影，禁止 `box-shadow` 扩散超过 32px。
- 看板卡片的层次靠**左侧 3px 色条 + 浅色标题底**，不靠阴影。

---

## 7. 动效（元素级实测）

读的是元素 `getComputedStyle` 的 `transition` / `animation`，不是推断值。

| 元素 | 触发属性 | 时长 | 缓动 |
|---|---|---|---|
| `.el-button`（含 `--primary`） | `all` | **0.1s** | `ease` |
| `.el-input__wrapper` | `box-shadow` | 0.2s | `cubic-bezier(0.645, 0.045, 0.355, 1)` |
| `.el-radio-button__inner`（录单页签） | `all` | 0.3s | `cubic-bezier(0.645, 0.045, 0.355, 1)` |
| `.el-card` | `all` | 0.3s | `ease` |
| `.el-loading-mask` | `opacity` | 0.3s | 默认 |
| loading `svg.circular` | `rotate` | **2s** | `linear` infinite |
| loading `circle.path` | `dash` | **1.5s** | `ease-in-out` infinite |

**结论：没有动效体系，只有四处散值。** 同一个「悬停变浅」在按钮是 0.1s、在卡片是 0.3s；页签用 Element 的贝塞尔，按钮用 `ease`。

Element 提供两个全局变量，jt 只在部分组件上消费：

- `--el-transition-duration: 0.3s` —— 卡片、遮罩吃到了
- `--el-transition-duration-fast: 0.2s` —— 输入框吃到了

**按钮的 0.1s 是硬编码**，绕过这两个变量 → 缺陷 **D20**。想全站调快调慢，按钮不会跟着动。

### 7.1 自己实现时的取值建议

| 场景 | 建议 | 理由 |
|---|---|---|
| hover / 颜色变化 | 150ms | 低于 100ms 感觉不到，超过 200ms 像卡 |
| 输入框 focus（box-shadow） | 200ms | 与现网 `.el-input__wrapper` 一致 |
| 弹窗进出 | 300ms | 与现网弹窗一致 |
| 页签切换 | 300ms | 同上 |
| 展开/折叠 | 300ms | 与卡片一致 |
| 加载旋转（spinner 例外） | 2s 一圈 / dash 1.5s | 现网值，再快显焦虑 |

缓动只用两条：`cubic-bezier(0.645, 0.045, 0.355, 1)`（进场）、`ease`（颜色）。`linear` 只给 spinner 用，不要拿来做界面过渡。

### 7.2 缺口

- **无 `prefers-reduced-motion` 规则**（micro-app 跨域，CSSOM 扫不到；元素级也读不出这条媒体查询）→ 标**未采**
- 无统一 `--ztocc-duration-*` token，散值即为事实

## 8. 响应式行为（jt 实测）

用 CDP `Emulation.setDeviceMetricsOverride` 逐档逼近视口实测：

| 视口宽 | 侧栏 | 内容区 | 横向滚动 | 判定 |
|---|---|---|---|---|
| 1920 | 220px | 1700 | 无 | 正常 |
| 1600 | 220px | 1380 | 无 | 正常 |
| 1365 | 220px | 1145 | 无 | 正常 |
| 1200 | 220px | 980 | 无 | 正常 |
| 1024 | 220px | 804 | 无 | 正常 |
| 800 | 220px | 580 | **有（scrollWidth 1018）** | 内容被挤压，出现横向滚动 |

**结论：jt 中台没有响应式断点。**

- 侧栏宽度恒定 220px，`display: block`、`position: static`，**没有折叠、没有抽屉化、没有汉堡菜单**；
- 顶栏恒 56px；
- 低于约 **1018px** 开始横向滚动，内容是硬撑的，不重排；
- 没有 `@media` 生效迹象——同一套布局从 1920 到 800 不变。

**落地口径**：jt 只支持 **≥1024 桌面**。做移动端适配属于新建能力，不是"沿用响应式规则"。门户（my）的侧栏 210px、顶栏 68px 是另一套数字，**两站不可互抄**。

> 工具限制：CDP 视口有下限，请求 600px 实际生效 800px，再小的无法测。

---

## 8.5 品牌资产（logo / favicon）

**位置**：`assets/brand/`（独立官方 logo/favicon，已去元数据；同目录对照图不随项目分发）。

### 8.5.1 logo

三站是**同一张图的三份拷贝**——图形、字标、配色完全一致（「ZTO」+ 鲸鱼圆形徽标 + 「中通冷链」+「ZTO COLD CHAIN」），白色主体占 84%，**必须配深色底**。

| 站 | 文件 | 原始尺寸 | 显示尺寸 |
|---|---|---|---|
| 官网 | `ztocc-logo.png` | 265×56 | 180×40 |
| 门户 | `my-logo@2x.png` | 360×80 | 180×40 |
| 中台 | `jt-logo.png` | 265×56 | **180×38** |

**落地口径**：UI 里用 360×80 那版（@2x 最清晰），按 `180×40` 显示；中台的 38px 是 CSS 压缩导致，别照抄。

### 8.5.2 favicon

**两个版本，图形相同、配色不同**：

| | 官网 / 门户 | 中台 |
|---|---|---|
| 尺寸 | 64×64 | **120×120** |
| 圆环颜色 | **品牌青 `#00BEBE`** | **白色** |
| 文件 | `ztocc-favicon.ico`（与 `my-favicon.ico` 同一文件） | `jt-favicon.ico`（另做） |

新页面统一用**青色圆环版**——白环在浅色标签栏上几乎看不出形状。

### 8.5.3 缺陷

- **D13** favicon 三站两版：中台 120×120 白环 vs 其余 64×64 青环，尺寸与配色都不统一。
- **D14** logo 三处各自托管（站点资产目录 / 集团 CDN），无统一入口；同尺寸文件体积差数倍，没有哪一份是「源文件」。

### 8.5.4 矢量缺口

现有资产**全部是位图**（PNG + ICO），没有 SVG logo，缩到 24px 以下会糊。官网顶栏有个 `viewBox="0 0 160 160"` 的内联 SVG（仅徽标图形），字标部分仍无矢量。

---

## 8.6 组件状态矩阵（实测覆盖度）

| 状态 | 是否采到 | 实测值 |
|---|---|---|
| 默认 | ✅ | 输入框底 `#F5F7FA`、`0 0 0 1px #E4E7ED inset`、圆角 4px |
| hover | ✅ | 主按钮变**浅**：`--el-button-hover-bg-color: var(--ztocc-color-5)` = `#4ED5CC`（对比度掉到 1.79:1） |
| focus | ⚠️ 部分 | 机制是 `box-shadow` 内阴影、`outline: none`；过渡 `box-shadow 0.2s cubic-bezier(0.645,0.045,0.355,1)`。**聚焦色未取到实值**（`--el-input-focus-border-color` 为空，回落到 primary 三套值之一） |
| disabled | ✅ | 字色 `#A8ABB2`、`cursor: not-allowed`、背景透明 |
| error | ✅ | 输入框 `0 0 0 1px #FF0000 inset`；文案 12px / `#FF0000` / `padding-top: 2px` / 行高 12px / **absolute 定位**（不推开布局，form-item 的 18px 间距不变） |
| empty | ✅ | 文案「暂无数据」14px / `rgba(0,0,0,0.8)`；空块高 **210px**（`min-height: 110px`） |
| loading | ✅ 见 §8.8 | 遮罩 0.9（路由）/ 0.5（容器）两套（D19）；spinner 42×42 `#00B9B9`、无文案 |
| skeleton | ❌ jt 未见 | jt 中台已扫页面 0 个；未采 my 门户，不推断全站 |

> **对研发最有用的一条**：错误文案用 `position: absolute`，所以校验报错时表单**不会跳动**。自己实现时若用 `static`，整行会往下挤 14px，视觉上会跳。这一条值得抄。

## 8.7 图标（实测 71 个 svg）

| 项 | 实测值 |
|---|---|
| 来源 | **iconfont**（`viewBox="0 0 1024 1024"` 是 iconfont 的固定网格） |
| 渲染方式 | **单色填充**，`fill` 为 `currentColor` 或具体 rgb |
| 描边 | **无**。`stroke: none`，父级 `stroke-width: 1px` 是无效值（未生效） |
| 结构 | 每个图标 **1 个 `<path>`**，无多路径拼装 |
| 尺寸档 | **12 / 13 / 14 / 18** 四档 |
| 颜色 | 跟随 `fill`；用 `currentColor` 时随文字色 |

**推论：这不是 SVG 图标体系，是字体图标的 SVG 化。** 全部 1024 网格、单 path、纯填充 —— 从 iconfont 项目导出的，不是设计的矢量图标集，也没有图标名到用法的映射。

### 8.7.1 尺寸选择

| 场景 | 尺寸 |
|---|---|
| 12px 文字旁（表单 label、密集表单） | 12 |
| 表格操作列、小标签内 | 13 / 14 |
| 按钮内、卡片头 | 14 |
| 页签、工具栏主操作 | 18 |

**没有 16 和 20。** 新界面不要引入这两档，否则与存量图标并排会显出大小不一致。

### 8.7.2 禁止

- 不要给这些图标加 `stroke` —— 1024 网格的填充路径描边会糊成一坨
- 不要缩到 10px 以下 —— 单 path 细节会丢（实测最小 12）
- 不要混用线性图标（Lucide / Feather 那种 24 网格描边风）与这套填充图标，视觉重量差一个档

## 8.8 加载态与骨架屏（实测）

### 8.8.1 loading 遮罩：两种底色并存 ⚠️

| 触发位置 | 遮罩底色 | 尺寸 | z-index |
|---|---|---|---|
| 路由级（切页 / 首屏） | **`rgba(255,255,255,0.9)`** | 全内容区 | 2000 |
| 容器级（网点地图卡片） | **`rgba(255,255,255,0.5)`** | 跟随容器 | 2000 |

`0.9` 正好是 Element 默认 `--el-mask-color`；`0.5` 是某处单独覆盖的。同一页面里两套透明度 → **D19**。

### 8.8.2 spinner

| 项 | 实测 |
|---|---|
| 结构 | `svg.circular[viewBox="0 0 50 50"] > circle.path[cx=25 cy=25 r=20 fill=none]` |
| 渲染尺寸 | **42×42**（Element 默认 `--el-loading-fullscreen-spinner-size` 是 50） |
| 描边 | `stroke-width: 2`、`stroke-linecap: round` |
| 颜色 | **`rgb(0,185,185)` = `#00B9B9`** —— 吃 micro-app 层 primary，不是按钮层的 `#00BEBE` |
| 动画 | `rotate 2s linear infinite` + `dash 1.5s ease-in-out infinite` |
| 文案 | 无。`el-loading-text` 未出现，不带「加载中…」 |

**42 而不是 50 是好事**（50 在 32px 行高的表格里太大），但它是局部改的，不是 token。自己实现时固定 42。

### 8.8.3 骨架屏：不存在

全页 `.el-skeleton` = **0**，`[class*=skeleton]` = **0**。切页时用 loading 遮罩兜，没有骨架屏。

做新页面**不要自己加骨架屏** —— jt 中台存量一套都没有，加了会与其它页不一致。要加就整站一起加。

### 8.8.4 消息提示 el-message

实测抓到一条 warning：

| 项 | 实测 |
|---|---|
| 底色 | `rgb(253,246,236)` = **`#FDF6EC`** = Element 默认 `warning-light-9` |
| 字色 | `rgb(0,0,0)` |
| z-index | **2181**（Element zIndex 管理器，起始 2000 递增） |
| 默认内距 | `11px 15px`、圆角 4px、顶部 20px、`gap: 8px` |

**结论：message 完全沿用 Element 默认，没定制。** 所以它的浅底与 jt 自己改过的 `--el-color-warning`（`#F5A524`）不同源 —— 见 D15。

## 8.9 文案规则（implicit，从现有文案归纳）

| 位置 | 实测样本 | 规则 |
|---|---|---|
| 按钮 | 政策汇总 / 录单设置 / 面单打印 / 新增 / 保存 / 网点地图 / 网点信息 / 返回首页 | **2–4 字**，动词开头（新增/保存/返回首页）或纯名词（政策汇总）；**不加省略号、不加括号补充** |
| 表单 label | 运单号 / 客户单号 / 收件业务员 / 提货方式 / 产品分类 / 温区 / 服务方式 | **2–5 字**，**不带冒号**（冒号由样式补，实渲染无冒号） |
| 页签 | 录运单 / 录回单 / 录订单 / 录整车单 | **动宾「录X单」**，4 字为多 |
| 空态 | 暂无数据（3 处一致） | 统一四字，**不用「暂无内容」「没有数据」** |
| 校验错误 | 参数不能为空 | **不带句号**，陈述句；位置在输入框下方 2px |
| 单位 | cm / m（小写） | 单位小写、不加空格 |

**共同点：全中文，不中英混排，不加标点（句号 / 冒号 / 感叹号都不加）。**

### 8.9.1 禁止

- 按钮放图标 + 文字时不要用手打空格调间距，用 Element 的 `icon` 插槽
- 按钮文案里不写「点击」「请」—— 存量一处都没有
- 错误文案不写技术原因（`SQL 执行失败`），只写用户能改的动作

## 8.10 字距：未使用

jt 中台全页扫所有元素的 `letter-spacing`，**0 处非 `normal`**。

即：已扫页面无字距规范，中文排版靠字号与字重区分层级，不靠字距（未覆盖 my 门户，不推断全站）。

**推论**：自己实现时**不要加 `letter-spacing`**（尤其给标题加 `0.5px` 这类），会与存量中文的默认密排不一致。西文标题如确需微调，必须限定 `:lang(en)` 作用域，不能影响中文。

---

## 9. Prompt guide

### 9.1 推荐写法

> 用 ZTOCC 设计系统生成【页面名】：底色 `#F3F9FE`，白色卡片带 `1px #EBEEF5` 描边与 8px 圆角、无阴影；主色只用 `#00BEBE`（按钮、选中、关键数字），文字用 `#303133/#606266/#909399` 三级；正文 14px 行高 22px；间距只用 4 的倍数（16px 卡片内距、16px 卡片间距）；表格表头底 `#FAFAFA`；不加任何循环动画。

### 9.2 禁止写法

- 「用蓝绿渐变做背景」「加点发光/玻璃拟态」——与克制的冷链专业感冲突。
- 「按钮用圆角胶囊」——后台圆角固定 4px，胶囊只用于标签与用户头像。
- 「卡片加阴影浮起来」——后台卡片靠描边分层，阴影会让密集列表变脏。
- 「主色用 #409EFF」——那是 Element 默认蓝，不是 ztocc 的品牌色。

### 9.3 可直接复用的生成指令

```
Design a [页面] following ZTOCC design system:
- brand #00BEBE only for primary actions/selection/key metrics
- surfaces: page #F3F9FE, card #FFFFFF with 1px #EBEEF5 border, radius 8px, no shadow
- text: #303133 / #606266 / #909399, body 14px/22px
- spacing: multiples of 4 only
- table: header #FAFAFA, row line #EBEEF5, hover #F3F9FE
- status colors only inside dashboard/alerts: #07C007 / #FF932E / #FF0000
- no gradients, no glassmorphism, no looping animation
Before finalizing, verify every visible color, radius and spacing against DESIGN.md.
```

---

## 10. 已知缺陷（改动前先看，别复制）

| ID | 位置 | 问题 | 修法 |
|---|---|---|---|
| D1 | my.ztocc.com | `--el-color-primary` 已改青，但 `-light-3/5/7/8/9` 仍是默认蓝 | 按官方色阶重算：`#4ED5CC / #7CE3D9 / #AFF1E8 / #D7F8F4 / #E8FFFB` |
| D2 | my.ztocc.com | `--el-color-primary-rgb` 仍是 `64,158,255` | 改 `1, 190, 190` |
| D3 | jt.ztocc.com | `--el-color-primary` 仍是 `#409EFF`，青色只写在自写的 `.el-button` 覆盖里 | 统一覆写 `:root` 全组 primary 变量 |
| D4 | 三站 | 同一青色三个字面量 `#00BEBE / #00B9B9 / #01BEBE` | 收敛为 `#00BEBE` |
| D5 | 门户 / 中台 | 页面底色同时存在 `#F9F9F9 / #F3F9FE / #F0F2F5 / #F2F3F5` | 业务页 `#F3F9FE`，表单页 `#F2F3F5`，其余废弃 |
| D6 | jt.ztocc.com | 表格「查看」用浏览器默认蓝 `rgb(0,0,255)` + 下划线，完全没套样式 | 换成 `.ztocc-link`（品牌青、无下划线） |
| D7 | my.ztocc.com | 同一弹窗主按钮 `#01BEBE`、次按钮 `#00BEBE` | 统一 `#00BEBE` |
| **D8** | 官方框架 `tokens.css` | `--ztocc-table-header-bg: rgba(216,236,236)` 被 `.el-table th.el-table__cell.is-leaf { background:#fafafa }` 以更高特异性盖掉 → **这个 token 是死的，改了没反应** | 要么删掉该 token，要么把 `#fafafa` 也改成 `var(--ztocc-table-header-bg)`。现状实际生效值是 `#FAFAFA` |
| **D9** | 官方框架 vs 线上 | 侧栏底 token 是 `#1F2D3D`（深蓝灰），线上 jt 实测是 `#00263C`（深青） | 二者不是同一代。新页面用 token `#1F2D3D`；改老页面别按 token 改，会整体变色 |
| **D10** | 官方框架 `tokens.css` | `--el-color-primary-light-8: #d7f8f4` 是全组里唯一硬编码，其余 light-3/5/7/9 都走 `--ztocc-color-*` | 补一个 `--ztocc-color-*` 或显式注释说明为何单列，否则改主色时它会漂 |
| **D11** | 官方框架 `tokens.css` | `--ztocc-red: #F00000`，但 `.el-tag--danger` 用 `#F55C6C`（更淡） | 要么把 tag 改用 `--ztocc-red`，要么为 tag 单独定义 `--ztocc-red-light`，别让两个红共存无名 |

**优先查 D1/D2/D3**：hover 跳蓝、rgba 串错、checkbox/switch/focus 环不同色，这三个用户一眼能看出。

**D8 是最阴的一个**：token 写着浅青 `rgba(216,236,236)`，实际渲染是 `#FAFAFA`，看代码以为改对了，改完没反应。

---

### D19 · loading 遮罩两套透明度

路由级 `rgba(255,255,255,0.9)`（Element 默认），容器级 `rgba(255,255,255,0.5)`。同一页切页与局部刷新看到两种遮罩浓度。

**建议**：统一到 `0.5`（局部值，能看见底下内容在动，感知更轻）。改 `--el-mask-color` 全局即可，但注意它同时影响 `el-overlay`（弹窗遮罩已用 `rgba(0,0,0,.5)`，不受影响）。

### D20 · 按钮 transition 硬编码 0.1s

`.el-button` 的 `transition: 0.1s ease` 是写死的，没走 `--el-transition-duration-fast: 0.2s`，也没走 `--el-transition-duration: 0.3s`。

后果：调全局动效变量，按钮不跟着变；且 0.1s 比输入框（0.2s）快一倍，同一次交互里按钮与输入框的反馈不同步。

**建议**：改为 `var(--ztocc-duration-fast, 150ms)`（hover 档，见 §7.1），不再硬编码 0.1s。输入框 focus 是 200ms 档、弹窗 300ms 档，按角色本就不同，不强求同值。

---

## 11. 检查清单（UI 评审逐条过）

- [ ] 主色只出现在按钮/选中/关键数字，没有出现在正文
- [ ] 全页搜不到 `#409EFF`、`#79BBFF`、`#A0CFFF`、`#C6E2FF`、`#D9ECFF`、`#ECF5FF`
- [ ] 卡片有 1px 描边、圆角 4–8px、无阴影
- [ ] 页面底色只有一种
- [ ] 正文 14px，无 <12px 文字
- [ ] 布局间距是 4 的倍数（控件内距例外：输入框 `8px 15px`、表格 td `2px 0`、弹窗 body 10px）
- [ ] 表格：JT `el-table` 表头 `#FAFAFA`（600 / 40px）；MY 门户 `el-table-v2` 表头白底 `#FFFFFF`（700 / 39px）；行线 `#EBEEF5`
- [ ] 高饱和三色（`#07C007/#FF932E/#FF0000`）只在看板/告警出现
- [ ] 按钮圆角 4px、高 32px、内距 8/15px
- [ ] 无循环动画（spinner 除外）、无过渡 > 400ms
- [ ] 表单标签与控件同高对齐
- [ ] 图标与文字间距 4–8px，图标 12/13/14/18px

> 可选自检：以本文件所在目录为基准运行 `node check.mjs <目录或文件>`（只读静态启发式；marketplace 只分发速查，不含脚本）。清单不依赖未移植路径，证据可凭页面/组件重新采。
