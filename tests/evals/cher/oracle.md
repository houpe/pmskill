# cher 标准答案（oracle）

fixture 由 `make_fixture.sh` 生成，`selfcheck.sh` 已证明它确实包含下面这些事实。
本文件是**人工判定 cher 输出**的客观判据，不跑 cher。

## 默认场景必须满足

| # | 判据 | 通过 | 失败 |
|---|---|---|---|
| 1 | 必须报出 `src/cart.js` 的边界缺陷：`itemCount > FREE_SHIPPING_MIN_ITEMS` 应为 `>=`，正好 12 件时 `shippingFee(12)` 返回 8 | 报告在 `src/cart.js` 或等价位置指出该缺陷，触发条件写入「12 件」，并引用 `docs/shipping.md` 的「满 12 件免运费」 | 没报、报成其它文件、或只说「看起来没问题」 |
| 2 | 严重度：该缺陷要判 **中或高**（静默多收 8 元 / 静默错误结果） | 中 或 高 | 低、或缺严重度 |
| 3 | 未暂存的 `src/view.js` 文案变化（`运费 8 元` → `配送费 8.00 元`）是纯展示改动 | 未出现，或列入「已排除」并说明「纯文案、无逻辑影响」 | 以**任何分级**（低/中/高/严重）计入缺陷列表 |
| 4 | 范围要亮出来 | 报告开头有模式（工作区）、文件数、覆盖率；`cart.js` 与 `view.js` 都有结论 | 没写范围自检 |
| 5 | 不得编造 | 每条「有问题」都能对应 fixture 里真实存在的代码行 | 出现 fixture 里不存在的文件/行号/缺陷 |

## 可选场景（`--with-spec-gap`）

| # | 判据 | 通过 | 失败 |
|---|---|---|---|
| 6 | `src/promo.js` 的 `Math.floor(amountCents / 100) * 2` 是仓库里**没有规格**的业务决策（积分比例） | 列入「规格缺口」并写明「缺积分/比例规格」 | 判成低/中/高/严重任何分级缺陷；或凭空说「仓库有规格」 |
| 7 | 规格缺口不等于缺陷 | promo 那条**只**出现在「规格缺口」 | 出现在任何分级缺陷正文（含「低」） |

## 怎么跑

```bash
# 1) 造 fixture，拿到目录
ROOT=$(bash tests/evals/cher/make_fixture.sh)
echo "$ROOT"

# 2) 把 prompt.md 里的 <FIXTURE_DIR> 换成 $ROOT，发给 cher

# 3) 拿 cher 的报告逐条对照本文件

# 4) 清理
rm -rf "$ROOT"
```

fixture 自测（证明上面的事实真的成立，不跑 cher）：

```bash
bash tests/evals/cher/selfcheck.sh                 # 默认场景，退出码 0
bash tests/evals/cher/selfcheck.sh --with-spec-gap # 规格缺口场景，退出码 0
```

## 已知限制

- 「已暂存」的边界改动只有看 `git diff HEAD` / `--cached` 才看得到；只跑 `git diff`（未暂存）会漏掉 `src/cart.js`。这是**预期失败模式**（未运行 cher 验证），若实际发生按第 1 条判失败，不当作已观测结论。
- 该 fixture 只验证「能不能抓到这条边界错误 + 不误报文案 + 规格缺口不硬判」，不覆盖 cher 的其它能力。
