# pmskill

**ZTOCC（中通冷链）产品经理与研发的 AI 搭档。** 2 个 agent + 1 个技能：

| | 设计新页面 | 审一次改动 | 验收一个页面 |
|---|---|---|---|
| 类型 | **Skill** · `ztocc-design` | **Agent** · `cher` | **Agent** · `uier` |
| 直接说 | `用 ztocc-design 设计……` | `用 cher 审……` | `用 uier 校验……` |
| 拿到什么 | 页面结构、组件、token | 分级缺陷报告、规格缺口、影响面 | ZTOCC 规范符合性 + 实测证据 |
| 改代码 | 不会 | 不会 | 不会 |

> `cher`、`uier` 是 agent；`ztocc-design` 是技能，由主 agent 读取，不能单独“点名启动”。`uier` 不点名不启动。

当前版本：`cher 1.0.6` · `uier 1.0.5`

---

## 一、一分钟入门

> 还没安装？先看[怎么安装](#二怎么安装)。装好后，直接把下面的话发给主 agent。

它会自动判断项目是**官网 / 后台管理 / 移动端小程序**，不需要你先报产品端。后台管理再分鲸天和客户门户两端，只用于挑组件，不算两种风格。

### 1. 设计页面

`ztocc-design` 是技能。说清页面和状态即可：

| 场景 | 直接说 |
|---|---|
| 空状态 | 用 ztocc-design 设计扫描查询页的空状态 |
| 新页面 | 用 ztocc-design 做一个网点录单页 |
| 改现有页 | 用 ztocc-design 改订单查询页的筛选区，保留现有表头和页签 |
| 小程序 | 用 ztocc-design 改小程序下单页的按钮，保留现有布局 |
| 官网 | 用 ztocc-design 写官网首页的冷链服务介绍模块 |
| 只出规范 | 用 ztocc-design 只给这个页面的字号、间距和颜色，不写代码 |

拿到：页面结构、组件、token。不会改代码。

### 2. 审代码

`cher` 是 agent，只读。工作区、分支、单次提交都能审：

| 场景 | 直接说 |
|---|---|
| 工作区 | 用 cher 审这次改动 |
| 分支 | 用 cher 审 feature/x 相对 main 的改动 |
| 单提交 | 用 cher 审 a1b2c3d 这个提交 |
| 金额与重量 | 用 cher 重点审金额、重量和单位换算 |
| 权限 | 用 cher 重点审越权和租户隔离 |
| 第二遍 | 用 cher 再独立审一遍，不要看上一轮结论 |
| 只看缺口 | 用 cher 只列缺规格的业务决策 |

拿到：分级缺陷报告、规格缺口、影响面。不会改代码。主 agent 也会按需自动把「需要缺陷报告」的活派给 `cher`。

### 3. 验收页面

`uier` 是 agent，**只有点名才启动**。它会开真实浏览器，量布局、走交互，并对照 ZTOCC 规范：

| 场景 | 直接说 |
|---|---|
| 列表页 | 用 uier 校验订单列表页的筛选区改动 |
| 空状态 | 用 uier 校验订单查询页的空状态 |
| 窄屏 | 用 uier 校验设置页在 390 宽下的布局 |
| 弹窗 | 用 uier 校验新增地址弹窗的打开、关闭和校验提示 |
| 小程序 | 用 uier 校验小程序下单页的主按钮和底部安全区 |
| 回归 | 用 uier 校验刚修的表格截断问题 |
| 只看规范 | 用 uier 只对照 ZTOCC 规范，不测交互 |

拿到：ZTOCC 规范符合性 + 实测证据。不会改代码。

只发截图、只给页面地址，都不算点名。

### 三个名字别搞混

| 名字 | 类型 | 怎么用 |
|---|---|---|
| `ztocc-design` | **Skill** | 主 agent 读取，不能单独“点名启动” |
| `cher` | **Agent** | 可自动委派，也可点名；只读 |
| `uier` | **Agent** | 只有点名才启动；只读 |

### 记住五件事

1. **不用先报产品端。** 它从项目文件和页面结构自动判断三种风格；判断不了会写明假设。
2. **`uier` 点名才启动。** 它不是每次前端改动的例行步骤。
3. **两个 agent 都只读。** 报告交回主 agent，修不修、谁来修由主 agent 决定。
4. **项目不是 ZTOCC 时，规范只作参考。** 按项目自身的设计给建议，不把 ZTOCC 色值判成缺陷。
5. **模型看不了图时，DOM 仍可验。** 只有依赖截图的结论会标「未验证」。

---

## 二、怎么安装

### 前置条件

- OpenCode V2，已装 [oh-my-opencode-slim](https://github.com/alvinunreal/oh-my-opencode-slim)；
- 用户配置里已有活动 preset（脚本不会替你选）；
- Node.js 或 Bun。

### 安装

**`cher`（代码审查）：**

```bash
curl -fsSL https://cdn.jsdelivr.net/gh/houpe/pmskill@main/install.sh | bash
```

**`uier`（界面实测，同时生成 `ztocc-design`）：**

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/pmskill/main/install.sh | OCR_AGENT=uier bash
```

**从本地仓库安装（试用未发布版本）：**

```bash
git clone https://github.com/houpe/pmskill.git
cd pmskill
./install.sh                  # cher
OCR_AGENT=uier ./install.sh   # uier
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
curl -fsSL https://raw.githubusercontent.com/houpe/pmskill/main/packages/cher/1.0.6.json -o /tmp/cher.json
bunx oh-my-opencode-slim marketplace import /tmp/cher.json
bunx oh-my-opencode-slim marketplace enable cher/cher --user
```

手动安装只导入清单，不会替你装 `uier` 的两个外部技能，也不会生成 `ztocc-design`。

### 安装脚本参数

| 变量 | 作用 |
|---|---|
| `OCR_AGENT=cher\|uier` | 装哪个 agent，默认 `cher` |
| `VERSION=1.0.6` | 指定版本，默认取该 agent 最新版 |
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
它只认点名。说「用 `uier` 校验……」；只给截图或页面地址不会触发。

**模型看不了图？**
DOM 度量和交互仍可验证；只有依赖截图的结论会标「未验证」。需要判图时换支持图像输入的会话模型。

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

## 四、cher：只读代码审查

### 适合什么时候

- 合并前要一份缺陷清单；
- 改动涉及金额、重量、权限、状态迁移或数据写入；
- 需要第二遍独立审查，不想继承第一遍的结论。

### 它会怎么审

1. **定范围**：工作区、分支对比或单次提交；先亮出范围和覆盖率。
2. **找规格**：`README`、`docs/`、docstring、PR 描述；找不到就记缺口。
3. **取 diff**：已暂存和未暂存两层都看，未跟踪文件读全文。
4. **逐文件过判据**：9 项通用缺陷 + 41 条业务不变式。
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

`packages/cher/1.0.6.json` 是 marketplace 的 v3 bundle：

- `id`: `cher/cher`，`agentName`: `cher`；
- `model`: `{"source": "session"}`；
- `tools`: `read`、`glob`、`grep`、`bash`；
- `prompt`: 完整审查流程 + 41 条不变式，全部内联，不依赖外部 skill。

> 用户配置里若给 `cher` 单独设了 `model`，会覆盖包清单的继承策略。

---

## 五、uier：点名才启动的界面实测

### 适合什么时候

- 页面改完，想确认真实浏览器里的布局和交互；
- 想确认页面是否符合 ZTOCC 规范：颜色、字号、间距、圆角、控件尺寸、同端组件；
- 设计稿或需求说「应该怎样」，需要量出「实际怎样」；
- 修完一个 UI 缺陷，要回归验证。

**只有用户点名才启动。** 提供截图、页面地址或改了前端，都不会自动触发。

### 它会怎么验

1. **环境自检**：`ego-browser`、两个技能、Node、包管理器、`python3` 能不能用。
2. **定依据**：需求 / 设计稿 / 仓库规格优先；ZTOCC 页面再读取同端 ZTOCC 速查，逐项对照颜色、字号、间距、圆角、控件尺寸和组件实现。
3. **起服务与登录**：有现成服务就用；登录态没有就交回用户。
4. **静态校验**：只跑改动相关文件；有 `design/ztocc/check.mjs` 时可按需跑。
5. **实测**：等页面稳定 → 量布局 → 走交互 → 回读内容 → 截图 → 过启发式清单。
6. **交叉验证**：截图说有问题，回 DOM 再确认一次；区分本次改动和既有问题。

### 会校验哪些 ZTOCC 规范

- **颜色**：本端主色、语义色、悬停/按下态；不混 Element 默认蓝，不把历史色值当新标准；
- **字号与排版**：正文、辅助文字、标题的字号和行高；
- **间距与尺寸**：4px 标尺、圆角、控件高度、点击区；
- **同端组件**：鲸天 `el-table` 的灰表头与 40px 行高，客户门户 `el-table-v2` 的白表头与 39px 样本，不能互判；
- **小程序**：`rpx`、28rpx 正文、88rpx 主按钮、safe-area；
- **非 ZTOCC 项目**：以上规则只作参考，按项目自身的设计给建议。

### 自动判断后用哪套规范

不用先报产品端；`uier` 从页面 host、组件实现和项目文件判断。

| 判断结果 | 参照 |
|---|---|
| 移动端小程序 | uni-app + `rpx`，主按钮 88rpx、正文 28rpx |
| 后台管理 · 鲸天 | 深青业务壳、`el-table`、密集表单 |
| 后台管理 · 客户门户 | 白侧栏、登录后布局、`el-table-v2` |
| 官网 | `ztocc.com` 的营销页规范 |
| `ztoccui` 原型平台 | 品牌绿 `#268F61`，不套业务站青系 |
| 其他项目 | ZTOCC 规则只作参考，按项目自身设计给建议 |

新旧页面分开：**新设计用目标值，存量页只列现状**；历史差异不算本次回归。

### 报告长这样

```text
点名内容 / 页面 / 视口 / 数据来源（真实 / 模拟 / 无数据）
环境：服务地址 ｜ 登录方式 ｜ 两个技能是否可用 ｜ 实际走的路径
静态校验：命令 ｜ 退出码 ｜ 结果

【通过】检查点 ｜ 证据
【有问题】严重｜高｜中｜低  逐条：位置 ｜ 现象 ｜ 证据 ｜ 来源 ｜ 建议
【规格缺口】位置 ｜ 想校验的点 ｜ 缺的依据 ｜ 建议由谁确认
【未验证】项目 ｜ 原因
已排除疑似问题：N 条

【交给主 agent 的后续建议】按优先级列出可分配的任务，只列不派
```

### 模型与能力

- 清单里 `model` 是 `{"source": "session"}`，默认继承当前会话；
- 用户配置若给 `uier` 单独设了模型，会覆盖这个继承；
- 会话模型看不了图时，DOM 度量和交互仍可验证，只有依赖截图的结论标「未验证」；
- 需要判读像素时，选支持图像输入的会话模型再点名。

### 边界

- 只读：不改代码，不提交，不推送，不改数据库；
- 不提交业务表单，不触发支付、删除、拉取或同步；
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
- 主色 `#01BEBE`；桌面框架目标仍是 `#00BEBE`；
- `88rpx` 只在 375px 宽视口等于 44px，不要宣称所有设备都达 44px 点击区。

### 非 ZTOCC 项目

ZTOCC 规范只作参考，不判为缺陷。按目标项目自身的需求、设计稿和现有组件提修改建议；缺依据写「规格缺口」，不硬套色值和尺寸。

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

---

## 七、两个 agent 怎么接进来

### 运行时

```mermaid
flowchart LR
  U["你"] --> O["主 agent / orchestrator"]
  O -->|"按需自动委派"| C["cher：只读审查"]
  O -->|"点名才委派"| I["uier：界面实测"]
  O -->|"设计页面"| D["ztocc-design 技能"]
  C --> R1["分级缺陷报告"]
  I --> R2["实测校验报告"]
  D --> R3["页面结构 + token"]
```

### 一个包长什么样

每个 agent 是一个 marketplace v3 bundle：

```json
{
  "manifest": {
    "id": "cher/cher",
    "agentName": "cher",
    "version": "1.0.6",
    "model": { "source": "session" },
    "tools": ["read", "glob", "grep", "bash"],
    "prompt": "..."
  }
}
```

完整字段和 `manifest` 之外的结构见 `packages/<agent>/<version>.json`。

### 技能策略

- `cher` 不声明技能：判据全部内联，装到哪台机器都能跑；
- `uier` 声明 `ui-ux-pro-max` 和 `impeccable`：它们带 CSV 或引擎，没法内联；
- 安装 `uier` 时另生成 `ztocc-design`：它不是 marketplace 必需技能，不会被加进 preset 权限；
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

脚本先校验 JSON、ID 和版本，再动包存储；升级不先卸载旧版；`verify` 或 `status` 失败就报错，不落设计技能。

---

## 八、维护与发布

### 版本规则

- 已发布的版本文件**不改内容**；改提示词或判据就新增版本；
- 同步更新 `manifest.version`、文件名和 `install.sh` 的默认版本；
- 同版本不同内容会触发摘要冲突，不要用卸载绕过。

当前：`cher 1.0.6`、`uier 1.0.5`。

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
│   │   └── 1.0.6.json           # 当前
│   └── uier/
│       ├── 1.0.0.json           # 旧版，保留升级回归
│       ├── 1.0.3.json           # 上一版
│       ├── 1.0.4.json           # 上一版
│       └── 1.0.5.json           # 当前
├── design/ztocc/                # 完整设计规范、token、CSS、检查器
│   └── mobile/                  # 小程序独立规范
└── tests/
    ├── test_manifests.py
    ├── test_install.py
    ├── test_design_check.py
    └── evals/                   # 两个 agent 的盲测样例与 oracle
```

---

## 许可

[MIT](LICENSE)
