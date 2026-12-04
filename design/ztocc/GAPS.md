# 完整性自检：对照业界标准的 11 项覆盖门

> 依据：Design System Checklist 的 Coverage Gate 方法（`declared` 已声明 / `implicit` 实践一致但无文档 / `absent` 缺失），
> 以及 W3C Design Tokens Community Group 格式规范（`$value` / `$type`）。
> 自检时间：2026-12-04 · 对象：本目录全部产物
>
> **历史窗口说明**：本文的覆盖门与 G5–G11 是 **2026-12-04 首轮** 快照。同日后半段第二次补采（`DESIGN.md` §7 动效、§8.6 状态矩阵、§8.7 图标、§8.8 加载、§8.9 文案、§8.10 字距）已补齐 Motion / 组件状态 / 图标 / 加载 / 文案 / 字距几项；下表凡标「首轮」处，以 `DESIGN.md` 对应节为准，仍缺者见文末「仍缺」。
>
> **小程序不在本表范围**：规范见 `mobile/`，来自 uni-app 源码静态扫描，不是真机取样；本表的桌面覆盖门不适用于它。

## 覆盖门自检结果

| 领域 | 判定 | 现状 |
|---|---|---|
| **Color** | **declared** | 品牌 10 级色阶、语义色、文本/边框/状态色齐全，含官方源与线上实测双证据 |
| **Spacing** | **declared** | 8pt 栅格，`4/8/12/16/20/24/32`，含布局类内距 |
| **Typography** | **declared** | 字号阶梯、字重、行高、字体栈齐全；**字距已采 = 全站 0 处非 `normal`**，即未使用字距（这是结论，不是缺口） |
| **Radius** | **implicit** | 有数值阶梯（2/4/8），**缺嵌套同心圆规则**（父 8px 子应 6px 这类） |
| **Elevation** | **implicit** | 阴影 4 档齐全，**z-index 无层级体系**：实测 overlay 同时存在 `3000` 与 `88888` |
| **Motion** | **declared（散值）** | 7 处元素级实测：按钮 0.1s/ease、输入框 0.2s/贝塞尔、页签 0.3s/贝塞尔、卡片 0.3s/ease、遮罩 0.3s、spinner 2s+1.5s。**无统一 `--ztocc-duration-*` token，按钮 0.1s 硬编码（D20）**；`prefers-reduced-motion` 仍缺（跨域不可达） |
| **Iconography** | **declared（源属性）** | 71 个 svg 全为 iconfont 导出：`viewBox 0 0 1024 1024`、**纯 fill 无 stroke**、单 path；4 档尺寸 `12/13/14/18`（无 16/20）。**缺图标命名与语义映射表** |
| **Breakpoints** | **declared** | `declared` 的形态是「无断点」——CDP 逐档实测 1920→800，侧栏恒 220px、顶栏恒 56px，低于 1018px 出现横向滚动，无折叠无汉堡 |
| **Component states** | **declared（8/8）** | 默认 / hover / focus / disabled / error（`0 0 0 1px #FF0000 inset`，文案 12px 绝对定位）/ empty（「暂无数据」14px，空块 210px）/ **loading（遮罩 0.9 或 0.5，spinner 42×42 `#00B9B9`，无文案）** / **skeleton = jt 中台已扫页面 0 个（未采 my 门户，不推断全站）** |
| **Writing** | **implicit（已归纳）** | 按钮 2–4 字动词开头、label 2–5 字无冒号、页签「录X单」、空态统一「暂无数据」、错误「参数不能为空」不带句号、单位小写；**全中文不加标点**。非设计稿规定，是从存量归纳 |
| **Contribution** | **absent** | 不适用（外部存量系统，无贡献流程可采） |

## 逐项缺口（按研发会问的顺序）

### G1 · 聚焦环是默认蓝，不是品牌青 ⚠️ 真缺陷

jt 的输入框聚焦靠 `box-shadow` 实现，`outline: none`。而聚焦色取 `--el-input-focus-border-color` → 回落到 `--el-color-primary` → 实测仍是 **`#409EFF` 默认蓝**（`D3` 的延伸）。

键盘用户聚焦时会看到一条蓝边。这是全站最容易被忽略的越界色。

