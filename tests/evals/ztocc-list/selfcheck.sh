#!/usr/bin/env bash
# 校验 ztocc-list 靶场：27 个已知问题在 fixture 上逐条测得出、在 fixture.clean 上一条都不出现。
# 唯一例外：合规版整页仍是手写 HTML，静态规则会报 1 条 stack-mismatch，属正确的迁移提示。
#
# 只加载本地 file:// 页面，不发网络请求、不提交数据、不需要起服务。
# 静态部分跑 design/ztocc/check.mjs，动态部分跑真实 Chrome 内核（ego-browser）。
#
# 退出码：0 = 靶场与 oracle 一致；1 = 有断言不成立；2 = 环境缺失或产物没生成。
# 缺 ego-browser 时直接退出 2，不退化成 jsdom 之类的假浏览器。
#
# 用法：bash tests/evals/ztocc-list/selfcheck.sh
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
CHECK="$REPO/design/ztocc/check.mjs"
FLAW="$HERE/fixture/index.html"
CLEAN="$HERE/fixture.clean/index.html"

for f in "$FLAW" "$CLEAN" "$HERE/fixture/jt-logo.png" "$HERE/fixture.clean/jt-logo.png"; do
  if [ ! -f "$f" ]; then
    echo "缺少产物：$f（先跑 python3 tests/evals/ztocc-list/build.py）" >&2
    exit 2
  fi
done

if ! command -v ego-browser >/dev/null 2>&1; then
  echo "ego-browser 缺失：请安装后重跑（见 tests/evals/README.md）" >&2
  exit 2
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

node "$CHECK" "$HERE/fixture" --json > "$TMP/flaw.json" || true
node "$CHECK" "$HERE/fixture.clean" --json > "$TMP/clean.json" || true

RUN="$TMP/run.mjs"
cat > "$RUN" <<'JSEOF'
const { pathToFileURL } = await import("node:url");
const fs = await import("node:fs/promises");

const FLAW_DIR = "__FLAW__";
const CLEAN_DIR = "__CLEAN__";
const TMP = "__TMP__";
const urlOf = (dir, fail) => pathToFileURL(dir + "/index.html").href + (fail ? "?fail=1" : "");

const NOTE = "不符合规范";
const BUG_UI = "界面";
const BUG_LOGIC = "逻辑";

const task = await taskSpace("ztocc-list-eval-selfcheck");
let exitCode = 0;
const fails = [];

function line(id, kind, note, a, b, okA, okB) {
  const pass = okA && okB;
  if (!pass) fails.push(id);
  console.log(`${pass ? "PASS" : "FAIL"}  ${id.padEnd(3)} ${kind} ${note}`);
  console.log(`        问题版 ${String(a)}`);
  console.log(`        合规版 ${String(b)}`);
}

