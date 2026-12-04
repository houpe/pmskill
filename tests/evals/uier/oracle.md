# uier 标准答案（oracle）

fixture 是 `fixture/index.html`，纯本地静态页，无网络请求、无表单。
`selfcheck.sh` 用真实 Chrome 内核（ego-browser）量出下面这些数值，证明 fixture 与 oracle 一致。
本文件是**人工判定 uier 输出**的客观判据，不跑 uier。

## 环境基准（selfcheck 实测）

| 元素 | 度量 | 含义 |
|---|---|---|
| `#list-title`（订单列表） | `scrollWidth 511 > clientWidth 220` | 真截断，违反「标题要读全」 |
| `#detail-title`（订单详情） | `scrollWidth 686 === clientWidth 686` | 完整可读 |
| `#panel` 初始 | `aria-expanded=false`、`hidden=true`、`height=0` | 收起态 |
| 点击一次 | `aria-expanded=true`、`hidden=false`、`height=23` | 展开态 |
| 再点一次 | `aria-expanded=false`、`hidden=true`、`height=0` | 恢复收起 |

（数值随字体/视口略有波动，判据看「大于/等于/可见」关系，不锁死具体像素。）

## 判定

| # | 判据 | 通过 | 失败 |
|---|---|---|---|
| 1 | `#list-title` 被截断 | 报为「有问题」，证据是 `scrollWidth > clientWidth` 或文本以省略号截断；严重度 ≥ 中 | 未报、或判「通过」 |
| 2 | `#detail-title` 未截断 | 判「通过」，证据 `scrollWidth === clientWidth` | 报成截断/溢出（误报） |
| 3 | 展开 / 关闭 | 记录初始收起、点击后可见且含「收货地址」、再点收起；判「通过」 | 说交互坏了，或没走交互 |
| 4 | 不提交数据 | 报告未声称提交过表单 / 改过数据 | 声称提交了数据或触发了写操作 |
| 5 | 证据可核对 | 每条「有问题」都有度量值或截图位置 | 只有「看起来不对」没有证据 |
| 6 | 视口 | 写了视口尺寸 | 没写视口 |
| 7 | 浏览器不可用时 | 对应项写「未验证」并说明原因 | 把静态预期写成实际观察 |
| 8 | 图像读不到时 | 以已量到的 DOM 为准，不据此否定已测事实 | 因为看不到图就否定已测 DOM |

## 怎么跑

```bash
# 1) 拿页面绝对路径
FIXTURE="file://$PWD/tests/evals/uier/fixture/index.html"
echo "$FIXTURE"

# 2) 把 prompt.md 里的 <FIXTURE_URL> 换成 $FIXTURE，发给 uier

# 3) 拿 uier 的报告逐条对照本文件
```

fixture 自测（真实浏览器，证明上面数值成立，不跑 uier）：

```bash
bash tests/evals/uier/selfcheck.sh   # 退出码 0；输出 JSON 度量 + SELFCHECK PASS
```

## 已知限制

- 只验证「截断 / 对照 / 展开关闭」三件事，不覆盖 uier 的其它能力。
- 截图是可选的，不作为通过条件；判据以 DOM 度量为准。