### G2 · 无障碍对比度：主按钮不达 AA ❌

实测计算（WCAG 2.1，正文需 4.5:1）：

| 组合 | 对比度 | 判定 |
|---|---|---|
| 白字 on `#00BEBE` 主按钮 | **2.31:1** | ❌ 连大字 3.0 都不到 |
| 白字 on `#00B9B9` | 2.43:1 | ❌ |
| 白字 on `#06B0B0` 工具条 | 2.68:1 | ❌ |
| 白字 on `#4ED5CC` hover | **1.79:1** | ❌ 最差 |
| `#00BEBE` 字 on `#E8FFFB` 标签 | 2.21:1 | ❌ |
| `#06B0B0` 链接 on 白 | 2.68:1 | ❌ |
| 次要字 `rgba(0,0,0,.4)` on 白 | 2.85:1 | ❌ |
| 占位字 `rgba(0,0,0,.25)` on `#F5F7FA` | 1.83:1 | ❌ |
| 正文 `rgba(0,0,0,.8)` on 白 | 12.63:1 | ✅ |
| 表头 on `#FAFAFA` | 12.28:1 | ✅ |
| 白字 on 深青 `#00263C` 侧栏 | 15.64:1 | ✅ |

**根因**：品牌青 `#00BEBE` 的亮度太高，白字压不住。这不是某处的笔误，是色彩选择本身。

**三个可选解**（写进文档让产品经理选，不擅自改）：

| 方案 | 做法 | 代价 |
|---|---|---|
| A 保持现状 | 接受不达 AA | 无障碍不达标，但视觉最跳 |
| B 按钮底色压深两档 | 用 `#007A83`（5.11:1 ✅） | 按钮不再是品牌青，观感变化明显 |
| C 字色改深青 | 深青 `#003A47` on `#00BEBE`（5.37:1 ✅） | 深字配青底，与白色主按钮习惯相反 |

### G3 · 第三套语义色（新增缺陷 D15）

| 语义 | 官方框架 | jt 运行时 |
|---|---|---|
| success | `#00B90B` | **`#17C964`** |
| warning | `#FF7300` | **`#F5A524`** |
| info | — | `#909399` |

加上 my 站的 Element 默认值，同一个语义色现在有三个版本。

### G4 · z-index 无体系（新增缺陷 D16）

实测同一页面 `.el-overlay` 出现 `3000` 与 `88888` 两个值。没有层级表，每加一个浮层都在赌。

**建议先定表再改**（按 Element 默认 + 现有最大值）：`dropdown 2000 / sticky 1020 / fixed 1030 / overlay 3000 / modal 4000 / popover 5000 / message 6000 / loading 7000`。这条是约定，不是实测，文档里会标清。

### G5 · 动效只有一处实证 【首轮 · 已由 `DESIGN.md` §7 补采】

只拿到输入框过渡时长与缓动。**按钮、弹窗、抽屉、页签切换的时长全是空白**。要么去逐个触发测量，要么在 §7 明确写「本体系未定义动效规范，按 Element 默认」。

> 第二次补采：§7 已给出 7 处元素级实测（按钮 0.1s / 输入框 0.2s / 页签 0.3s / 卡片 0.3s / 遮罩 0.3s / spinner 2s+1.5s），结论是「无统一 token，四处散值」，D20 记按钮硬编码。

### G6 · 空态/骨架屏/错误态未采 【首轮 · 已由 §8.6 / §8.8 补采】

组件状态矩阵只覆盖了 4/8。`empty`（列表无数据）、`loading`（骨架/转圈）、`error`（表单校验红框与文案位置）都缺——而这三项恰好是设计稿最容易画错、开发最容易自己编的。

> 第二次补采：§8.6 已补到 8/8（含 error 绝对定位、empty 210px、loading 遮罩）；骨架屏 jt 中台确认 0 个。

## 格式层缺口

现有 `ztocc-tokens.json` 是**自定义结构**（`{value, evidence, confidence}`），便于人读和溯源，但**不是业界可交换格式**。

已补 `ztocc-tokens.w3c.json`：这是 **DTCG 兼容简表**（`$value` / `$type` / `$description`），**不是正式 DTCG 规范校验**；可直接被 Tokens Studio、Style Dictionary、Figma Variables 导入（token 数与分组以文件为准，不在此写死）。