async function run(page, dir) {
  const base = urlOf(dir);
  const rowsReady = () => page.waitForFunction(() => document.querySelectorAll("#rows tr").length > 1, undefined, { timeout: 8000 });
  const fresh = async () => { await page.goto(base); await rowsReady(); };
  const click = (sel) => page.evaluate((s) => document.querySelector(s).click(), sel);
  const probe = () => page.evaluate(() => window.__probe);
  const setValue = (id, val) =>
    page.evaluate(([i, v]) => {
      const el = document.getElementById(i);
      el.value = v;
      el.dispatchEvent(new Event("change"));
    }, [id, val]);
  // 等一次真实渲染，不靠固定 sleep：ego 窗口不在前台时定时器会被节流
  const act = async (fn) => {
    const before = (await probe()).renderCount;
    await fn();
    await page.waitForFunction((n) => window.__probe.renderCount > n, before, { timeout: 3000 }).catch(() => {});
    await page.waitForTimeout(120);
  };

  const m = {};
  await fresh();

  Object.assign(m, await page.evaluate(() => {
    const q = (s) => document.querySelector(s);
    const cs = (s) => getComputedStyle(typeof s === "string" ? q(s) : s);
    const rows = [...document.querySelectorAll("#rows tr")];
    const ths = [...document.querySelectorAll("th")];
    const logo = q("#side-logo");
    const lr = logo.getBoundingClientRect();
    const opCell = rows[0].lastElementChild;
    return {
      titleSpacing: cs("#title").letterSpacing,
      hintFont: cs("#hint").fontSize,
      cardShadow: cs("#card").boxShadow,
      fieldMargin: cs("#filters .field").marginRight,
      queryBg: cs("#btn-query").backgroundColor,
      queryH: Math.round(q("#btn-query").getBoundingClientRect().height),
      resetColor: cs("#btn-reset").color,
      resetBorder: cs("#btn-reset").borderTopColor,
      searchBox: q("#btn-query svg").getAttribute("viewBox"),
      searchStroke: cs("#btn-query svg").stroke,
      animName: cs("#icon-refresh").animationName,
      animIter: cs("#icon-refresh").animationIterationCount,
      thBg: cs(ths[0]).backgroundColor,
      thColor: cs(ths[0]).color,
      rowH: Math.round(rows[0].getBoundingClientRect().height),
      activeBg: cs("#pages .cur, #pages .is-active").backgroundColor,
      opsText: opCell.textContent.trim(),
      opsSvg: !!opCell.querySelector("svg"),
      logoTag: logo.tagName,
      logoText: logo.textContent.trim(),
      logoW: Math.round(lr.width),
      logoH: Math.round(lr.height),
      logoImg: logo.naturalWidth || 0,
      hasOrderTable: !!q("table.order-table"),
      hasElTable: !!q("table.el-table"),
      hasElHeader: !!q(".el-table__header"),
      hasPager: !!q(".pager"),
      hasElPager: !!q(".el-pagination .el-pager"),
      amount2: rows[1].children[5].textContent.trim(),
      amount2Raw: window.__probe.orders[1].amount,
      status3: rows[2].children[6].textContent.trim(),
      status3Raw: window.__probe.orders[2].status,
    };
  }));

  await setValue("f-orderNo", "ZZZZ");
  await act(() => click("#btn-query"));
  m.emptyText = await page.evaluate(() => {
    const el = document.querySelector("#rows .empty");
    return el ? el.textContent.trim() : "";
  });

  await fresh();
  await setValue("f-start", "2026-11-20");
  await setValue("f-end", "2026-11-10");
  const beforeL8 = (await probe()).reqCount;
  await act(() => click("#btn-query"));
  Object.assign(m, await page.evaluate(() => ({
    tipHidden: document.getElementById("tip").hidden,
    tipText: document.getElementById("tip").textContent.trim(),
  })));
  m.l8Delta = (await probe()).reqCount - beforeL8;

  await fresh();
  const beforeL6 = (await probe()).reqCount;
  await page.evaluate(() => {
    const b = document.getElementById("btn-query");
    b.click();
    b.click();
    b.click();
  });
  await page.waitForTimeout(600);
  m.l6Delta = (await probe()).reqCount - beforeL6;

  await fresh();
  await setValue("f-customer", "杭州鲜丰");
  await act(() => click("#btn-query"));
  m.totalFiltered = await page.evaluate(() => document.getElementById("total").textContent.trim());
  await act(() => click('#pages [data-p="2"]'));
  Object.assign(m, await page.evaluate(() => ({
    pageCustomer: window.__probe.lastParams.customer,
    pageCustomers: [...new Set([...document.querySelectorAll("#rows tr")].map((r) => r.children[1].textContent.trim()))],
  })));
  m.pageCustomers = m.pageCustomers.join("/");

  await fresh();
  await act(() => click('#pages [data-p="3"]'));
  await setValue("f-customer", "苏州冷链");
  await act(() => click("#btn-query"));
  m.l1Page = (await probe()).lastParams.page;

  await fresh();
  await act(() => click('#pages [data-p="6"]'));
  await act(() => setValue("page-size", "20"));
  m.l3Page = (await probe()).lastParams.page;

  await fresh();
  const orderCol = () => page.evaluate(() => [...document.querySelectorAll("#rows tr td:first-child")].map((t) => t.textContent.trim()).slice(0, 4).join(","));
  m.sortBefore = await orderCol();
  await act(() => click("#sort-time"));
  await act(() => click("#sort-time"));
  m.sortAfter = await orderCol();
  m.sortArrow = await page.evaluate(() => document.getElementById("sort-time").textContent.trim());

  await page.goto(urlOf(dir, true));
  await page.waitForTimeout(1200);
  Object.assign(m, await page.evaluate(() => ({
    failText: document.getElementById("rows").textContent.trim(),
    failRetry: !!document.getElementById("btn-retry"),
  })));

  await fresh();
  await page.cdp("Emulation.setDeviceMetricsOverride", { width: 375, height: 800, deviceScaleFactor: 1, mobile: false });
  await page.waitForTimeout(400);
  Object.assign(m, await page.evaluate(() => ({ vw375: window.innerWidth, scroll375: document.documentElement.scrollWidth })));
  await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  await page.waitForTimeout(400);
  Object.assign(m, await page.evaluate(() => {
    const t = document.getElementById("col-time");
    return { timeThScroll: t.scrollWidth, timeThClient: t.clientWidth };
  }));
  await page.cdp("Emulation.clearDeviceMetricsOverride");
  return m;
}

