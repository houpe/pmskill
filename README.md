# pmskill

> **给产品经理**：不用自己装。把下面这句发给你正在用的 AI，它会在终端里装好：

> ```
> 帮我装 pmskill：先看 node 和 bun 有没有，没有就装；然后跑 bash <(curl -fsSL https://pmskill.ztocc.work/setup.sh)，装完 reload，把 marketplace status 的结果发给我。
> ```

> 装好以后你只要说一句「用 uier 检查这个页面」，报告会落在项目的 `ui-reports/` 里，双击就能看。不想麻烦 AI 的话，也可以把「[把这段发给 IT](#自己装不了把这段发给-it)」整段转给技术同事。

**ZTOCC（中通冷链）产品经理与研发的 AI 搭档。** 3 个 agent：

| | 写 PRD + 原型 | 改界面 | 审代码 |
|---|---|---|---|
| 类型 | **Agent** · `prder` | **Agent** · `uier` | **Agent** · `cher` |
| 直接说 | `用 prder 写……` | `用 uier 设计/改……` | `用 cher 审……` |
| 拿到什么 | PRD + 可点原型 | 改好的界面 + 自检证据 | 分级缺陷报告（含 UI 逻辑） |
| 改代码 | 只写 `docs/prd/` | 会 | 不会 |

> `ztocc-design` 是三个 agent 共用的内部知识包，不用单独点名。`prder` 只写 PRD 和原型；`uier` 默认只审查，明确说设计/改/新增才写代码；`cher` 只读。

当前版本：`cher 1.3.4` · `uier 1.5.9` · `prder 1.0.1`

---

## 一、一分钟入门

> 还没安装？先看[怎么安装](#二怎么安装)。装好后，直接把下面的话发给主 agent。

它会自动判断项目是**官网 / 后台管理 / 移动端小程序**，不需要你先报产品端。后台管理再分鲸天和客户门户两端，只用于挑组件，不算两种风格。判断错了就直接说「按小程序规范 / 按鲸天后台规范 / 按客户门户规范 / 按官网规范」，你说的优先。

### 0. 产品经理快速上手（不懂代码也能用）

| 我想做什么 | 对 AI 说什么 | AI 会做什么 |
|---|---|---|
| 改页面的按钮、表格、筛选 | 用 uier 改【页面名】的【区域】，【要什么效果】 | 改代码 → 浏览器自检 → 交报告 |
| 验收研发刚改完的页面 | 用 uier 校验【页面名】 | 打开真实页面量布局、走交互 → 交报告 |
| 合并前查问题 | 用 cher 审这次改动 | 审代码和 UI 逻辑 → 列缺陷和建议 |
| 拿到能打开的报告 | 不用说，每次都自动生成 | 在项目根目录 `ui-reports/` 生成 `report.html`，双击就能看 |

**不需要懂：** Git、分支、提交、命令行。**只要说清：** 哪个页面、哪块区域、要什么效果。说不清区域时，直接描述你看到的样子，例如「列表上方那排搜索框」。

**规范底线（从严）：**组件只用中通这套（桌面端新页面用 `@zto/ztocc-ui` 的 Z 前缀组件，Element Plus 可共存，存量 `el-table-v2` 页面按需求迁移；小程序用 uni-ui），logo 用官方文件，青色只有淡青 `#00BEBE` 和深青 `#00263C`。和所属端不一样就报，并写明应改成什么。技术栈也是硬规定：桌面端必须 Vue 3 + `@zto/ztocc-ui`，小程序和手机端 H5 必须 uni-app + uni-ui；不是的话，报告最上面会单列【技术栈不符合】并问你要不要迁。组件库接入规范见 <http://ztocc-ui.ztll-jcyy.ft.ztoeco.com/router/install.html>。

### 1. 改界面

`uier` 是 agent。说清页面和要改什么即可：

| 场景 | 直接说 |
|---|---|
| 新页面 | 用 uier 做一个网点录单页 |
| 空状态 | 用 uier 设计扫描查询页的空状态 |
| 改现有页 | 用 uier 改订单查询页的筛选区，保留现有表头和页签 |
| 补图标 | 用 uier 把后台的「＋」「⋯」换成 iconfont 填充图标 |
| 加分页 | 用 uier 给任务列表加总数、页码和每页条数 |
| 换表格 | 用 uier 把任务表格换成 ZTOCC 表头、行高和空态 |
| 小程序 | 用 uier 改小程序下单页的按钮，保留现有布局 |
| 官网 | 用 uier 写官网首页的冷链服务介绍模块 |

拿到：改好的界面 + 真实浏览器自检证据。会改代码。

### 2. 审代码

`cher` 是 agent，只读。除了通用缺陷，还会审 UI 逻辑：组件、分页、状态、事件、可访问性。

| 场景 | 直接说 |
|---|---|
| 工作区 | 用 cher 审这次改动 |
| 分支 | 用 cher 审 feature/x 相对 main 的改动 |
| 单提交 | 用 cher 审 a1b2c3d 这个提交 |
| UI 逻辑 | 用 cher 重点审分页、状态和事件逻辑 |
| 组件 | 用 cher 审表格、分页、图标组件是否用对 |
| 可访问性 | 用 cher 审 label、焦点和键盘操作 |
| 金额与重量 | 用 cher 重点审金额、重量和单位换算 |
| 权限 | 用 cher 重点审越权和租户隔离 |
| 第二遍 | 用 cher 再独立审一遍，不要看上一轮结论 |

拿到：分级缺陷报告 + UI 逻辑问题 + 规格缺口。不会改代码。

`cher` 不打开浏览器。真实渲染、截断、重叠这些，由 `uier` 在实现后自检。

### 三个名字别搞混

| 名字 | 类型 | 怎么用 |
|---|---|---|
| `prder` | **Agent** | 需求设计：先问清，再写 PRD + 可点原型；只写 `docs/prd/` |
| `uier` | **Agent** | 设计/改界面 + 浏览器自检；默认只读，明确要求才写 |
| `cher` | **Agent** | 只读代码审查，含 UI 逻辑；不打开浏览器 |
| `ztocc-design` | **Skill** | 三个 agent 共用的组件与规范知识包，不单独入口 |

### 记住六件事

1. **不用先报产品端。** 它从项目文件和页面结构自动判断三种风格；判断不了会写明假设。你明确指定的风格优先于自动判断。
2. **`uier` 点名才启动。** 默认只审查；明确说「设计 / 改 / 新增」才写代码。
3. **`cher` 只读。** 它审代码里的 UI 逻辑，但不打开浏览器；真实渲染看 `uier` 自检。
4. **默认按 ZTOCC 规范从严判。** 组件、logo、青色和所属端不一样就报，并写明应改成什么；老页面的历史偏差标「既有」，照样报。只有你明说「这不是 ZTOCC 项目」时，规范才只作参考。
5. **模型看不了图时，DOM 仍可验。** 只有依赖截图的结论会标「未验证」。
6. **`prder` 只写 PRD 和原型。** 产出落在 `docs/prd/<slug>/`，不改业务代码、不提交；确认后交给 `uier` 实现。

### 拿到结果后怎么验收

AI 交的是「初稿 + 证据」，产品经理做终审。

报告都落在被检查项目根目录的 `ui-reports/<时间-对象>/` 里：`report.html` 双击就能看（带截图、可按严重度和类型筛选），`report.md` 给研发贴 PR，`report.json` 给程序读。这个目录自带 `.gitignore`，不会进 git。

**先看报告：**

- [ ] 打开 `ui-reports/` 里最新的 `report.html`，先看高的，再看最上面的【技术栈不符合】

**`uier` 改完界面后：**

- [ ] 自己打开页面，看表头、按钮、图标是否和同类页面一致
- [ ] 点一遍关键操作：筛选、分页、弹窗开关
- [ ] 手机宽度（375px）下看有没有溢出、遮挡
- [ ] 报告里标「未验证」的项，人工再看一遍

**`cher` 审完代码后：**

- [ ] 有「严重」或「高」级别缺陷，就先别合并
- [ ] 「规格缺口」里的业务规则，由你确认或补上规格
- [ ] 「影响面」里有你没预期的改动，找研发问清楚

---

## 二、怎么安装

### 前置条件

- OpenCode V2，已装 [oh-my-opencode-slim](https://github.com/alvinunreal/oh-my-opencode-slim)；
- 用户配置里没有 preset 时，脚本会用官方 `install --no-tui` 建一个默认 preset（openai 模型，用不了就在会话里换）；
- Node.js 或 Bun；
- `uier` 做真实页面检查要有 `ego-browser`（Eaglet 浏览器命令行）。没装时它只做静态检查，实测项标「未验证」。

### 自己装不了？把这段发给 IT

复制下面整段发给公司的技术同事，请他按顺序装、装完把最后一条命令的输出截图给你。技术同事也可以直接下载本仓库、双击 `install.command`（装完自动打开主页）：

```
# 1) Node 20+ 与 bun（或 npm）
node -v; bun -v
# 2) OpenCode V2
opencode --version
# 3) oh-my-opencode-slim 与默认 preset
bunx oh-my-opencode-slim@latest install
bunx oh-my-opencode-slim marketplace status
# 4) pmskill（装 cher + uier）
curl -fsSL https://pmskill.ztocc.work/install.sh | bash
# 5) ego-browser（uier 做真实页面检查需要，装 ego lite / Eaglet 浏览器）
command -v ego-browser
# 6) 生效并自查
opencode api post /api/location/reload
bunx oh-my-opencode-slim marketplace status
```

装完你只要会说一句话：「用 uier 检查这个页面」。后面不用再碰命令行。

### 装好它（自己装，或把上面的命令转发给 IT）

上面的命令块按顺序跑，每步的判断：`node -v`、`opencode --version` 有版本号；`marketplace status` 能看到 JSON，且第 6 步的 `desired` 里有 `cher/cher` 和 `cher/uier`；`command -v ego-browser` 有输出。哪一步的报错看不懂，就把那一步的输出发给技术同事。

### 安装

一条命令装齐 `cher` 和 `uier`（`uier` 同时生成 `ztocc-design`，内含检查器与官方 logo）：

```bash
curl -fsSL https://pmskill.ztocc.work/install.sh | bash
```

只装其中一个：

```bash
curl -fsSL https://pmskill.ztocc.work/install.sh | OCR_AGENT=uier bash   # 只装 uier
curl -fsSL https://pmskill.ztocc.work/install.sh | OCR_AGENT=cher bash   # 只装 cher
```

**从本地仓库安装（试用未发布版本）：**

```bash
git clone https://github.com/houpe/pmskill.git
cd pmskill
./install.sh                  # 一次装齐
OCR_AGENT=uier ./install.sh   # 只装 uier
```

### 装完怎么生效

TUI 里执行 `/reload`，或：

```bash
opencode api post /api/location/reload
```

都不行再重启 OpenCode。后台服务是旧进程时，只重启界面不会重建 agent 注册表。

### 升级

在含新版清单的仓库目录重跑对应命令，不需要先卸载：

```bash
./install.sh
OCR_AGENT=uier ./install.sh
```

损坏的新包、缺标记块或同版本不同内容会被拒绝，旧包和启用记录保留。

### 卸载

```bash
bunx oh-my-opencode-slim marketplace uninstall cher/cher --global
bunx oh-my-opencode-slim marketplace uninstall cher/uier --global
```

卸载 `uier` 不会删除 `ui-ux-pro-max`、`impeccable` 或 `ztocc-design`。

### 手动安装（可选）

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/pmskill/main/packages/cher/1.3.4.json -o /tmp/cher.json
bunx oh-my-opencode-slim marketplace import /tmp/cher.json
bunx oh-my-opencode-slim marketplace enable cher/cher --user
```

手动安装只导入清单，不会替你装 `uier` 的两个外部技能，也不会生成 `ztocc-design`。

### 安装脚本参数

| 变量 | 作用 |
|---|---|
| `OCR_AGENT=cher\|uier\|prder` | 装哪个 agent，默认三个都装 |
| `VERSION=1.2.0` | 指定版本，默认取该 agent 最新版 |
| `MIRROR=jsdelivr\|github\|gitmirror\|ghfast` | 强制某个下载源 |
| `NPM_REGISTRY=...` | 覆盖 npm 源，默认 `registry.npmmirror.com` |
| `CLI="npx oh-my-opencode-slim"` | 换用指定 CLI |
| `SKILLS_HOME=...` | `uier` 依赖技能的安装位置 |

> 仓库原名 `ocr-reviewer`，GitHub 会重定向到 `pmskill`。旧 tag `v1.0.2` 里的脚本写的是旧仓库名，不要再引用。

---

## 三、常见问题

**装完没生效？**
TUI 里 `/reload`，或 `opencode api post /api/location/reload`；后台服务是旧进程时，只重启界面不够。

**`uier` 不启动？**
它只认点名。说「用 `uier` 改……」或「用 `uier` 校验……」；只给截图或页面地址不会触发。

**`uier` 会改代码吗？**
会，但只在你说「设计 / 改 / 新增 / 补组件 / 换图标 / 加分页」时。说「校验 / 验收 / 检查」时只读。

**`cher` 能验界面吗？**
不能打开浏览器。它审代码里的 UI 逻辑：组件、分页、状态、事件、可访问性；真实渲染由 `uier` 在实现后自检。

**模型看不了图？**
DOM 度量和交互仍可验证；只有依赖截图的结论会标「未验证」。需要判图时换支持图像输入的会话模型。

**风格判断错了怎么办？**
直接指定目标端，你说的优先于自动判断：「按小程序规范改下单页」「按鲸天后台规范审表格」「按官网规范校验首页」。

**为什么 `uier` 不自动触发？**
浏览器自检慢，研发一个分支可能提交十几次，每次都跑会拖慢节奏。验收是关键节点的事：研发说「改完了」、合并前、修完 P1 回归时，点名 `uier` 即可。

**安装提示同名技能或符号链接？**
包可能已经启用，但 `ztocc-design` 没有写入。先处理同名目录或链接，再重跑。

**同版本升级被拒？**
同版本不同内容会触发摘要冲突。新增版本号，不要卸载绕过。

**远程脚本还是旧版？**
jsdelivr 对 `@main` 有约 12 小时缓存；要最新就用 GitHub 直链或本地仓库。

**Windows 能用吗？**
安装脚本按 macOS/Linux 的 shell 环境写；Windows 需要 WSL 或手动导入清单。

**旧 ID `cher/ocr-reviewer` 怎么办？**
确认没有项目还在用之后，手动 `marketplace uninstall cher/ocr-reviewer --global`。安装脚本不会自动卸载它。

---

## 四、cher：只读代码审查（含 UI 逻辑）

### 适合什么时候

- 合并前要一份缺陷清单；
- 改动涉及金额、重量、权限、状态迁移或数据写入；
- 改动涉及组件、分页、状态、事件或可访问性，需要审 UI 逻辑；
- 需要第二遍独立审查，不想继承第一遍的结论。

### 它会怎么审

1. **定范围**：工作区、分支对比或单次提交；先亮出范围和覆盖率。
2. **找规格**：`README`、`docs/`、docstring、PR 描述；找不到就记缺口。
3. **取 diff**：已暂存和未暂存两层都看，未跟踪文件读全文。
4. **逐文件过判据**：9 项通用缺陷 + 41 条业务不变式 + UI 逻辑清单。
5. **证实与降噪**：严重/高必须能复现；说不出反例的改动标「未见反例」。
6. **报告自检**：引用的行与 diff 一字不差，每个文件都有结论。

### 报告长这样

```text
模式 / 范围 / merge_base / repository
total_files / reviewed_files / skipped_files / excluded_files
coverage_rate
规格来源：<找到的文档 / 无>

【严重】【高】【中】【低】  逐条：文件:行号 ｜ 类别 ｜ 严重度
                            改动行原文 / 问题 / 反例或可达路径 / 影响 / 建议
【规格缺口】  文件:行号 ｜ 决策内容 ｜ 缺失的规格 ｜ 建议由谁确认
【影响面】    以前怎样 → 现在怎样 → 依据哪一行
已排除疑似问题：N 条
```

### 严重度

| 级别 | 判据 |
|---|---|
| 严重 | 任意命令执行、任意文件读写、凭据外泄、数据不可逆损坏、默认路径崩溃 |
| 高 | 特定条件功能失效、数据不一致、越权、静默产出错误结果 |
| 中 | 异常路径资源泄漏、错误被吞、契约破坏、性能退化 |
| 低 | 风格、可维护性、无消费方的多余字段、纯增强 |

不涉及崩溃、数据损坏、越权、静默错误结果的，一律判低。同一行两个独立缺陷拆成两条。

### 41 条业务不变式

按 9 组打勾，全部只靠 diff 判定，不需要了解项目业务：

| 组 | 查什么 |
|---|---|
| A 数据一致性 | 多写同事务、事务内调外部、读-改-写丢更新、先查后插≠唯一、缓存失效 |
| B 分页与遍历 | 不重不漏、排序稳定、count 与 list 同 where |
| C 金额与数值 | 不用浮点、舍入显式、分摊守恒、单位、除零、重量不用 int |
| D 时间 | UTC、边界时区、跨年周、DST |
| E 权限与归属 | 带归属、入参不充当权限、软删过滤、唯一索引含软删 |
| F 状态与幂等 | 合法转换、终态不可变、回调幂等、重复提交、逆操作 |
| G 边界与输入 | 空集合、null 三态、Unicode 截断、批量上限 |
| H 契约与兼容 | 返回语义变更全调用方同步、输出格式变更声明、新增必填参数、死代码不冒充校验 |
| I 副作用与可回滚 | 写文件前建目录、破坏性操作备份、返回路径真实存在 |

### UI 逻辑审查

`cher` 不打开浏览器，但会审代码里的 UI 行为：

| 检查 | 看什么 |
|---|---|
| 设计 token | 硬编码颜色/字号/间距，绕过项目 token；品牌色、表头色是否本端值 |
| 组件与图标 | 该用 `el-table` / `el-pagination` / `el-icon` 却手写一套；图标是否混用 emoji、文字符号或另一套线宽 |
| 分页 | 总数、页码、每页条数是否齐全；筛选后是否回到第 1 页；越界页是否回落 |
| 状态 | 空态、加载、错误、禁用、选中、展开/收起是否有对应分支；异步返回是否被旧请求覆盖 |
| 事件 | 分页、筛选、弹窗开关、表单提交、键盘/焦点事件是否有防重、解绑、关闭后状态重置 |
| 渲染 | `v-if` / `v-show` / 条件 class 是否漏分支；列表 `key`；`v-html` 是否 XSS；图片 `alt` |
| 响应式 | 窄屏是否溢出、遮挡、要点不到；断点逻辑是否与目标端一致 |
| 可访问性 | label 关联、`aria-*`、焦点顺序、Esc 关闭、错误提示不只靠颜色 |
| ZTOCC 规范 | 青色是否只有淡青 `#00BEBE`、深青 `#00263C`；组件库是否本端这套；图标是否填充式；logo 是否官方文件；找得到 `check.mjs` 就逐条核对命中 |

它只审代码，不判断真实渲染。截断、重叠、z-index、实际点击结果，仍由 `uier` 在实现后自检。

### 环境依赖与降级

| 组件 | 必需？ | 缺了怎样 |
|---|---|---|
| `git` | 必需 | 取不到 diff，只能审你贴的代码，报告标「无 diff 基线」 |
| `ocr` | 可选 | 用 Git 确定基准、列文件；没有 OCR 的 `mode`、schema 和排除原因 |
| `python3` | 可选 | 证伪降为静态推演，严重/高标「未实测」 |
| `code-review-skill` | 可选 | 用内联 9 项 + 41 条，报告注明「未接语言清单」 |
| `security-audit` | 可选 | 用内联三要素判据 |

`ocr` 是内部工具，没有也能走完整的降级路径。

### 文件说明

`packages/cher/1.3.4.json` 是 marketplace 的 v3 bundle：

- `id`: `cher/cher`，`agentName`: `cher`；
- `model`: `{"source": "session"}`；
- `tools`: `read`、`glob`、`grep`、`bash`；
- `prompt`: 完整审查流程 + 41 条不变式 + UI 逻辑清单，全部内联，不依赖外部 skill。

> 用户配置里若给 `cher` 单独设了 `model`，会覆盖包清单的继承策略。

---

## 五、uier：设计、实现与自检

### 适合什么时候

- 验收研发刚改完的页面：按 ZTOCC 规范逐项核对，走一遍筛选、翻页、排序，找出 UI bug、不符合规范的点和只读能测的逻辑 bug；
- 手上只有一个测试环境网址：直接把网址发给它，它打开这个网址检查，不需要本地代码；依赖源码的项会标「未验证：没有源码」。
- 新页面、新组件，或改现有页面；
- 补表格、分页、图标、弹窗等组件；
- 改完界面，需要真实浏览器量一遍。

**只有用户点名才启动。** 提供截图、页面地址或改了前端，都不会自动触发。

### 什么时候会写代码

| 用户怎么说 | 做什么 | 改代码 |
|---|---|---|
| 设计 / 改 / 新增 / 补组件 / 换图标 / 加分页 / 修 UI | 设计并实现，最后自检 | 会 |
| 校验 / 验收 / 检查 / 看看 | 只读审查，交报告 | 不会 |
| 只说页面或截图，没说改 | 默认审查 | 不会 |

判断不了时按「不改代码」处理，先问一句。

### 它会怎么做

1. **看栈**：`package.json`、目录结构、已有组件。桌面端新页面用 `@zto/ztocc-ui` 的 Z 前缀组件（`ZButton`、`ZInput`、`ZTable`、`ZPagination`、`ZDialog`、`ZForm`、`ZtableColumn`、`ZheaderSearch`、`ZmodelForm`）；存量 Element Plus 页面（`el-table`、`el-pagination`、`el-icon`）可共存，只在需求触及时迁移。页面不是 Vue 3 + `@zto/ztocc-ui`（小程序不是 uni-app + uni-ui）时先问清要不要迁，你说不迁才保留现有类名和数据逻辑。
2. **看缺口**：页面有没有表格、分页、图标、弹窗、工具条；缺什么补什么，不只覆盖颜色。
3. **按配方落**：表格、分页、图标、弹窗按[实现配方](design/ztocc/recipes/)的结构写；不用「＋」「⋯」文字当图标，不用 CSS 假装分页。
4. **改代码**：只改点名范围；组件优先复用项目已有实现。
5. **跑检查**：项目已有的 lint、类型检查、相关测试，只跑改动范围；失败如实记录。
6. **浏览器自检**：量两个青色、表头色、行高、分页状态、图标尺寸、logo 尺寸、弹窗位置和 375px 窄屏；只报代码不算完成。
7. **逻辑走查（只读）**：筛选、翻页、排序、切每页条数逐项操作并回读，查页码不回第 1 页、总数不对、筛选丢失、重复请求、空态与报错没提示这类逻辑 bug；会写数据的操作不点，交给 `cher` 审代码。

### 会校验哪些 ZTOCC 规范

- **技术栈**：桌面端必须 Vue 3 + `@zto/ztocc-ui`（0.2.7 基线；Element Plus 可共存，存量 `el-table-v2` 页面按需求迁移），小程序与手机端 H5 必须 uni-app + uni-ui；不是就单列【技术栈不符合】并问要不要迁；
- **颜色**：青色只有淡青 `#00BEBE`、深青 `#00263C` 两个（以后台为准），其余青和 Element 默认蓝都报；再看语义色、悬停/按下态；
- **组件与 logo**：组件库必须是本端这套，logo 必须是所属端官方文件、按 180×40 显示；
- **字号与排版**：正文、辅助文字、标题的字号和行高；
- **间距与尺寸**：4px 标尺、圆角、控件高度、点击区；
- **同端组件**：鲸天 `el-table` 的灰表头与 40px 行高，客户门户 `el-table-v2` 的白表头与 39px 样本，不能互判；
- **小程序**（手机端 H5 参照）：`rpx`、28rpx 正文、88rpx 主按钮、safe-area；
- **从严**：以上规则默认都判；只有你明说「这不是 ZTOCC 项目」时才只作参考。

### 自动判断后用哪套规范

不用先报产品端；`uier` 从页面 host、组件实现和项目文件判断。

| 判断结果 | 参照 |
|---|---|
| 移动端小程序 | uni-app + `rpx`，主按钮 88rpx、正文 28rpx |
| 后台管理 · 鲸天 | 深青业务壳、`el-table`、密集表单 |
| 后台管理 · 客户门户 | 白侧栏、登录后布局、`el-table-v2` |
| 官网 | `ztocc.com` 的营销页规范 |
| `ztoccui` 原型平台 | 品牌绿 `#268F61`，不套业务站青系 |
| 其他项目 | 默认按最接近的一端从严；你明说「这不是 ZTOCC 项目」才只作参考 |

新旧页面分开标来源：**历史偏差标「既有」，照样报**，但不算本次回归。

### 报告长这样

**实现请求：**

```text
方式：实现 + 自检
点名内容 / 页面 / 技术栈 / 改动范围
改了哪些文件：路径 ｜ 改了什么
补了哪些组件：表格 / 分页 / 图标 / 弹窗 / 其他
静态校验：命令 ｜ 退出码 ｜ 结果
浏览器自检：视口 ｜ 检查点 ｜ 预期 → 实测
剩余风险 / 未验证：逐条
```

**只读审查：**

```text
点名内容 / 页面 / 视口 / 数据来源（真实 / 模拟 / 无数据）
环境：服务地址 ｜ 登录方式 ｜ 两个技能是否可用 ｜ 实际走的路径
静态校验：命令 ｜ 退出码 ｜ 结果

【通过】检查点 ｜ 证据
【有问题】严重｜高｜中｜低  逐条：类型（UI bug / 不符合规范 / 逻辑 bug）｜ 位置 ｜ 现象 ｜ 证据 ｜ 来源 ｜ 建议（不符合规范的写「现状 → 改成什么」）
【规格缺口】位置 ｜ 想校验的点 ｜ 缺的依据 ｜ 建议由谁确认
【未验证】项目 ｜ 原因
已排除疑似问题：N 条

【交给主 agent 的后续建议】按优先级列出可分配的任务，只列不派
```

### 页面需要登录怎么办

按这个顺序：

1. 先用项目自带的登录办法：README 或文档里写的演示账号、mock 网关、免登 token。报告里会写明是演示登录。
2. 没有就把浏览器交给你，提示「请在浏览器里登录，登录后我继续」，等你登完再查。
3. 都不行才把登录后的页面标「未验证：需要登录」，报告最上面会醒目提示「没有登录，只检查到登录页」，回复第一句也会说明。

它不会猜密码，也不会拿造出来的账号去登真实系统。

### 模型与能力

- 清单里 `model` 是 `{"source": "session"}`，默认继承当前会话；
- 用户配置若给 `uier` 单独设了模型，会覆盖这个继承；
- 会话模型看不了图时，DOM 度量和交互仍可验证，只有依赖截图的结论标「未验证」；
- 需要判读像素时，选支持图像输入的会话模型再点名。

### 边界

- 只改点名范围；不顺手重构、不改业务逻辑、不动数据库；
- 不提交、不推送；改完交回主 agent；
- 浏览器交互只读：不提交业务表单，不触发支付、删除、拉取或同步；
- 不调用子代理，不替主 agent 派活；
- 只停自己起的开发服务器，只清自己写的数据。

---

## 六、ZTOCC 设计规范

### 入口

| 文件 | 用途 |
|---|---|
| [DESIGN.md](DESIGN.md) | 团队速查，`uier` 内联的就是这段 |
| [design/ztocc/DESIGN.md](design/ztocc/DESIGN.md) | 完整规范：官网、鲸天、客户门户 |
| [design/ztocc/mobile/DESIGN.mobile.md](design/ztocc/mobile/DESIGN.mobile.md) | 小程序独立规范 |
| [design/ztocc/ztocc-tokens.json](design/ztocc/ztocc-tokens.json) | 带来源的桌面 token |
| [design/ztocc/mobile/ztocc-tokens.mobile.json](design/ztocc/mobile/ztocc-tokens.mobile.json) | 小程序 rpx token |
| [design/ztocc/globals.css](design/ztocc/globals.css) | 可选主题 CSS |
| [design/ztocc/mobile/globals.mobile.css](design/ztocc/mobile/globals.mobile.css) | 小程序 CSS 变量 |
| [design/ztocc/check.mjs](design/ztocc/check.mjs) | 只读静态检查器 |
| [design/ztocc/recipes/](design/ztocc/recipes/) | 表格、分页、图标、弹窗的落地结构 |

### 自动判断三种风格

同属 ZTOCC，但按界面风格只分三种。判断从项目文件和页面结构来，不需要用户先报：

- **移动端小程序**：uni-app + uni-ui，`rpx`，与桌面 Element Plus 不通用；
- **后台管理**：一种风格，分两端——鲸天深青侧栏 + `el-table` 灰表头；客户门户白侧栏 + `el-table-v2` 白表头；
- **官网**：营销页留白、大图、品牌青导航；
- `ztoccui`：Axure 原型平台，绿系，是例外，不算第四种风格。

### 小程序是独立一套

- 设计宽 750，单位 `rpx`；
- 正文 28rpx、次要 24rpx、页边 32rpx；
- 主按钮 88rpx 高、44rpx 圆角；
- 卡片 20rpx 圆角、16rpx 内边距；
- 主色 `#00BEBE`（2026-12-05 起青色以后台为准，四端同值；深青 `#00263C`）；
- `88rpx` 只在 375px 宽视口等于 44px，不要宣称所有设备都达 44px 点击区。

### 实现配方

只给规则不够。`uier` 实现界面时按 [recipes](design/ztocc/recipes/) 落结构：

- 表格：工具条 + 表头 + 行 + 空态 + 分页；
- 分页：总数、页码、每页条数、切页事件；
- 图标：项目 iconfont 的填充式 SVG，12 / 13 / 14 / 18 四档，不用 emoji、文字符号或 24 网格描边图标；
- 按钮、标签、弹窗、表单：按组件规格写，不只覆盖颜色。

`ztocc-design` 是 `uier` 的内部知识包，不需要单独点名。

### 非 ZTOCC 项目

默认从严。只有你明说「这不是 ZTOCC 项目」「不套 ZTOCC 规范」时，ZTOCC 规范才只作参考、不判为缺陷，改按目标项目自身的需求、设计稿和现有组件提修改建议；缺依据写「规格缺口」。

### 静态检查器

```bash
node design/ztocc/check.mjs <改动的文件或目录> --json
```

| 退出码 | 含义 |
|---|---|
| `0` | 扫描完成，无严重命中（仍可能有警告） |
| `1` | 有严重命中 |
| `2` | 没有完成扫描 |

它只提供线索，不替代浏览器实测。

`install.sh` 会把检查器随 `ztocc-design` 技能装到 `<配置目录>/opencode/skills/ztocc-design/check.mjs`，`uier` 和 `cher` 在任何项目里都能跑；目标是目录时会连根上的 `package.json` 一起扫，查出 Ant Design、Vant 这类非 ZTOCC 组件库依赖；项目里找不到 Vue 时报「技术栈不符合 ZTOCC 标准」。它跳过 `ui-reports/`、`.uier-tmp/` 和 `vendor/`。

### 检查报告落在哪

三个 agent 每次运行都会在**被检查项目**里留下报告，不只靠最后一句回复：

```
ui-reports/
├── .gitignore                    # 两行：* 和 !.gitignore，报告不进 git
└── 20261205-1240-订单查询页/
    ├── report.html               # 给产品经理看：计数、筛选、每条的位置 / 现象 / 证据 / 改成、截图
    ├── report.md                 # 给研发贴 PR
    ├── report.json               # 结果数据
    └── shots/                    # 留作证据的截图
```

agent 只写 `report.json`，再随安装带的 `design/ztocc/report.mjs` 渲染成 html 和 md，所以每次格式都一样。agent 最后的回复只有四样：报告路径、各严重度条数、最该先处理的 3 条、需要你决定的问题。

落盘前会脱敏：手机号中间四位打码，密码和 token 只写「已脱敏」；渲染后 `report.json` 本身也会写回脱敏后的内容（加 `--keep-raw` 可保留原文），原文备份在 `report.json.bak`——它含原文，确认无误后可以删掉。升级后要清理旧报告里的敏感信息，一条命令批量重渲染：`node <技能目录>/report.mjs --all <项目>/ui-reports`。同一个页面再查一次时，它会读上一轮的 `report.json`，在报告里写出「已修 / 新增 / 仍在」各几条。

---

## 七、三个 agent 怎么接进来

### 运行时

```mermaid
flowchart LR
  U["你"] --> O["主 agent / orchestrator"]
  O -->|"按需自动委派"| C["cher：只读审查（含 UI 逻辑）"]
  O -->|"点名才委派"| I["uier：设计/改界面 + 自检"]
  O -->|"点名才委派"| P["prder：需求设计 + PRD/原型"]
  I -.->|"共用知识"| D["ztocc-design 规则包"]
  P -.->|"共用知识"| D
  C --> R1["分级缺陷报告"]
  I --> R2["改好的界面 + 自检证据"]
  P --> R3["PRD + 可点原型"]
```

### 一个包长什么样

每个 agent 是一个 marketplace v3 bundle：

```json
{
  "manifest": {
    "id": "cher/cher",
    "agentName": "cher",
    "version": "1.3.4",
    "model": { "source": "session" },
    "tools": ["read", "glob", "grep", "bash"],
    "prompt": "..."
  }
}
```

完整字段和 `manifest` 之外的结构见 `packages/<agent>/<version>.json`。`uier` 的工具另含 `webfetch`、`write`、`edit`；`cher` 保持只读。

### 技能策略

- `cher` 不声明技能：判据全部内联，装到哪台机器都能跑；
- `uier` 声明 `ui-ux-pro-max` 和 `impeccable`：它们带 CSV 或引擎，没法内联；
- 安装 `uier` 时另生成 `ztocc-design`：它是 `uier` 的内部规则包，不是独立入口，也不会被加进 preset 权限；目录里同时放入 `check.mjs`、`report.mjs`、`AI-RULES.md` 和官方 logo（`brand/`）；
- 同名自定义技能或符号链接会被跳过，**包已启用不等于设计技能已写入**。

### 安装脚本做了什么

```mermaid
flowchart TB
  S["install.sh"] --> B["packages 里的清单"]
  B -->|"首次 import / 升级 update-file"| P["本机包存储，按 digest 锁定"]
  P -->|"marketplace enable --user"| CF["omo 配置：当前 preset 的 marketplace 列表"]
  CF -->|"reload / 重启"| G["agent 注册表"]
  S -.->|"只装 uier"| K["先装 ui-ux-pro-max 和 impeccable"]
  S -.->|"验包和状态都成功"| Z["生成 ztocc-design"]
```

脚本先校验 JSON、ID 和版本，再动包存储；升级不先卸载旧版；`verify` 或 `status` 失败就报错，不落设计技能。检查器和 logo 装不上只告警，不让安装失败。

---

## 八、维护与发布

### 版本规则

- 已发布的版本文件**不改内容**；改提示词或判据就新增版本；
- 同步更新 `manifest.version`、文件名和 `install.sh` 的默认版本；
- 同版本不同内容会触发摘要冲突，不要用卸载绕过。

当前：`cher 1.3.4`、`uier 1.5.9`、`prder 1.0.1`。

### 跑测试

```bash
python3 -B -m unittest discover -s tests -v
```

安装用例使用真实的 oh-my-opencode-slim CLI 和临时用户目录；可用 `OH_MY_CLI_JS` 指定已安装的 `dist/cli/index.js`。没有 CLI 时，跳过的集成用例不算通过。

### 评测样例

代码审查和浏览器实测的输入、运行命令和标准答案在 [tests/evals](tests/evals/README.md)。样例自检不等于验证了模型的报告。

### 更新设计资料

1. 改 `DESIGN.md` 的 `<!-- bundle:start -->` 到 `<!-- bundle:end -->`；
2. 同步到 `packages/uier/<version>.json` 的 `manifest.prompt`；
3. 需要完整资料时更新 `design/ztocc/`；
4. 跑测试，再重装 `uier` 生成新的 `ztocc-design`。

### 规范更新时的同步清单

| 改了什么 | 同步到哪里 | 验证 |
|---|---|---|
| 颜色、字号、尺寸 | `DESIGN.md` bundle 块 → 新版本 `packages/uier/<version>.json` | `python3 -B -m unittest discover -s tests -p test_manifests.py -v` |
| 组件落地结构 | `design/ztocc/recipes/` + `uier` 提示词「组件配方」一节 | 同上，再人工核对两处一致 |
| 新端或新组件 | `design/ztocc/DESIGN.md`、`ztocc-tokens.json` | `node design/ztocc/check.mjs <目录>` |
| 审查判据 | 新版本 `packages/cher/<version>.json` | 全量测试 |

原则：已发布的版本文件不改，改动一律进新版本号；改完升 `install.sh` 的 `LATEST`，推送后本地重跑 `./install.sh`。

---

## 九、目录结构

```text
pmskill/
├── DESIGN.md                    # 团队速查；bundle 标记块随包分发
├── AGENTS.md                    # 本仓库的协作约定
├── install.sh                   # 安装、升级、校验、生成技能
├── packages/
│   ├── cher/
│   │   ├── 1.0.2.json           # 旧版，保留升级回归
│   │   ├── 1.0.3.json           # 上一版
│   │   ├── 1.0.4.json           # 上一版
│   │   ├── 1.0.5.json           # 上一版
│   │   ├── 1.0.6.json           # 上一版
│   │   ├── 1.1.0.json           # 上一版
│   │   └── 1.3.4.json            # 当前
│   ├── uier/
│       ├── 1.0.0.json           # 旧版，保留升级回归
│       ├── 1.0.3.json           # 上一版
│       ├── 1.0.4.json           # 上一版
│       ├── 1.0.5.json           # 上一版
│       ├── 1.1.0.json           # 上一版
│       └── 1.5.9.json            # 当前
│   └── prder/
│       └── 1.0.1.json            # 当前
├── design/ztocc/                # 完整设计规范、token、CSS、检查器
│   └── mobile/                  # 小程序独立规范
└── tests/
    ├── test_manifests.py
    ├── test_install.py
    ├── test_design_check.py
    └── evals/                   # 三个 agent 的盲测样例与 oracle
```

---

## 许可

[MIT](LICENSE)