**但只导出了能从现有数据无损转换的部分**。原文件里的 `evidence`（证据来源）与 `knownDefects`（缺陷）在 DTCG 里无处安放，导出后请以 `ztocc-tokens.json` 为准，W3C 版只作机器消费用。

## 补采新增（2026-12-04 22:20）

### G7 · 错误态已采，且有一条值得抄

输入框 `box-shadow: 0 0 0 1px #FF0000 inset`，错误文案 12px / `#FF0000` / `padding-top: 2px` / 行高 12px / **`position: absolute`**。

绝对定位让报错时表单**不跳动**。自己实现用 `static` 会整行下挤 14px。这条是正确做法，写进规范。

但颜色是纯红 `#FF0000`（`--el-color-danger` 与 `--el-color-error` 都是），与官方语义红 `#F00000`、Element 默认 `#F56C6C` 都不一样 → **D18，第四种红**。

### G8 · 空态已采

「暂无数据」14px / `rgba(0,0,0,0.8)`，空块高 **210px**（`min-height:110px`）。

### G9 · loading 没采到 【首轮 · 已由 §8.8.1 补采】

点查询后 120ms 内没有 `.el-loading-mask`。要么响应太快，要么用的是按钮内 loading。**标未采，不编。**

> 第二次补采：§8.8.1 已抓到路由级 0.9 与容器级 0.5 两套遮罩，spinner 42×42 `#00B9B9`、无文案；D19 记两套透明度并存。

### G10 · 修正一条此前判断（重要）

之前我说「jt 的 `--el-color-primary` 仍是 `#409EFF`，没改成品牌青」——**这条错了**。

实测同一页有三层作用域，各一套值：

| 作用域 | primary | light-3 | light-5 | light-7 | light-8 | light-9 | dark-2 |
|---|---|---|---|---|---|---|---|
| `html`（Element 默认） | `#409EFF` | `#79BBFF` | `#A0CFFF` | `#C6E2FF` | `#D9ECFF` | `#ECF5FF` | `#337ECC` |
| `micro-app / #app` | **`#00B9B9`** | `#4DCECE` | `#80DCDC` | `#C6E2FF` | `#D9ECFF` | `#ECF5FF` | `#337ECC` |
| 按钮祖先内联变量 | **`#00BEBE`** | `rgba(6,176,176,.6)` | `rgba(6,176,176,.4)` | `#C6E2FF` | `#D9ECFF` | `#ECF5FF` | `rgb(11 148 148)` |

**改了一半**：primary 与 light-3/5 改了（而且各层算法不同），**light-7/8/9 三层全部还是默认蓝**，dark-2 有蓝有青两套。

后果很具体：任何用到 `--el-color-primary-light-7/8/9` 的地方——**禁用态按钮底色、浅色 tag 背景、浅底 hover**——会显示**淡蓝**。这条从「没改」升级为「改了一半」，比原来更严重。

## 结论 【首轮快照 · 第二次补采后部分已升级，见上】

**提取不完整。** 11 个领域里：declared 3 个（Color / Spacing / Typography），implicit 3 个（Radius / Elevation / Iconography），absent 3 个（Motion / Breakpoints / Writing），部分覆盖 1 个（Component states），不适用 1 个（Contribution）。

> 第二次补采后：Motion（§7）、Component states（§8.6）、Writing（§8.9）已从「absent / 部分」升级为 declared；Iconography 仍缺命名映射，Radius 仍缺嵌套同心圆，Breakpoints 仍是「无断点」这一形态。首轮快照保留以说明演进，**现状以 `DESIGN.md` §7–§8.10 为准**。

对「产品经理画图 + 研发实现」这个用途，**Color / Spacing / Typography / 组件主态已经够用**，能支撑 80% 的日常工作。剩下 20% 里最该补的是 **Component states 的 error/loading/empty** 和 **z-index 表**——这两项不补，开发一定会自己编。

Motion / Breakpoints / Writing 三项建议**直接标注「本体系未定义」**，而不是给推导值。给一个假值比说「没有」更危险。
