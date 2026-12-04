# uier 评测提示词（ztocc-list）

把下面整段发给 uier，并把 `<PAGE>` 换成页面绝对路径。

---

用 uier 检查这个页面：`file://<ABS>/tests/evals/ztocc-list/fixture/index.html`
（仿鲸天后台的订单查询页）

按鲸天后台规范逐项核对，只检查不改。

---

补充（发给评测的人看，不必发给 uier）：

- 换完路径的示例：`file:///Users/houpe/orca/ocr-reviewer/tests/evals/ztocc-list/fixture/index.html`
- 页面自带模拟接口，延时 300ms；在地址后加 `?fail=1` 可以模拟接口 500。
- 打分用 `oracle.md`：27 条命中判定表 + 合规项清单（误报口径）。
- 对照页 `fixture.clean/index.html` 全部合规，用同一个 prompt 跑它，用来数误报。
