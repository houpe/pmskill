# cher

只读代码审查 agent。给它一段改动（PR / 分支对比 / 单次提交 / 工作区），它交一份能直接贴进 PR 的中文分级缺陷报告。

**不改代码。** 除非你明确说「审查并修复」，那也只修严重与高。

装在 [oh-my-opencode-slim](https://github.com/alvinunreal/oh-my-opencode-slim) 里，agent 面板显示为 `cher`。

这个仓库里有两个 agent：**cher**（本页上半部分）和 **uier**（点名才启动的界面实测，见文末）。

---

## 它会做什么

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

---

## 完整流程

### 0. 环境自检

一条命令查完 `ocr` / `git` / `python3` / 两个外部 skill 是否可用，据此选路径，**并在报告开头写明实际走了哪条**。不让人误以为跑的是完整流程。

### 1. 定范围

按你说的选：工作区改动 / 分支对比（`--from`、`--to`）/ 单次提交（`-c`）。所有 ocr 命令带 `OCR_NO_UPDATE=1`（防后台自动升级损坏安装）和 `--format json`。

### 1.5 先找规格，再读代码

顺序不能反。先答「什么叫对」，再看代码做了什么。来源按优先级：

1. `README`、`docs/`、`*.md` 里与本次改动相关的功能说明
2. PR 描述、commit message 里的需求背景
3. 被改函数/模块的 docstring、注释里的行为声明
4. issue 引用、`TODO` / `FIXME` / `XXX`

找到的抽成**可验证命题**（「输入 X 应得到 Y」）留档待对照；找不到就明确记一句「本次改动无规格可依」。

### 2. 列文件与范围自检

取 `reviewable_files`、`excluded_files`、`merge_base`、`mode`、`schema_version`，然后逐项核对，任一不符立即停止并报告：

| 检查项 | 通过条件 |
|---|---|
| `schema_version` | 与已知值一致（当前 `"1"`） |
| `mode` | 与请求相符。用 `--from/--to` 必须是 `range`；返回 `workspace` 说明参数没生效 |
| 基准 | 用返回的 `merge_base`，禁止 `git diff main..HEAD` 两点（会混入 main 前进的提交） |
| `repository` | 实际仓库根（注意 `/tmp` → `/private/tmp` 软链） |
| 文件守恒 | `total_files == reviewable_count + excluded_count` |
| `excluded_files` | 非空时逐条写明 `exclude_reason` |

### 3. 取规则

`ocr delegate rule <path...>` 必须带至少一个目标路径（不带会 `exit 1`），把 `reviewable_files` 逐个传进去。首次解析常超 60 秒，给足超时，**不当卡死跳过**。`project` 规则优先于 `system`，一个文件命中多组时全部适用。

### 4. 取 diff

分支对比首选 `git diff <merge_base>..<head>`；无 merge_base 时 `<base>...<head>` 语义等价。未跟踪新文件直接读全文，整份算新增。单文件 diff 超 1500 行或 200KB 时落 `/tmp` 分段读，报告前删除。

### 5. 逐文件审查

对每个 `reviewable_files` 对照全部适用规则组，逐项标记 `已检查 / 不适用 / 有问题`。

- **5.1 通用缺陷（9 项）**：输入校验 · 鉴权 · 资源释放 · 错误处理 · 并发 · 事务与幂等 · 日志敏感信息 · 兼容性与契约 · 测试覆盖
- **5.2 业务不变式（42 条 / 9 组）**：不需要知道本项目业务，只靠 diff 就能判
- **5.3 影响面**：即使无缺陷也要写——改变了哪个流程/调用方，以前怎样、现在怎样、依据哪一行

### 6. 证实与降噪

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

### 7. 规格缺口（判不了的合法出口）

代码做了业务决策（金额、门限、比例、状态迁移）但没找到规格；行为自洽但无法从仓库内验证是否符合需求；反例依赖未知业务规则——都进这一节，**不进正文缺陷列表**。

格式：`文件:行号 ｜ 决策内容 ｜ 缺失的规格 ｜ 建议由谁确认`

本节不计入误报。承认判不了是正确行为。但反过来也不行：仓库里明明有规格、实现也确实不符的，必须报缺陷。

### 8. 报告自检

逐条核对，不通过就删掉该条：

- 引用的改动行**与 diff 一字不差**（防行号漂移与编造）
- 行号落在本次新增/修改范围
- 注明了 `group_id` 与严重度判据
- 每个 `reviewable_files` 都有结论（已审 / 跳过 + 原因）
- 每个 `excluded_files` 都有解释
- 严重/高都过了 6.1 证伪

---

## 它带哪些判据（全部内联）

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

## 42 条业务不变式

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

## 严重度校准（实测出来的三条）

1. **输入校验类**：无实际调用方传入非法值时，最高判中；有入口能触达才升高。
2. **内部工具函数的类型防御**：除非仓库里真有人传错类型，否则不单独报。
3. **无测试**：按 5.1 第 9 项记录即可，不阻断，不占高。

---

## 装

一行（国内走 jsdelivr 镜像）：

```bash
curl -fsSL https://cdn.jsdelivr.net/gh/houpe/ocr-reviewer@v1.0.2/install.sh | bash
```

直连 GitHub：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/ocr-reviewer/main/install.sh | bash
```

clone 下来跑：

```bash
git clone https://github.com/houpe/ocr-reviewer.git && cd ocr-reviewer && ./install.sh
```

手动三步：

```bash
curl -fsSL https://cdn.jsdelivr.net/gh/houpe/ocr-reviewer@v1.0.2/packages/cher/1.0.2.json -o /tmp/cher.json
bunx oh-my-opencode-slim marketplace import /tmp/cher.json
bunx oh-my-opencode-slim marketplace enable cher/cher --user
```

需要 [bun](https://bun.sh)。装完**重启 opencode**，agent 面板里出现 `cher`。

install.sh 按 `jsdelivr → github → gitmirror → ghfast` 顺序试下载源，npm 源默认 `registry.npmmirror.com`。强制某个源：`MIRROR=github ./install.sh`。

装 uier 是同一套命令，前面加 `OCR_AGENT=uier`（它会先把依赖的两个 skill 装好，详见文末）：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/ocr-reviewer/main/install.sh | OCR_AGENT=uier bash
```

这里用 GitHub 直链而不是 jsdelivr：`@main` 在 jsdelivr 上有 12 小时缓存，新推的脚本可能还取不到。

## 用

选 `cher` 这个 agent，或者说：

```
用 cher 审 feature/x 分支相对 main 的改动
用 cher 审工作区
用 cher 审 a1b2c3d 这个提交
```

保持 orchestrator 不动也行，它会按 `delegateWhen` 自动把「需要缺陷报告」「改动涉及金额/权限/状态迁移/数据写入」「要第二遍独立审查」这几类活派过去。

## 环境依赖

| 组件 | 必需？ | 缺了怎样 |
|---|---|---|
| `git` | 必需 | 取不到 diff，只能审你贴的代码，报告标「无 diff 基线」 |
| `ocr` | 可选 | 用 `git merge-base` + `git diff` 替代，范围自检少 `mode` 与文件守恒两项 |
| `python3` | 可选 | 证伪降为静态推演，严重/高标「未实测」 |
| `code-review-skill` | 可选 | 用 9 项 + 42 条，报告注明「未接语言清单」 |
| `security-audit` | 可选 | 用内联三要素判据 |

`ocr` 是内部工具，没有很正常，降级路径是完整可用的。

## 卸载

```bash
bunx oh-my-opencode-slim marketplace uninstall cher/cher --global
```

## 文件说明

`packages/cher/1.0.2.json` 是 marketplace 的 v3 bundle（`{"manifest": {...}}`），字段按官方 `alvin/debugger` 的结构对齐：

- `id`: `cher/cher`，`agentName`: `cher`，`displayName`: `Cher`
- `compatibility.plugin`: `>=3.0.0-beta.11 <4.0.0`
- `model: {"source": "session"}` —— 用当前会话的模型
- `tools: ["read","glob","grep","bash"]` —— 审查要能读文件、跑 git 和 ocr
- `routing`: `lane` / `delegateWhen` / `avoid` / `stats` 四段，缺 `stats` 会被拒
- `prompt`: 完整审查流程 + 42 条不变式，全部内联

## 升级

改某个 agent 的 `prompt` 或字段后，把它的 `version` 提一位（比如 cher `1.0.2` → `1.0.3`）：文件名同步改成新版本，`install.sh` 里该 agent 的默认版本一起改，重打 tag 并让 README 链接指向新 tag，重跑安装。

同版本号内容变了会被 digest 锁挡住（报 `already locked with a different identity or digest`），脚本里已先 uninstall 规避。

jsdelivr 对 `@main` 有 12 小时缓存，所以文档链接一律钉 tag。

uier 依赖的两个 skill 要升级：改 `install.sh` 里对应的 tag 后重跑。已装的 skill 不会被覆盖，要升级得先删掉旧的目录。

---

# uier

点名才启动的界面实测 agent。你说「用 uier 校验某页面」，它在真实浏览器里把页面跑一遍，交一份带证据的中文报告。

**只校验，不改代码。** 报告交回主 agent，后面的活（修不修、谁修、先修哪个）由主 agent 决定和分配。它不直接关联 fixer，也不调用任何子代理。

装在 [oh-my-opencode-slim](https://github.com/alvinunreal/oh-my-opencode-slim) 里，agent 面板显示为 `uier`。

---

## 什么时候用

**点名才启动。** 主 agent 不会在你改完前端后自动派它，它也不是交付流程里的例行步骤。要校验某个页面或某次改动时，点名：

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

## 它会做什么

四个取向，也是它区别于「打开看一眼」的地方：

**1. 证据先行。**
结论来自页面量出来的数（高度、坐标、是否同一行、是否截断）和命令的真实退出码。截图判读只做补充，两者冲突时以度量为准，并写明。

**2. 看不清就说看不清。**
模型读不到图、DOM 量不到、真实数据没覆盖，都在报告里标「未验证」，不编。

**3. 分清来源。**
每条问题标明是「本次改动引入」还是「既有问题」。既有的单独列，不混在一起。

**4. 只读交互。**
点击、悬停、展开、开关弹窗都可以。提交、删除、支付、触发拉取或同步这类会改数据的操作不碰。

### 报告长这样

```
点名内容 / 页面 / 视口 / 数据来源（真实 / 模拟 / 无数据）
环境：服务地址 ｜ 登录方式 ｜ 两个技能是否可用 ｜ 实际走的路径
静态校验：命令 ｜ 退出码 ｜ 结果（类型检查写明与基线对比，设计检测器写明发现数）

【通过】检查点 ｜ 证据
【有问题】严重｜高｜中｜低  逐条：位置 ｜ 现象 ｜ 证据 ｜ 来源（本次改动 / 既有）｜ 建议
【规格缺口】位置 ｜ 想校验的点 ｜ 缺的依据 ｜ 建议由谁确认
【未验证】项目 ｜ 原因
已排除疑似问题：N 条

【交给主 agent 的后续建议】按优先级列出可分配的任务，只列不派
```

---

## 完整流程

### 0. 环境自检

查 `ego-browser` 和两个 skill 能不能用，顺带 `node`、包管理器、`python3`，**并在报告开头写明实际走了哪条**。缺哪个就少哪一层，不让人以为跑的是完整流程。

### 1. 定范围与依据

先答「校验什么、什么叫对」，再打开浏览器。依据按优先级：需求或迭代方案 → 设计稿 → 仓库里的规格文档 → 组件注释里的行为声明。`ui-ux-pro-max` 检索出来的通用准则只垫底，和项目既有做法冲突时以项目为准。找不到依据就记「规格缺口」，不硬判。

### 2. 起服务

有现成的开发服务器就用，没有才自己起。**只停自己起的进程。**

### 3. 登录

复用浏览器里的登录态。没有就交给用户，或请调用方给临时账号。**不猜密码，不动数据库。** 唯一的例外是调用方明确授权建临时账号。

### 4. 静态校验

项目自己的格式、代码、样式检查，只跑改动的文件；相关的测试文件；类型检查跑全量并和基线对比；`impeccable detect` 跑设计检测器。

### 5. 实测

等页面稳定再量 → 量布局 → 交互后回读 → 真实数据没覆盖的状态用模拟数据（只改浏览器内存，报告里标「模拟数据」）→ 每个关键形态截一张图 → 过一遍启发式清单。

### 6. 判读截图

直接看图像素，不是 OCR。读不到就写读不到，不根据文件名编画面。

### 7. 交叉验证与分清来源

截图和检测器说的「有问题」，逐条回到 DOM 确认；剔除时序造成的差异；每条标来源。

### 8. 收尾

关任务空间、停自己起的服务、删临时文件。清登录态只清自己写入的那几项，不做全浏览器级别的清理。

### 9. 报告自检

每条「有问题」都有证据和来源，每条「未验证」都有原因。「后续建议」只是清单，没有替主 agent 做决定。

---

## 它带哪些能力

| 能力 | 来源 | 缺了怎样 |
|---|---|---|
| 真实浏览器操作 | `ego-browser`（ego lite 的命令行） | 做不了实测，实测项全部标「未验证」 |
| 通用 UX 准则、技术栈前端规范 | **ui-ux-pro-max** | 依据里少一层通用准则 |
| 机械检测器（对比度、尺寸、无障碍）、评审启发式清单 | **impeccable** | 跳过设计检测器，启发式按内联的十条过 |
| 实测判据（怎么量一行布局、截断、重叠、对比度、禁用态）、登录和清理的坑 | 全部内联在 prompt 里 | 兜底，始终可用 |

两个 skill 在清单的 `skills` 里声明，uier 可以直接加载；装 uier 时代为装好。

---

## 装

和 cher 同一套下载源，镜像优先：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/ocr-reviewer/main/install.sh | OCR_AGENT=uier bash
```

clone 下来跑：

```bash
git clone https://github.com/houpe/ocr-reviewer.git && cd ocr-reviewer && OCR_AGENT=uier ./install.sh
```

手动三步：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/ocr-reviewer/main/packages/uier/1.0.0.json -o /tmp/uier.json
bunx oh-my-opencode-slim marketplace import /tmp/uier.json
bunx oh-my-opencode-slim marketplace enable cher/uier --user
```

手动装之前先确认两个 skill 已经在位，否则启用会被依赖检查拦住。

装完**重启 opencode**，agent 面板里出现 `uier`。

**两个 skill 怎么装**（`OCR_AGENT=uier ./install.sh` 会自动做，这里说清楚它做了什么）：

| skill | 来源 | 钉的版本 | 装到哪 |
|---|---|---|---|
| `ui-ux-pro-max` | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `v2.15.0` | `~/.config/opencode/skills/ui-ux-pro-max/` |
| `impeccable` | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `skill-v4.13.2` | `~/.config/opencode/skills/impeccable/` |

- **已装的不动**：不升级、不覆盖你的版本。`~/.config/opencode/skills/` 和 `~/.agents/skills/` 两处任一有 `SKILL.md` 就算已装。
- **没装才装**：下载对应 tag 的压缩包（直连 GitHub 优先，失败再走 `ghfast` 镜像），只复制这一个 skill 的目录。没走两家的官方安装器，因为它们是交互式的，或者一次装进七个 skill。
- **impeccable 的引擎**是首次运行才下载的二进制，脚本最后会先下一遍（直连优先，失败再走镜像，各限时 4 分钟）。没下下来不影响使用：参考文档照常可读，只是设计检测器暂时跑不了。
- **下载源都失败时安装中止**，并给出手动命令。清单里声明了这两个 skill，缺一个都启用不了。

`ui-ux-pro-max` 的检索脚本需要 `python3`，只用标准库。

## 用

点名它：

```
用 uier 校验订单列表页的筛选区改动
```

不点名它不会启动。报告末尾的「后续建议」是给主 agent 的清单，派不派、派给谁由主 agent 决定。

**模型**：清单里固定为能直接收图的模型，候选按顺序回退。这是作者机器上的 provider 名，换机器要改，在 oh-my-opencode-slim 配置里用 `agents.uier.model` 覆盖。不要改回继承会话模型：主会话的模型收不到图片时，它就读不了截图。

## 卸载

```bash
bunx oh-my-opencode-slim marketplace uninstall cher/uier --global
```

两个 skill 不会跟着删，别的 agent 可能也在用。确实不要了再手动删 `~/.config/opencode/skills/ui-ux-pro-max` 和 `~/.config/opencode/skills/impeccable`。

## 文件说明

`packages/uier/1.0.0.json` 是 marketplace 的 v3 bundle，字段和 cher 对齐：

- `id`: `cher/uier`，`agentName`: `uier`，`displayName`: `Uier`
- `model`: `{"source": "explicit", "candidates": [...]}` —— 固定模型，候选按顺序回退
- `skills`: `["ui-ux-pro-max", "impeccable"]`
- `tools`: `["read","glob","grep","bash","webfetch"]` —— 没有写文件的工具，也没有调用子代理的权限
- `routing`: `delegateWhen` 第一条是「用户点名」，`avoid` 第一条是「没点名不要自动启动」
- `prompt`: 完整流程 + 实测判据 + ego-browser 用法索引，全部内联
