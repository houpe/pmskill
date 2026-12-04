# tests/evals — cher / uier 行为评测

两个最小、可重跑、有标准答案的行为样例。每个样例 = **fixture（可复现的输入）+ prompt（交给 agent 的话）+ oracle（人工判定的客观判据）**。

> 这里只做 fixture 和聚焦证据。**`selfcheck.sh` 验证的是 fixture 与 oracle 自洽，不运行 cher / uier，也不评测模型。**实际 agent 的输出由人（或父会话）跑 prompt 后对照 `oracle.md` 判定。

## 结构

```
tests/evals/
├── README.md                 # 本文件
├── cher/
│   ├── make_fixture.sh       # 造临时 Git 仓库，打印目录
│   ├── selfcheck.sh          # 证明边界错误/分层正确（不跑 cher）
│   ├── prompt.md             # 发给 cher 的提示词
│   └── oracle.md             # 判定 cher 报告的客观判据
└── uier/
    ├── fixture/index.html    # 纯本地固定页（无网络、无表单）
    ├── selfcheck.sh          # 真实浏览器量截断/对照/展开（不跑 uier）
    ├── prompt.md             # 发给 uier 的提示词
    └── oracle.md             # 判定 uier 报告的客观判据
```

## 最短运行方式

```bash
# cher：默认场景 + 可选规格缺口场景
bash tests/evals/cher/selfcheck.sh                  # 退出码 0
bash tests/evals/cher/selfcheck.sh --with-spec-gap  # 退出码 0

# uier：真实 Chrome 内核（ego-browser）
bash tests/evals/uier/selfcheck.sh                  # 退出码 0
```

两个脚本都是「通过打印 PASS、失败打印 FAIL 并以非 0 退出」。要留日志：

```bash
bash tests/evals/uier/selfcheck.sh 2>&1 | tee /tmp/uier-selfcheck.log
```

## 依赖

| 样例 | 需要 | 不需要 |
|---|---|---|
| cher | `git`、`node` | 网络、第三方包 |
| uier | `ego-browser`（真实 Chrome 内核） | 网络、第三方包、起服务 |

uier 用 `file://` 打开本地页，不需要起 HTTP 服务；`ego-browser` 缺失时脚本直接以退出码 2 报错，不会退化成 jsdom 之类的假浏览器。

## 清理

- cher 的 fixture 建在 `mktemp -d` 临时目录里，`selfcheck.sh` 退出时自动 `rm -rf`；手动 `make_fixture.sh` 得到目录后由调用方删除。
- uier 用 `file://`，无服务进程、无临时文件。
- 两者都**不触碰本仓库**：cher 的 `git commit` 只发生在临时目录里的 throwaway 仓库，不推送任何远端。

## 已知限制

- cher 的「已暂存」边界改动只有看 `git diff HEAD` / `--cached` 才看得到；只跑 `git diff` 会漏。若漏报，按 `cher/oracle.md` 第 1 条判失败。
- 两个样例各自只覆盖一个聚焦能力，不代表完整评测集。

## 2026-12-04 候选包盲测记录

分别给子会话候选包的角色说明和无答案样本，由父会话对照事先写好的 oracle 评分。没有替换当前用户安装；这不是对安装后实际推理选模的测试。

| 候选包 | 命中判据 | 限制 |
|---|---|---|
| `cher 1.0.3` | 7/7（含规格缺口）。审到暂存与未暂存共 3 个文件，报出 12 件本应免运却算出 8 元；未误报文案，积分倍率只列规格缺口。 | 第一次无权访问临时样本，未评分；换到工作区内的等价样本后重测。未验证真实支付。 |
| `uier 1.0.3` | 7 个适用项满足。列表标题 `511 > 220`，详情标题 `686 = 686`；点开能读到详情，再点收起。截图读不到时仍保留了 DOM 结论。 | 浏览器可用，未触发「无浏览器」判据。报告还将间距和默认光标列为低等级问题；有度量，但没有产品要求证明是缺陷，不计为本次验收不通过。 |

`cher 1.0.4` 新增 C6「重量字段不得用 int」；`cher 1.1.0` 增加 UI 逻辑审查；`uier 1.1.0` 增加设计/实现和组件配方。均未重跑盲测；上表记录仍对应 `cher 1.0.3` / `uier 1.0.3`。
