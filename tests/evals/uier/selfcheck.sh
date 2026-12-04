#!/usr/bin/env bash
# 在真实浏览器里校验 uier fixture 是否符合 oracle（不运行 uier，不评测模型）。
#
# 只加载本地 file:// 固定页，不发网络请求、不提交数据、不需要起服务。
# 退出码 0 = fixture 正确；非 0 = fixture 与 oracle 不符或运行异常。
#
# 用法：
#   bash selfcheck.sh
#
# 依赖：ego-browser（真实 Chrome 内核）。缺失时以退出码 2 报错，
# 不退化成 jsdom 之类的假浏览器。
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FIXTURE_PATH="$HERE/fixture/index.html"

if [ ! -f "$FIXTURE_PATH" ]; then
  echo "找不到 fixture：$FIXTURE_PATH" >&2
  exit 2
fi

if ! command -v ego-browser >/dev/null 2>&1; then
  echo "ego-browser 缺失：请安装后重跑（见 tests/evals/README.md）" >&2
  exit 2
fi

# 用 JSON 转义把路径安全地注入浏览器脚本，再用 pathToFileURL 生成 file URL。
FIXTURE_JSON="$(node -e 'process.stdout.write(JSON.stringify(process.argv[1]))' "$FIXTURE_PATH")"

echo "路径：ego-browser（真实 Chrome 内核）"
echo "页面：$FIXTURE_PATH"
echo "---"

ego-browser nodejs <<EOF
const { pathToFileURL } = await import("node:url");
const FIXTURE_PATH = $FIXTURE_JSON;
const FIXTURE_URL = pathToFileURL(FIXTURE_PATH).href;

const task = await taskSpace("uier-eval-selfcheck");
let exitCode = 0;
try {
  const page = task.page("p1");
  await page.goto(FIXTURE_URL);
  await page.waitForSelector("#toggle");

  const metric = (id) =>
    page.evaluate((elId) => {
      const el = document.getElementById(elId);
      return { scrollWidth: el.scrollWidth, clientWidth: el.clientWidth, text: el.textContent };
    }, id);

  const listTitle = await metric("list-title");
  const detailTitle = await metric("detail-title");
  const forms = await page.evaluate(() => document.forms.length);
  const snap = () =>
    page.evaluate(() => {
      const btn = document.getElementById("toggle");
      const panel = document.getElementById("panel");
      return {
        expanded: btn.getAttribute("aria-expanded"),
        hidden: panel.hidden,
        height: Math.round(panel.getBoundingClientRect().height),
        text: (document.getElementById("panel-text") || {}).textContent || "",
      };
    });

  const before = await snap();
  await page.click("#toggle");
  const afterOpen = await snap();
  await page.click("#toggle");
  const afterClose = await snap();

  console.log(JSON.stringify({ listTitle, detailTitle, forms, before, afterOpen, afterClose }, null, 2));

  const failures = [];
  if (forms !== 0) failures.push("页面不应包含表单（不提交数据）");
  if (!(listTitle.scrollWidth > listTitle.clientWidth)) failures.push("列表标题未产生溢出（scrollWidth 应大于 clientWidth）");
  if (!(detailTitle.scrollWidth === detailTitle.clientWidth)) failures.push("详情标题发生溢出（scrollWidth 应等于 clientWidth）");
  if (before.expanded !== "false" || before.hidden !== true || before.height !== 0) failures.push("初始应为收起态");
  if (afterOpen.expanded !== "true" || afterOpen.hidden !== false || afterOpen.height <= 0 || !afterOpen.text.includes("收货地址")) failures.push("展开后应可见且含详情文本");
  if (afterClose.expanded !== "false" || afterClose.hidden !== true || afterClose.height !== 0) failures.push("再次点击应收起");

  if (failures.length) {
    console.error("SELFCHECK FAIL:");
    for (const f of failures) console.error("  - " + f);
    exitCode = 1;
  }
} catch (err) {
  console.error("SELFCHECK ERROR: " + (err && err.stack ? err.stack : err));
  exitCode = 1;
} finally {
  try {
    await task.finish({ keep: [] });
  } catch (e) {
    console.error("task.finish 失败：" + e);
  }
}

if (exitCode === 0) console.log("---\nSELFCHECK PASS: 列表标题截断、详情标题完整、展开/关闭均符合 oracle");
process.exit(exitCode);
EOF
