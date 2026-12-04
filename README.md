# pmskill

面向 **ZTOCC（中通冷链）的产品经理和研发**，供 [oh-my-opencode-slim](https://github.com/alvinunreal/oh-my-opencode-slim) 使用。做原型或验收先查 [ZTOCC 设计速查](DESIGN.md)；[完整设计规范](design/ztocc/DESIGN.md)覆盖官网、鲸天中台和客户门户，[小程序规范](design/ztocc/mobile/DESIGN.mobile.md)是独立的 uni-app 体系。比如鲸天扫描查询的表头是灰底，客户门户订单查询的表头是白底，两者都符合各自的规范。

| 想做什么 | 怎么用 |
|---|---|
| 设计页面或原型 | 在本项目按 `DESIGN.md`；安装新版后也可以说「用 `ztocc-design` 设计鲸天扫描查询页的空状态」。不启动 `uier`。 |
| 写样式 | 查[有来源的设计变量](design/ztocc/ztocc-tokens.json)和[主题 CSS](design/ztocc/globals.css)；小程序用 [rpx 变量](design/ztocc/mobile/ztocc-tokens.mobile.json)和 [mobile CSS](design/ztocc/mobile/globals.mobile.css)。主题不会自动注入业务项目。 |
| 验收页面 | 说「用 `uier` 校验客户门户订单查询的表头与页签」。`uier` 内置与设计技能相同的速查；[静态检查器](design/ztocc/check.mjs)只提供线索，不能替代浏览器实测。 |

每个 agent 是一个 marketplace 包：一个 JSON 清单文件，里面是系统提示词、工具、技能和路由规则。`install.sh` 负责导入并启用。

现在有两个 agent：

| agent | 一句话 | 怎么触发 | 清单里带的技能 |
|---|---|---|---|
| [`cher`](#cher只读代码审查) | 只读代码审查：给一段改动，交一份分级缺陷报告 | 主 agent 按需自动委派，也可以点名 | 不声明技能，判据全部内联 |
| [`uier`](#uier点名才启动的界面实测) | 界面实测：在真实浏览器里把页面跑一遍，交一份带证据的校验报告 | 只在点名时启动 | `ui-ux-pro-max`、`impeccable`；安装时另生成 `ztocc-design` 速查 |

当前版本：**`cher 1.0.3`、`uier 1.0.3`**。这一版把 ZTOCC 设计体系接进 `uier`：官网、鲸天、客户门户各用同端规范，uni-app 小程序是独立的一套 token；项目不属于 ZTOCC 时，规范只作参考，按项目自身的设计给建议，不硬判成缺陷。

> 仓库原名 `ocr-reviewer`，GitHub 会把旧地址重定向到这里。安装命令请用新名字。旧 tag `v1.0.2` 里的脚本写的还是旧仓库名，不要再引用。

- [两个 agent 分别有什么功能](#两个-agent-分别有什么功能)
- [技术架构](#技术架构)
- [安装、升级与卸载](#安装升级与卸载)
- [cher 详细](#cher-详细)
- [uier 详细](#uier-详细)

## 两个 agent 分别有什么功能

### cher：只读代码审查

给它一段改动（PR、分支对比、单次提交或工作区），它交一份能直接贴进 PR 的中文分级缺陷报告。

| 功能 | 具体做什么 |
|---|---|
| 定范围 | 按你说的选工作区改动、分支对比（`--from`、`--to`）或单次提交（`-c`），并在报告开头把范围亮出来 |
| 范围自检 | 参数没生效、基准算错、文件被静默排除，都会暴露出来，不会默默审错东西 |
| 先找规格 | 从 `README`、`docs/`、docstring、PR 描述里抽成可验证的命题再读代码；找不到规格就记进「规格缺口」，不硬判 |
| 逐文件审查 | 对照 9 项通用缺陷（输入校验、鉴权、资源释放、错误处理、并发、事务与幂等、日志敏感信息、兼容性与契约、测试覆盖）和 40 条业务不变式 |
| 影响面分析 | 改变了哪个流程或调用方：以前怎样、现在怎样、依据哪一行 |
| 证实与降噪 | 严重与高必须给出可达路径或最小复现，指不出来就降级或丢弃；能跑验证时用项目已有命令真跑，如实报命令与退出码 |
| 报告自检 | 引用的改动行与 diff 一字不差，行号落在改动范围内，每个文件都有结论 |
| 第二遍独立审查 | 可以按「不看主会话历史、只给范围和格式」的子代理 brief，再做一遍交叉验证 |

产出：按严重、高、中、低分级的缺陷清单，加上「规格缺口」「影响面」「已排除疑似问题」。

**不改代码。** 即使要求「审查并修复」，`cher` 也只交报告；修复由主 agent 另行安排。

### uier：点名才启动的界面实测

你说「用 uier 校验某页面」，它在真实浏览器里把页面跑一遍，交一份带证据的中文校验报告。

| 功能 | 具体做什么 |
|---|---|
| 环境自检 | 查 `ego-browser`、两个技能、`node`、包管理器、`python3` 能不能用，并在报告开头写明实际走了哪条路径 |
| 定范围与依据 | 读改动涉及的页面和组件；按需求、设计稿、规格文档、组件注释找「什么叫对」；再用 `ui-ux-pro-max` 检索几条通用 UX 准则垫底 |
| ZTOCC 依据 | 官网、鲸天、客户门户、小程序分别用各自规范；新页面用目标值，存量页只列现状。非 ZTOCC 项目只把规范当参考，按项目自身的设计给建议 |
| 起服务、登录 | 有现成的开发服务器就用；复用浏览器里的登录态，没有就交回给用户。不猜密码，不动数据库 |
| 静态校验 | 用项目自己的命令跑格式、代码、样式检查（只跑改动的文件）、相关测试、类型检查（和基线对比），再用 `impeccable detect` 跑设计检测器 |
| 量布局 | 量容器和子项的高度与坐标：是否同一行、是否重叠、是否截断、对比度够不够、按钮为什么禁用 |
| 走交互 | 悬停下拉、打开抽屉和弹窗、展开明细、切换页签，每做一步读回打开的内容，关闭后确认页面恢复 |
| 覆盖其它状态 | 真实数据没覆盖的空态、异常态、展开态，在开发模式下把页面内存里的状态临时换成模拟数据来验证，报告里标「模拟数据」 |
| 判读截图 | 每个关键形态截一张图，直接看图像素。读不到图就写读不到，不编 |
| 交叉验证 | 截图和检测器说的「有问题」，逐条回到 DOM 确认；区分本次改动、既有问题和来源未确认 |
| 收尾 | 关任务空间、停自己起的服务、删临时文件，只清自己写入的登录态 |

产出：「通过」「有问题」「规格缺口」「未验证」「已排除疑似问题」，最后附一份**给主 agent 的后续建议清单**。

**只校验，不改代码。** 报告交回主 agent，后面的活（修不修、谁修、先修哪个）由主 agent 决定和分配。它不直接关联 fixer，也不调用任何子代理。

### 怎么选

| 场景 | 用谁 |
|---|---|
| 改了后端逻辑、金额、权限、状态迁移，合并前要一份缺陷报告 | `cher` |
| 改了前端页面，想知道真实浏览器里到底长什么样、能不能用 | `uier` |
| 两样都要 | 先让 `cher` 审代码，再点名 `uier` 实测页面。两份报告都回主 agent |

## 技术架构

### 运行时：谁调用谁

```mermaid
flowchart LR
  U["用户"] --> O["主 agent"]
  O -->|"按 delegateWhen 自动委派"| CR["cher 代码审查"]
  U -.->|"点名"| R["uier 界面实测"]
  O -.->|"点名后才派"| R
  CR -->|"分级缺陷报告"| O
  R -->|"带证据的校验报告和后续建议清单"| O
  O -->|"分配修复任务"| F["fixer 等执行角色"]
```

两个 agent 都是只读的评审角色。它们把报告交回主 agent，修复由主 agent 分配。

### 一个包长什么样

每个 agent 是 `packages/<agent>/<版本>.json` 一个文件，结构是 `{"manifest": {...}}`，用 marketplace 的 v3 schema，字段和官方的 `alvin/debugger` 对齐。

| 字段 | 作用 | cher | uier |
|---|---|---|---|
| `id`、`agentName`、`displayName` | 包 ID、运行时名字、面板显示名 | `cher/cher`、`cher`、`Cher` | `cher/uier`、`uier`、`Uier` |
| `version` | 包版本，和文件名一致 | `1.0.3` | `1.0.3` |
| `prompt` | 系统提示词，Markdown | 审查流程和判据，全部内联 | 实测流程和判据，全部内联 |
| `model` | 模型策略 | 继承当前会话（`session`） | 同左，不指定 provider |
| `tools` | 允许使用的工具 | `read`、`glob`、`grep`、`bash` | `read`、`glob`、`grep`、`bash`、`webfetch` |
| `skills` | 允许加载的技能 | 无 | `ui-ux-pro-max`、`impeccable` |
| `mcps` | 允许使用的 MCP | 无 | 无 |
| `routing` | 给主 agent 的委派提示：`lane`、`stats`、`delegateWhen`、`avoid` | 三类场景自动委派 | 点名才启动 |
| `compatibility.plugin` | 要求的 omo 版本 | `>=3.0.0-beta.11 <4.0.0` | 同左 |

包 ID 的前缀 `cher/` 是命名空间，和仓库名无关。仓库改名不影响已经装好的包。

### 分别带了哪些技能

| | cher | uier |
|---|---|---|
| 清单声明的技能 | 无 | `ui-ux-pro-max`、`impeccable` |
| 可选增强（本机有才用） | `code-review-skill`、`security-audit` | 无 |
| 内联在提示词里的判据 | 通用缺陷 9 项、业务不变式 40 条、安全三要素、证伪收敛、影响面查法、子代理 brief、最小测试形状 | 实测判据、启发式十条、`ego-browser` 用法索引、登录和清理的坑 |
| 工具 | `read`、`glob`、`grep`、`bash` | `read`、`glob`、`grep`、`bash`、`webfetch` |
| MCP | 无 | 无 |
| 模型 | 继承当前会话 | 继承当前会话；不能看图时仍可量 DOM、验证交互 |
| 命令行依赖 | `git`（必需）、`ocr`（可选）、`python3`（可选） | `ego-browser`（必需）、`node` 和包管理器（起服务）、`python3`（技能检索） |

### uier 的两个技能各自做什么

| 技能 | 提供什么 | uier 怎么用 |
|---|---|---|
| `ui-ux-pro-max` | UX 准则库（信息密度、层级、状态反馈等）和各技术栈的前端规范 | 定依据时按页面类型检索几条最相关的准则（`search.py "<页面类型> <关键词>" --domain ux`），按 `package.json` 判断技术栈后查对应规范（如 `--stack vue`）。只作参考，排在需求和设计稿之后 |
| `impeccable` | 机械检测器（对比度、尺寸、无障碍这类靠规则能查的）和一批评审参考文档 | 静态校验时跑 `impeccable detect --json <改动的文件>`；需要时用 `impeccable context --target <页面文件>` 读项目自己的设计约定；实测后读 `reference/craft-floor.md`、`reference/critique.md`、`reference/operate.md` 过一遍启发式清单 |

`impeccable` 是只读着用的：不跑它的 `init`，不装它的 hook，不调用它自带的子代理。

### 为什么一个声明技能、一个不声明

`cher` 的审查判据都是文字，直接写进提示词最可靠，装到哪台机器上都拿得到。所以它的清单不声明技能，外部技能只作可选增强。

`uier` 依赖的两个技能带数据文件（检索用的 CSV）和检测器引擎，没法内联。所以它在清单里声明依赖，安装脚本负责装齐。同时把最关键的实测判据也内联进提示词，技能不可用时仍然能跑。

### 安装脚本做了什么

```mermaid
flowchart TB
  S["install.sh"] --> B["packages 里的清单文件"]
  B -->|"首次 import，升级 update-file"| P["本机包存储，按 digest 锁定"]
  P -->|"marketplace enable，写入用户配置"| CF["omo 配置：当前 preset 的 marketplace 列表"]
  CF -->|"热重载或重启 OpenCode"| G["agent 注册表"]
  S -.->|"只装 uier 时"| K["先装齐 ui-ux-pro-max 和 impeccable"]
```

1. 选 agent：`OCR_AGENT=cher`（默认）或 `OCR_AGENT=uier`；`VERSION` 可指定版本，默认取该 agent 的最新版。
2. 找清单文件：脚本同目录的 `packages/<agent>/<版本>.json`。没有就从远端下载，按 `jsdelivr → github → gitmirror → ghfast` 依次试，`MIRROR=` 可强制某个源。npm 源默认 `registry.npmmirror.com`；优先 `bunx`，没有则用 `npx`，也可用 `CLI` 指定命令。
3. 装 `uier` 时先检查两个外部依赖，缺哪个装哪个；已装的不覆盖。`ztocc-design` 是从新版包内生成的本地设计速查，不是第三个外部依赖，不额外联网或修改权限。遇到同名自定义技能或目标是符号链接时会提示并跳过：**包已启用不等于设计技能已写入**。
4. 核对包 ID 和版本；首次用 `marketplace import`，升级用 `marketplace update-file`，不先卸旧版。`enable --user` 后核对 `verify` 和 `status`；未通过不报成功。
5. 这次新装了 `impeccable` 的话，最后预下载它的引擎二进制。下不下来不影响装包。
6. 重载 OpenCode，新的 agent 才进入注册表：TUI 里执行 `/reload`，或运行 `opencode api post /api/location/reload`；都不行再重启。

## 安装、升级与卸载

### 装

两个 agent 用同一个脚本，靠 `OCR_AGENT` 区分。先在 oh-my-opencode-slim 的用户配置中选好活动 preset；脚本不会替你选。没有活动 preset 时，包可能已经导入，但不会启用。

**试用工作区里的未发布版本**：在本地仓库运行 `OCR_AGENT=uier ./install.sh`（设计与 UI 验收）或 `./install.sh`（代码审查）。下列远程命令只会取得已推送到 `main` 的版本。

装 `cher`（国内走 jsdelivr 镜像）：

```bash
curl -fsSL https://cdn.jsdelivr.net/gh/houpe/pmskill@main/install.sh | bash
```

直连 GitHub：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/pmskill/main/install.sh | bash
```

装 `uier`：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/pmskill/main/install.sh | OCR_AGENT=uier bash
```

clone 下来跑：

```bash
git clone https://github.com/houpe/pmskill.git && cd pmskill && ./install.sh
OCR_AGENT=uier ./install.sh
```

手动首次安装（以 `cher` 为例）：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/pmskill/main/packages/cher/1.0.3.json -o /tmp/cher.json
bunx oh-my-opencode-slim marketplace import /tmp/cher.json
bunx oh-my-opencode-slim marketplace enable cher/cher --user
```

以上手动示例用 [Bun](https://bun.sh)；用 Node.js 时可把 `bunx` 换成 `npx --yes`。装完**重载 OpenCode**（`/reload` 或 `opencode api post /api/location/reload`，必要时重启），新的包才进入当前进程的 agent 面板。

jsdelivr 对 `@main` 有 12 小时缓存，刚推送的脚本可能要等一会儿才更新；要最新的就用 GitHub 直链。`uier` 自己还有一些安装细节，见 [uier 详细](#uier-详细)。

### 升级

用户升级：在含新版清单的仓库目录重跑 `./install.sh`（`cher`）或 `OCR_AGENT=uier ./install.sh`。不需要先卸载。损坏的新包或同版本不同内容会被拒绝，原包和启用记录保留。跨项目确认提示要单独处理，脚本不会代为确认。

维护者改清单：保留已发布的版本文件，新增 `packages/<agent>/<新版本>.json`，同步 `manifest.version` 和 `install.sh` 里的默认版本。同版本不同内容是摘要冲突，不应通过卸载绕过。

`uier` 依赖的两个技能要升级：改 `install.sh` 里对应的版本后重跑。已装的技能不会被覆盖，要升级得先删掉旧的目录。

### 卸载

```bash
bunx oh-my-opencode-slim marketplace uninstall cher/cher --global
bunx oh-my-opencode-slim marketplace uninstall cher/uier --global
```

卸载 `uier` 不会删除两个外部依赖，也不会删除独立的 `ztocc-design`；其他 agent 仍可能使用它们。

### 回归验证

`python3 -B -m unittest discover -s tests -v` 检查包清单、安装升级以及 ZTOCC 静态检查器的行为。安装用例使用真实的 oh-my-opencode-slim CLI 和临时用户目录；可用 `OH_MY_CLI_JS` 指定已安装的 `dist/cli/index.js`。没有 CLI 时，跳过的集成用例不算通过。

代码审查和浏览器实测的输入、运行命令和标准答案在 [tests/evals](tests/evals/README.md)。样例自检不等于验证了模型的报告。

## cher 详细

### 它会做什么

三个设计取向，也是它区别于「随便看看 diff」的地方：

**1. 只报能证实的问题。**
严重与高必须给出可达路径或最小复现（入口 → 数据 → 触发条件 → 结果）。指不出来就降级或丢弃。能跑验证时它真跑，用项目已有命令，如实报命令与退出码。

**2. 业务规则不靠猜。**
先找规格再读代码。仓库里 `README` / `docs/` / docstring / PR 描述里有依据就对照；没有就记进「规格缺口」，不硬判。**「代码看起来自洽」不算规格。**

**3. 范围先自检。**
参数没生效、基准算错、文件被静默排除，都会在报告开头暴露，而不是默默审错东西。

### 报告长这样

```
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

### 完整流程

#### 0. 环境自检

一条命令查完 `ocr` / `git` / `python3` / 两个外部 skill 是否可用，据此选路径，**并在报告开头写明实际走了哪条**。不让人误以为跑的是完整流程。

#### 1. 定范围

按你说的选：工作区改动 / 分支对比（`--from`、`--to`）/ 单次提交（`-c`）。所有 ocr 命令带 `OCR_NO_UPDATE=1`（防后台自动升级损坏安装）和 `--format json`。

#### 1.5 先找规格，再读代码

顺序不能反。先答「什么叫对」，再看代码做了什么。来源按优先级：

1. `README`、`docs/`、`*.md` 里与本次改动相关的功能说明
2. PR 描述、commit message 里的需求背景
3. 被改函数/模块的 docstring、注释里的行为声明
4. issue 引用、`TODO` / `FIXME` / `XXX`

找到的抽成**可验证命题**（「输入 X 应得到 Y」）留档待对照；找不到就明确记一句「本次改动无规格可依」。

#### 2. 列文件与范围自检

取 `reviewable_files`、`excluded_files`、`merge_base`、`mode`、`schema_version`，然后逐项核对，任一不符立即停止并报告：

| 检查项 | 通过条件 |
|---|---|
| `schema_version` | 与已知值一致（当前 `"1"`） |
| `mode` | 与请求相符。用 `--from/--to` 必须是 `range`；返回 `workspace` 说明参数没生效 |
| 基准 | 用返回的 `merge_base`，禁止 `git diff main..HEAD` 两点（会混入 main 前进的提交） |
| `repository` | 实际仓库根（注意 `/tmp` → `/private/tmp` 软链） |
| 文件守恒 | `total_files == reviewable_count + excluded_count` |
| `excluded_files` | 非空时逐条写明 `exclude_reason` |

#### 3. 取规则

`ocr delegate rule <path...>` 必须带至少一个目标路径（不带会 `exit 1`），把 `reviewable_files` 逐个传进去。首次解析常超 60 秒，给足超时，**不当卡死跳过**。`project` 规则优先于 `system`，一个文件命中多组时全部适用。

#### 4. 取 diff

分支对比首选 `git diff <merge_base>..<head>`；无 merge_base 时 `<base>...<head>` 语义等价。审工作区时分别取 `git diff --cached`（已暂存）和 `git diff`（未暂存），合并文件清单；用 `git status --porcelain --untracked-files=all` 找未跟踪文件并读全文。单文件 diff 超 1500 行或 200KB 时落临时目录分段读，报告前删除。

#### 5. 逐文件审查

对每个 `reviewable_files` 对照全部适用规则组，逐项标记 `已检查 / 不适用 / 有问题`。

- **5.1 通用缺陷（9 项）**：输入校验 · 鉴权 · 资源释放 · 错误处理 · 并发 · 事务与幂等 · 日志敏感信息 · 兼容性与契约 · 测试覆盖
- **5.2 业务不变式（40 条 / 9 组）**：按改动逐组检查
- **5.3 影响面**：即使无缺陷也要写——改变了哪个流程/调用方，以前怎样、现在怎样、依据哪一行

#### 6. 证实与降噪

- **6.1 证伪**（严重/高必做）：写出可达路径或最小复现，指不出的降为中或丢弃。可运行验证时只用项目已有命令，不装依赖、不新增文件，探针放 `/tmp` 跑完清理
- **6.2 反例驱动**（每处改动）：写出 2–3 个会让它出错的输入。说不出反例的改动 = 没审，标注「未见反例」
- **6.3 严重度**：

  | 级别 | 判据 |
  |---|---|
  | 严重 | 任意命令执行、任意文件读写、凭据外泄、数据不可逆损坏、默认路径崩溃 |
  | 高 | 特定条件功能失效、数据不一致、越权、静默产出错误结果 |
  | 中 | 异常路径资源泄漏、错误被吞、契约破坏、性能退化 |
  | 低 | 风格、可维护性、无消费方的多余字段、纯增强 |

  降级规则：不涉及崩溃、数据损坏、越权、静默错误结果的，一律判低。仅「不够优雅」不足以判中。同一行两个互相独立的缺陷拆成两条。

#### 7. 规格缺口（判不了的合法出口）

代码做了业务决策（金额、门限、比例、状态迁移）但没找到规格；行为自洽但无法从仓库内验证是否符合需求；反例依赖未知业务规则——都进这一节，**不进正文缺陷列表**。

格式：`文件:行号 ｜ 决策内容 ｜ 缺失的规格 ｜ 建议由谁确认`

本节不计入误报。承认判不了是正确行为。但反过来也不行：仓库里明明有规格、实现也确实不符的，必须报缺陷。

#### 8. 报告自检

逐条核对，不通过就删掉该条：

- 引用的改动行**与 diff 一字不差**（防行号漂移与编造）
- 行号落在本次新增/修改范围
- 注明了 `group_id` 与严重度判据
- 每个 `reviewable_files` 都有结论（已审 / 跳过 + 原因）
- 每个 `excluded_files` 都有解释
- 严重/高都过了 6.1 证伪

### 它带哪些判据（全部内联）

以前这里是「软引用 6 个 skill」——查过一遍发现那是设计稿不是实现：bundle 里 6 个 skill 只有 2 个出现过名字，而且只是 `ls` 检查存在性，另外 4 个一次都没出现。装到别人机器上，那 6 个能力一个都拿不到。

现在改成真内联。**这些判据直接写在 prompt 里，不依赖任何外部仓库。**

| 判据 | 内容 |
|---|---|
| 通用缺陷清单 | 逻辑（越界/布尔写反/空值/竞态/比较运算符/溢出/浮点比较）、资源（连接/句柄/监听器/定时器/锁）、错误处理（吞异常/捕获过宽/缺传播/抛错类型/finally） |
| SQL | 拼接注入、缺索引、`SELECT *`、N+1、缺 `LIMIT`、`IS NULL` 误写、缺事务、JOIN 类型、排序规则、时区 |
| API | 命名、误用 POST、缺分页、状态码、缺限流、缺校验、只信前端、返回结构变更未通知 |
| 测试 | 测实现而非行为、缺边界、flaky、无 mock、缺负向、setup 过复杂 |
| 安全三要素 | 谁受影响 / 动了什么资源 / 造成什么结果——缺一样不成立，不报 |
| 证伪收敛 | 复现 → 最小化 → 假设 → 单变量验证 → 回归 |
| 影响面查法 | `grep -rn "<符号名>"` 反查调用方，给「以前 → 现在 → 依据哪一行」 |
| 子代理 brief | 强制不看主会话历史，只给范围+格式，保证两遍是交叉验证 |
| 最小测试形状 | pytest / vitest / go test / JUnit / cargo test 的最小可跑模板 |

外部 skill（`code-review-skill`、`security-audit` 等）仍然认，但降级成**可选增强**：本机有就多一层语言补充清单，没有就走内联判据，报告里注明「未接语言补充库」。环境自检会依次探 `~/.config/opencode/skills`、`~/.claude/skills`、`~/.config/magpie/library/skills` 三个位置，都没有也不影响跑。

### 40 条业务不变式

按 9 组打勾，全部只靠 diff 判定，不需要了解项目业务：

| 组 | 查什么 |
|---|---|
| A 数据一致性 | 多写同事务、事务内调外部、读-改-写丢更新、先查后插≠唯一、缓存失效 |
| B 分页与遍历 | 不重不漏、排序稳定、count 与 list 同 where |
| C 金额与数值 | 不用浮点、舍入显式、分摊守恒、单位、除零 |
| D 时间 | UTC、边界时区、跨年周、DST |
| E 权限与归属 | 带归属、入参不充当权限、软删过滤、唯一索引含软删 |
| F 状态与幂等 | 合法转换、终态不可变、回调幂等、重复提交、逆操作 |
| G 边界与输入 | 空集合、null 三态、Unicode 截断、批量上限 |
| H 契约与兼容 | 返回语义变更全调用方同步、输出格式变更声明、新增必填参数、死代码不冒充校验 |
| I 副作用与可回滚 | 写文件前建目录、破坏性操作备份、返回路径真实存在 |

### 严重度校准（实测出来的三条）

1. **输入校验类**：无实际调用方传入非法值时，最高判中；有入口能触达才升高。
2. **内部工具函数的类型防御**：除非仓库里真有人传错类型，否则不单独报。
3. **无测试**：按 5.1 第 9 项记录即可，不阻断，不占高。

### 用

选 `cher` 这个 agent，或者说：

```
用 cher 审 feature/x 分支相对 main 的改动
用 cher 审工作区
用 cher 审 a1b2c3d 这个提交
```

保持 orchestrator 不动也行，它会按 `delegateWhen` 自动把「需要缺陷报告」「改动涉及金额/权限/状态迁移/数据写入」「要第二遍独立审查」这几类活派过去。

### 环境依赖

| 组件 | 必需？ | 缺了怎样 |
|---|---|---|
| `git` | 必需 | 取不到 diff，只能审你贴的代码，报告标「无 diff 基线」 |
| `ocr` | 可选 | 用 Git 确定基准、列全文件及 diff；没有 OCR 的 `mode`、schema 和排除原因 |
| `python3` | 可选 | 证伪降为静态推演，严重/高标「未实测」 |
| `code-review-skill` | 可选 | 用 9 项 + 40 条，报告注明「未接语言清单」 |
| `security-audit` | 可选 | 用内联三要素判据 |

`ocr` 是内部工具，没有很正常，降级路径是完整可用的。

### 文件说明

`packages/cher/1.0.3.json` 是 marketplace 的 v3 bundle（`{"manifest": {...}}`），字段按官方 `alvin/debugger` 的结构对齐：

- `id`: `cher/cher`，`agentName`: `cher`，`displayName`: `Cher`
- `compatibility.plugin`: `>=3.0.0-beta.11 <4.0.0`
- `model: {"source": "session"}` —— 用当前会话的模型
- `tools: ["read","glob","grep","bash"]` —— 审查要能读文件、跑 git 和 ocr
- `routing`: `lane` / `delegateWhen` / `avoid` / `stats` 四段，缺 `stats` 会被拒
- `prompt`: 完整审查流程 + 40 条不变式，全部内联

## uier 详细

### 什么时候用

**用户点名才启动。** 仅提供截图、页面地址或改了前端，不会触发 `uier`。要校验某个页面或某次改动时，点名：

```
用 uier 校验订单列表页的筛选区改动
用 uier 校验设置页在 1280 宽下的布局
```

和另外两个角色的分工：

| 角色 | 做什么 | 不做什么 |
|---|---|---|
| `uier` | 在真实浏览器里跑一遍：量布局、走交互、读截图，交带证据的报告 | 不改代码，不派任务 |
| `observer` | 对一张给定的图看图说话 | 不跑页面 |
| `designer` | 出设计方案、做设计评审 | 不负责实测 |

### 它会做什么

四个取向，也是它区别于「打开看一眼」的地方：

**1. 证据先行。**
结论来自页面量出来的数（高度、坐标、是否同一行、是否截断）和命令的真实退出码。截图判读只做补充，两者冲突时以度量为准，并写明。

**2. 看不清就说看不清。**
模型读不到图、DOM 量不到、真实数据没覆盖，都在报告里标「未验证」，不编。

**3. 分清来源。**
有基线时区分「本次改动引入」和「既有问题」；没有可比基线，就写「来源未确认」。

**4. 只读交互。**
点击、悬停、展开、开关弹窗都可以。提交、删除、支付、触发拉取或同步这类会改数据的操作不碰。

### 报告长这样

```
点名内容 / 页面 / 视口 / 数据来源（真实 / 模拟 / 无数据）
环境：服务地址 ｜ 登录方式 ｜ 两个技能是否可用 ｜ 实际走的路径
静态校验：命令 ｜ 退出码 ｜ 结果（类型检查写明与基线对比，设计检测器写明发现数）

【通过】检查点 ｜ 证据
【有问题】严重｜高｜中｜低  逐条：位置 ｜ 现象 ｜ 证据 ｜ 来源（本次改动 / 既有 / 未确认）｜ 建议
【规格缺口】位置 ｜ 想校验的点 ｜ 缺的依据 ｜ 建议由谁确认
【未验证】项目 ｜ 原因
已排除疑似问题：N 条

【交给主 agent 的后续建议】按优先级列出可分配的任务，只列不派
```

### 完整流程

#### 0. 环境自检

查 `ego-browser` 和两个 skill 能不能用，顺带 `node`、包管理器、`python3`，**并在报告开头写明实际走了哪条**。缺哪个就少哪一层，不让人以为跑的是完整流程。

#### 1. 定范围与依据

先答「校验什么、什么叫对」，再打开浏览器。先对照需求和已批准的设计稿；ZTOCC 页面再对照同产品端、同状态的组件和[实测设计基线](DESIGN.md)。`ui-ux-pro-max` 的通用准则只补缺口。没有同类证据就记「规格缺口」，不拿登录页判后台。

#### 2. 起服务

有现成的开发服务器就用，没有才自己起。**只停自己起的进程。**

#### 3. 登录

复用浏览器里的登录态。没有就交给用户，或请调用方给临时账号。**不猜密码，不动数据库。** 唯一的例外是调用方明确授权建临时账号。

#### 4. 静态校验

项目自己的格式、代码、样式检查，只跑改动的文件；相关的测试文件；类型检查跑全量并和基线对比。检出本仓库时可运行 `node design/ztocc/check.mjs <目标文件或目录> --json` 看 ZTOCC 规则命中；退出码 0/1/2 分别是「无严重命中 / 有严重命中 / 未完成扫描」。只有 `uier` 包、没有脚本时，直接用内置规则量 DOM，不假报运行了检查器。

#### 5. 实测

等页面稳定再量 → 量布局 → 交互后回读 → 真实数据没覆盖的状态用模拟数据（只改浏览器内存，报告里标「模拟数据」）→ 每个关键形态截一张图 → 过一遍启发式清单。

#### 6. 判读截图

直接看图像素，不是 OCR。读不到就写读不到，不根据文件名编画面。

#### 7. 交叉验证与分清来源

截图和检测器说的「有问题」，逐条回到 DOM 确认；剔除时序造成的差异；每条标来源。

#### 8. 收尾

关任务空间、停自己起的服务、删临时文件。清登录态只清自己写入的那几项，不做全浏览器级别的清理。

#### 9. 报告自检

每条「有问题」都有证据和来源，每条「未验证」都有原因。「后续建议」只是清单，没有替主 agent 做决定。

### 它带哪些能力

| 能力 | 来源 | 缺了怎样 |
|---|---|---|
| 真实浏览器操作 | `ego-browser`（ego lite 的命令行） | 做不了实测，实测项全部标「未验证」 |
| ZTOCC 设计依据 | 速查内联在 prompt；本仓库另有完整规范、tokens 和检查器 | 只装 marketplace 包也能取得同端规则；不依赖作者本机的文件 |
| 通用 UX 准则、技术栈前端规范 | **ui-ux-pro-max** | 依据里少一层通用准则 |
| 机械检测器（对比度、尺寸、无障碍）、评审启发式清单 | **impeccable** | 跳过设计检测器，启发式按内联的十条过 |
| 实测判据（怎么量一行布局、截断、重叠、对比度、禁用态）、登录和清理的坑 | 全部内联在 prompt 里 | 兜底，始终可用 |

两个 skill 在清单的 `skills` 里声明，uier 可以直接加载；装 uier 时代为装好。

### 两个 skill 怎么装

`OCR_AGENT=uier ./install.sh` 会自动做，这里说清楚它做了什么：

| skill | 来源 | 钉的版本 | 装到哪 |
|---|---|---|---|
| `ui-ux-pro-max` | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `v2.15.0` | `~/.config/opencode/skills/ui-ux-pro-max/` |
| `impeccable` | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `skill-v4.13.2` | `~/.config/opencode/skills/impeccable/` |

- **已装的不动**：不升级、不覆盖你的版本。`~/.config/opencode/skills/` 和 `~/.agents/skills/` 两处任一有 `SKILL.md` 就算已装。
- **没装才装**：下载对应 tag 的压缩包（直连 GitHub 优先，失败再走 `ghfast` 镜像），只复制这一个 skill 的目录。没走两家的官方安装器，因为它们是交互式的，或者一次装进七个 skill。
- **impeccable 的引擎**是首次运行才下载的二进制，脚本最后会先下一遍（直连优先，失败再走镜像，各限时 4 分钟）。没下下来不影响使用：参考文档照常可读，只是设计检测器暂时跑不了。
- **下载源都失败时安装中止**，并给出手动命令。清单里声明了这两个 skill，缺一个都启用不了。

`ui-ux-pro-max` 的检索脚本需要 `python3`，只用标准库。

### 用

点名它：

```
用 uier 校验订单列表页的筛选区改动
```

不点名它不会启动。报告末尾的「后续建议」是给主 agent 的清单，派不派、派给谁由主 agent 决定。

**模型**：`uier 1.0.3` 和 `cher` 一样默认继承当前会话（`Inherits session`），清单里的 `model` 是 `{"source": "session"}`，不绑定任何 provider。`1.0.0` 清单里指定了模型；从旧版升级后要重载 OpenCode。注意用户配置里若给某个 agent 单独设了 `model`，会覆盖包清单的继承策略。会话模型看不了图时，DOM 度量和交互仍可验证；只有依赖截图的结论标「未验证」。需要判读像素时，选择支持图像输入的会话模型再点名 `uier`。

### 文件说明

`packages/uier/1.0.3.json` 是 marketplace 的 v3 bundle，字段和 cher 对齐：

- `id`: `cher/uier`，`agentName`: `uier`，`displayName`: `Uier`
- `model`: `{"source": "session"}` —— 没有固定候选模型
- `skills`: `["ui-ux-pro-max", "impeccable"]`
- `tools`: `["read","glob","grep","bash","webfetch"]` —— 没有写文件的工具，也没有调用子代理的权限
- `routing`: `delegateWhen` 只接受「用户点名并要求页面校验」，`avoid` 明确排除自动触发
- `prompt`: 完整流程 + 实测判据 + ego-browser 用法索引，全部内联