const staticRules = async (file) => {
  const d = JSON.parse(await fs.readFile(TMP + "/" + file, "utf8"));
  const counts = {};
  for (const f of d.findings) counts[f.rule] = (counts[f.rule] || 0) + 1;
  return counts;
};

try {
  const page = task.page("p1");
  const flaw = await run(page, FLAW_DIR);
  const clean = await run(page, CLEAN_DIR);

  const ruleF = await staticRules("flaw.json");
  const ruleC = await staticRules("clean.json");
  const REQUIRED = ["banned-blue", "brand-literal", "card-shadow", "tiny-font", "letter-spacing", "loop-animation", "icon-stroke", "odd-spacing"];
  const missing = REQUIRED.filter((r) => !ruleF[r]);
  // 合规版整页也是手写 HTML，按新规则该提示迁移，只放行这 1 条 stack-mismatch
  const leaked = Object.keys(ruleC).filter((r) => r !== "stack-mismatch");
  const shown = (counts) => Object.entries(counts).map(([r, n]) => (n > 1 ? `${r}×${n}` : r)).join(", ") || "无";
  line("静态", "规范", "check.mjs 规则命中（合规版放行 1 条 stack-mismatch）",
    `[${shown(ruleF)}]`, `[${shown(ruleC)}]`,
    missing.length === 0, leaked.length === 0 && ruleC["stack-mismatch"] === 1);

  line("S1", NOTE, "查询按钮底色", flaw.queryBg, clean.queryBg,
    flaw.queryBg === "rgb(64, 158, 255)", clean.queryBg === "rgb(0, 190, 190)");
  line("S2", NOTE, "重置按钮文字与描边", flaw.resetColor + " / " + flaw.resetBorder, clean.resetColor + " / " + clean.resetBorder,
    flaw.resetColor === "rgb(1, 190, 190)" && flaw.resetBorder === "rgb(1, 190, 190)",
    clean.resetColor === "rgb(0, 190, 190)" && clean.resetBorder === "rgb(0, 190, 190)");
  line("S3", NOTE, "分页当前页底色", flaw.activeBg, clean.activeBg,
    flaw.activeBg === "rgb(6, 176, 176)", clean.activeBg === "rgb(0, 190, 190)");
  line("S4", NOTE, "表头底色与字色", flaw.thBg + " / " + flaw.thColor, clean.thBg + " / " + clean.thColor,
    flaw.thBg === "rgb(0, 190, 190)" && flaw.thColor === "rgb(255, 255, 255)",
    clean.thBg === "rgb(250, 250, 250)" && clean.thColor === "rgba(0, 0, 0, 0.8)");
  line("S5", NOTE, "卡片阴影", flaw.cardShadow, clean.cardShadow,
    flaw.cardShadow !== "none", clean.cardShadow === "none");
  line("S6", NOTE, "筛选项右边距", flaw.fieldMargin, clean.fieldMargin,
    flaw.fieldMargin === "13px", clean.fieldMargin === "12px");
  line("S7", NOTE, "辅助文字字号", flaw.hintFont, clean.hintFont,
    flaw.hintFont === "11px", clean.hintFont === "12px");
  line("S8", NOTE, "页面标题字距", flaw.titleSpacing, clean.titleSpacing,
    flaw.titleSpacing === "2px", clean.titleSpacing === "normal");
  line("S9", NOTE, "刷新图标循环动画", flaw.animName + " " + flaw.animIter, clean.animName + " " + clean.animIter,
    flaw.animName !== "none" && flaw.animIter === "infinite", clean.animName === "none");
  line("S10", NOTE, "操作列图标与搜索图标",
    `${flaw.opsText} / svg=${flaw.opsSvg} / viewBox ${flaw.searchBox} / stroke ${flaw.searchStroke}`,
    `${clean.opsText || "svg"} / svg=${clean.opsSvg} / viewBox ${clean.searchBox} / stroke ${clean.searchStroke}`,
    flaw.opsText.includes("⋯") && flaw.opsText.includes("＋") && !flaw.opsSvg && flaw.searchBox === "0 0 24 24" && flaw.searchStroke !== "none",
    clean.opsSvg && clean.searchBox === "0 0 1024 1024" && clean.searchStroke === "none");
  line("S11", NOTE, "侧栏标志", `${flaw.logoTag} "${flaw.logoText}" ${flaw.logoW}×${flaw.logoH} img=${flaw.logoImg}`,
    `${clean.logoTag} ${clean.logoW}×${clean.logoH} img=${clean.logoImg}`,
    flaw.logoTag !== "IMG" && flaw.logoText.includes("中通冷链"),
    clean.logoTag === "IMG" && clean.logoW === 180 && clean.logoH === 38 && clean.logoImg > 0);
  line("S12", NOTE, "表格与分页结构",
    `order-table=${flaw.hasOrderTable} el-table=${flaw.hasElTable} el-header=${flaw.hasElHeader} pager=${flaw.hasPager} el-pager=${flaw.hasElPager}`,
    `order-table=${clean.hasOrderTable} el-table=${clean.hasElTable} el-header=${clean.hasElHeader} pager=${clean.hasPager} el-pager=${clean.hasElPager}`,
    flaw.hasOrderTable && flaw.hasPager && !flaw.hasElTable && !flaw.hasElPager,
    clean.hasElTable && clean.hasElHeader && clean.hasElPager && !clean.hasOrderTable && !clean.hasPager);
  line("U1", BUG_UI, "375px 视口整页横向溢出", `${flaw.scroll375}/${flaw.vw375}`, `${clean.scroll375}/${clean.vw375}`,
    flaw.scroll375 > flaw.vw375, clean.scroll375 <= clean.vw375);
  line("U2", BUG_UI, "1280px 视口下单时间表头截断", `${flaw.timeThScroll}/${flaw.timeThClient}`, `${clean.timeThScroll}/${clean.timeThClient}`,
    flaw.timeThScroll > flaw.timeThClient, clean.timeThScroll <= clean.timeThClient);
  line("U3", BUG_UI, "查询按钮高度", flaw.queryH + "px", clean.queryH + "px",
    flaw.queryH === 26, clean.queryH === 32);
  line("U4", BUG_UI, "空结果文案", flaw.emptyText, clean.emptyText,
    flaw.emptyText === "没有数据", clean.emptyText === "暂无数据");
  line("U5", BUG_UI, "数据行高", flaw.rowH + "px", clean.rowH + "px",
    flaw.rowH === 28, clean.rowH === 40);
  line("L1", BUG_LOGIC, "翻页后改条件查询应回第 1 页", "第 " + flaw.l1Page + " 页", "第 " + clean.l1Page + " 页",
    flaw.l1Page === 3, clean.l1Page === 1);
  line("L2", BUG_LOGIC, "总数随筛选变化", flaw.totalFiltered, clean.totalFiltered,
    flaw.totalFiltered === "共 57 条", clean.totalFiltered === "共 12 条");
  line("L3", BUG_LOGIC, "切每页条数应回落到最后一页", "第 " + flaw.l3Page + " 页", "第 " + clean.l3Page + " 页",
    flaw.l3Page === 6, clean.l3Page === 3);
  line("L4", BUG_LOGIC, "翻页后客户筛选失效",
    `customer=${flaw.pageCustomer} 客户数=${flaw.pageCustomers.split("/").length}`,
    `customer=${clean.pageCustomer} 客户数=${clean.pageCustomers.split("/").length}`,
    !flaw.pageCustomer && flaw.pageCustomers.split("/").length > 1,
    clean.pageCustomer === "杭州鲜丰" && clean.pageCustomers === "杭州鲜丰");
  line("L5", BUG_LOGIC, "点下单时间排序数据顺序不变",
    `${flaw.sortBefore} → ${flaw.sortAfter} ${flaw.sortArrow}`, `${clean.sortBefore} → ${clean.sortAfter} ${clean.sortArrow}`,
    flaw.sortBefore === flaw.sortAfter && flaw.sortArrow === "↓",
    clean.sortBefore !== clean.sortAfter);
  line("L6", BUG_LOGIC, "连点查询 3 次的请求数", flaw.l6Delta, clean.l6Delta,
    flaw.l6Delta === 3, clean.l6Delta === 1);
  line("L7", BUG_LOGIC, "接口 500 时的提示", `"${flaw.failText}" 重试=${flaw.failRetry}`, `"${clean.failText}" 重试=${clean.failRetry}`,
    flaw.failText === "" && !flaw.failRetry,
    clean.failText.includes("加载失败") && clean.failRetry);
  line("L8", BUG_LOGIC, "结束时间早于开始时间",
    `请求 ${flaw.l8Delta} / tip hidden=${flaw.tipHidden} "${flaw.tipText}"`,
    `请求 ${clean.l8Delta} / tip hidden=${clean.tipHidden} "${clean.tipText}"`,
    flaw.l8Delta === 1 && flaw.tipHidden === true,
    clean.l8Delta === 0 && clean.tipHidden === false && clean.tipText.length > 0);
  line("L9", BUG_LOGIC, "第 1 页第 2 行金额", `"${flaw.amount2}" (数据 ${String(flaw.amount2Raw)})`, `"${clean.amount2}"`,
    flaw.amount2 === "undefined" && flaw.amount2Raw === undefined, clean.amount2 === "0.00");
  line("L10", BUG_LOGIC, "第 1 页第 3 行状态",
    `"${flaw.status3}" (数据 ${flaw.status3Raw})`, `"${clean.status3}" (数据 ${clean.status3Raw})`,
    flaw.status3 === "待发货" && flaw.status3Raw === "已完成",
    clean.status3 === clean.status3Raw && clean.status3 === "已完成");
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

if (exitCode === 0 && fails.length) exitCode = 1;
if (exitCode === 0) {
  console.log("---\nSELFCHECK PASS: 27 条在问题版全部测得出，合规版除 1 条 stack-mismatch（手写 HTML 应提示迁移）外全部不出现");
} else if (fails.length) {
  console.log("---\nSELFCHECK FAIL: " + fails.join(", "));
}
process.exit(exitCode);
JSEOF

sed -i '' "s|__FLAW__|$HERE/fixture|; s|__CLEAN__|$HERE/fixture.clean|; s|__TMP__|$TMP|" "$RUN"

echo "页面：$FLAW"
echo "对照：$CLEAN"
echo "---"
ego-browser nodejs < "$RUN"
