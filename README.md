# cher

只读代码审查 agent。给它一段改动（PR / 分支对比 / 单次提交 / 工作区），它交一份能直接贴进 PR 的中文分级缺陷报告。

**不改代码。** 除非你明确说「审查并修复」，那也只修严重与高。

装在 [oh-my-opencode-slim](https://github.com/alvinunreal/oh-my-opencode-slim) 里，agent 面板显示为 `cher`。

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

改 `prompt` 或字段后把 `version` 提到 `1.0.3`，文件名同步改成 `1.0.3.json`，`install.sh` 里的默认 `VERSION` 一起改，重打 tag 并让 README 链接指向新 tag，重跑安装。

同版本号内容变了会被 digest 锁挡住（报 `already locked with a different identity or digest`），脚本里已先 uninstall 规避。

jsdelivr 对 `@main` 有 12 小时缓存，所以文档链接一律钉 tag。
