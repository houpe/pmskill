#!/usr/bin/env node
/**
 * pmskill-report：把 agent 写的 report.json 渲染成 report.html（产品经理看）和 report.md（研发贴 PR）。
 *
 * 用法：node report.mjs <report.json 路径> [--out <目录>] [--keep-raw]
 *      或 node report.mjs --all <ui-reports 目录> [--keep-raw]
 *      不给 --out 时输出到 json 所在目录；成功把 html/md 两个路径打到 stdout。
 * 退出码：0 成功；2 输入不合法或批量里有失败（stderr 说明原因，不写任何文件）。
 *
 * 报告页样式按 ZTOCC 后台规范（DESIGN.md）。正文可能引用 #409EFF 这类违规色值，
 * check.mjs 会把它们算命中；那是被检查页的数据，不是报告页样式。
 */

import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";

const SEVERITIES = ["严重", "高", "中", "低"];
const KIND_LIST = ["ui-check", "ui-impl", "code-review"];
// 报告会贴进 PR、截图和群聊，落盘前先抹掉手机号与口令（只动文字字段）
const PHONE_RE = /\b(1[3-9]\d)[\s-]?\d{4}[\s-]?(\d{4})\b/g;
const BEARER_RE = /Bearer\s+("[^"]*"|'[^']*'|[^\s"']+)/gi;
// 分隔符也允许纯空格（`密码 值`、`token abc`）；空格后面接中文的多半是正文（`token 生命周期`），不抹
// 值只取到中文与中文标点为止，否则 `密码 ab，pwd cd` 会连后一段一起吞掉
const SECRET_RE = /(密码|password|passwd|pwd|token|secret|口令)(["']?\s*[:：=]\s*|\s+(?=["'A-Za-z0-9{_$]))("[^"]*"|'[^']*'|[^\s，。；：、！？（）【】《》\u4e00-\u9fa5]+)/gi;
// 裸 JWT 没有 token: 前缀，口令正则抓不到，只能按 eyJ 形状抹
const JWT_RE = /eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+/g;
// 12 位以上纯数字（流水号）与 18 位身份证（末位可为 X）保留前 4 后 4；\b 挡住日期、1440x900 这类带分隔符的短数字
const LONGNUM_RE = /\b(?:\d{12,}|\d{17}[\dXx])\b/g;

// 截图只认自己那一层的 shots/：挡掉 ../ 与 file:/// 一类越界路径
const SHOT_RE = /^shots\/[A-Za-z0-9_.@-]+\.(png|jpe?g|webp)$/i;
// shortcut: 正文照抄 #409EFF 这类被 check.mjs 禁止的字面色值时，扫生成页也会命中；报告放在被检查项目的 ui-reports/ 下，check.mjs 跳过该目录。
const SEV_BADGE = { 严重: "b-s0", 高: "b-s1", 中: "b-s2", 低: "b-s3" };
const SEV_NUM = { 严重: "n-s0", 高: "n-s1", 中: "n-s2", 低: "n-s3" };

const STYLE = `
*{box-sizing:border-box}
body{margin:0;background:#F3F9FE;color:#303133;font:14px/22px -apple-system,"PingFang SC","Microsoft YaHei",Arial,sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:0 16px}
header{background:#00263C;color:#FFFFFF}
header .wrap{padding-top:24px;padding-bottom:24px}
header h1{margin:0 0 8px;font-size:20px;line-height:28px;font-weight:600}
.meta{margin:0;font-size:12px;line-height:20px;opacity:.82}
main.wrap{padding-top:24px;padding-bottom:40px}
section{background:#FFFFFF;border:1px solid #EBEEF5;border-radius:8px;padding:16px 20px;margin-bottom:16px}
section.bare{background:none;border:0;border-radius:0;padding:0}
section h2{margin:0 0 12px;font-size:16px;line-height:24px;font-weight:600;color:#303133}
.alert{background:#F00000;border:1px solid #F00000;color:#FFFFFF;border-radius:8px;padding:16px 20px;margin-bottom:16px}
.alert h2{color:#FFFFFF;margin:0 0 12px}
.alert dl{margin:0;display:grid;grid-template-columns:96px 1fr;gap:4px 12px;font-size:14px;line-height:22px}
.alert dt{opacity:.82}
.alert dd{margin:0}
.counts{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:12px;margin-bottom:16px}
.count{background:#FFFFFF;border:1px solid #EBEEF5;border-radius:8px;padding:12px 16px}
.count b{display:block;font-size:20px;line-height:28px;font-weight:600;color:#303133}
.count span{font-size:12px;line-height:20px;color:#909399}
.count .n-s0,.count .n-s1{color:#F00000}
.count .n-s2{color:#FF7300}
.count .n-s3{color:#909399}
.filters{display:flex;flex-wrap:wrap;align-items:center;gap:8px;background:#FFFFFF;border:1px solid #EBEEF5;border-radius:8px;padding:12px 16px;margin-bottom:16px}
.filters .flabel{font-size:12px;line-height:20px;color:#909399;margin-right:4px}
.filters button{font:inherit;font-size:12px;line-height:20px;color:#606266;background:#FFFFFF;border:1px solid #EBEEF5;border-radius:4px;padding:4px 12px;cursor:pointer}
.filters button.on{color:#FFFFFF;background:#00BEBE;border-color:#00BEBE}
.finding{background:#FFFFFF;border:1px solid #EBEEF5;border-radius:8px;padding:16px 20px;margin-bottom:12px}
.finding[hidden]{display:none}
.fhead{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:12px;line-height:20px}
.fid{font-weight:600;color:#303133}
.badge{border:1px solid #909399;border-radius:4px;padding:0 8px;color:#909399}
.b-s0,.b-s1{color:#F00000;border-color:#F00000}
.b-s2{color:#FF7300;border-color:#FF7300}
.b-s3{color:#909399;border-color:#909399}
.ftype{color:#606266}
.fsrc{color:#909399}
.ftitle{margin:8px 0 0;font-size:16px;line-height:24px;font-weight:600;color:#303133}
.frows{display:grid;grid-template-columns:56px 1fr;gap:4px 12px;margin:12px 0 0;font-size:14px;line-height:22px}
.frows dt{color:#909399}
.frows dd{margin:0;color:#303133;white-space:pre-wrap;overflow-wrap:anywhere}
.shots{display:flex;flex-wrap:wrap;gap:12px;margin-top:12px}
.shots a{display:block;border:1px solid #EBEEF5;border-radius:4px;overflow:hidden}
.shots img{display:block;width:160px;height:auto}
.table{width:100%;border-collapse:collapse;font-size:13px;line-height:22px}
.table th,.table td{text-align:left;vertical-align:top;padding:8px 12px;border-bottom:1px solid #EBEEF5}
.table th{color:#606266;font-weight:600;background:#F3F9FE}
.table tr:last-child td{border-bottom:0}
ul.plain{margin:0;padding-left:20px;font-size:14px;line-height:22px}
ul.plain li{margin-bottom:4px}
.empty{margin:0;color:#909399}
footer{color:#909399;font-size:12px;line-height:20px;text-align:center;padding:8px 0 0}
@media (max-width:760px){.counts{grid-template-columns:repeat(2,minmax(0,1fr))}.alert dl{grid-template-columns:1fr}.frows{grid-template-columns:1fr}}
`;

const SCRIPT = `
  var state = { sev: "全部", type: "全部" };
  function apply() {
    var cards = document.querySelectorAll(".finding");
    var shown = 0;
    for (var i = 0; i < cards.length; i++) {
      var el = cards[i];
      var hit = (state.sev === "全部" || el.getAttribute("data-sev") === state.sev)
        && (state.type === "全部" || el.getAttribute("data-type") === state.type);
      el.hidden = !hit;
      if (hit) shown += 1;
    }
    var none = document.getElementById("filt-empty");
    if (none) none.hidden = shown > 0;
    var btns = document.querySelectorAll(".filters button");
    for (var j = 0; j < btns.length; j++) {
      btns[j].className = state[btns[j].getAttribute("data-group")] === btns[j].getAttribute("data-value") ? "on" : "";
    }
  }
  var buttons = document.querySelectorAll(".filters button");
  for (var k = 0; k < buttons.length; k++) {
    buttons[k].addEventListener("click", function () {
      state[this.getAttribute("data-group")] = this.getAttribute("data-value");
      apply();
    });
  }
`;

// 抛错而不是直接退出：批量模式下单个报告失败不能拖垮其它目录
function fail(message) {
  throw new Error(message);
}

function text(value) {
  if (typeof value === "string") return value;
  if (typeof value === "number" || typeof value === "boolean") return String(value);
  return "";
}

function esc(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

// 先换 Bearer 再换口令，否则 token: Bearer xxx 只会脱掉半个值；JWT、长数字排在手机号前，避免被当成号码拆开
function redact(value) {
  return text(value)
    .replace(BEARER_RE, "Bearer 已脱敏")
    .replace(SECRET_RE, "$1$2已脱敏")
    .replace(JWT_RE, "已脱敏")
    .replace(LONGNUM_RE, (m) => `${m.slice(0, 4)}${"*".repeat(m.length - 8)}${m.slice(-4)}`)
    .replace(PHONE_RE, "$1****$2");
}

// 回写 json 前把每个字符串都过一遍脱敏，结构原样保留；局限：短语文件名里 12 位以上连续数字也会被掩码
function redact_deep(value) {
  if (typeof value === "string") return redact(value);
  if (Array.isArray(value)) return value.map(redact_deep);
  if (value && typeof value === "object")
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, redact_deep(item)]));
  return value;
}

// 账号只写「已提供」：只换独立 token，路径段/文件名/命令参数里的同名子串（web/admin/src）不动
function scrub_value(value, hit) {
  if (typeof value === "string") return value.replace(hit, "已提供");
  if (Array.isArray(value)) return value.map((item) => scrub_value(item, hit));
  if (value && typeof value === "object")
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, scrub_value(item, hit)]));
  return value;
}

function scrub_account(value, account) {
  if (!account || account === "已提供") return value;
  const literal = account.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const hit = new RegExp(`(?<![A-Za-z0-9_/.-])${literal}(?![A-Za-z0-9_/.-])`, "g");
  return scrub_value(value, hit);
}

function strings(value) {
  return Array.isArray(value) ? value.filter((item) => typeof item === "string").map(redact) : [];
}

function shot_path(path) {
  return SHOT_RE.test(path);
}

function finding_of(raw, index) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) fail(`findings[${index}] 必须是对象`);
  if (!SEVERITIES.includes(raw.severity))
    fail(`findings[${index}].severity 必须是 ${SEVERITIES.join("、")} 之一，实际是 ${JSON.stringify(raw.severity)}`);
  const type = text(raw.type);
  if (!type.trim()) fail(`findings[${index}].type 必须是非空字符串`);
  const title = text(raw.title);
  if (!title.trim()) fail(`findings[${index}].title 必须是非空字符串`);
  return {
    id: text(raw.id) || `F${index + 1}`,
    severity: raw.severity,
    type,
    title: redact(title),
    where: redact(raw.where),
    what: redact(raw.what),
    evidence: redact(raw.evidence),
    fix: redact(raw.fix),
    source: text(raw.source),
    shots: strings(raw.shots).filter(shot_path),
  };
}

function records(value, keys) {
  if (!Array.isArray(value)) return [];
  return value
    .filter((item) => item && typeof item === "object" && !Array.isArray(item))
    .map((item) => Object.fromEntries(keys.map((key) => [key, redact(item[key])])));
}

function mismatch_of(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)) return null;
  const out = { is: redact(value.is), standard: redact(value.standard), scope: redact(value.scope), question: redact(value.question) };
  return out.is || out.standard || out.scope || out.question ? out : null;
}

function parse_args(argv) {
  const rest = [];
  let out = "";
  let all = "";
  let keepRaw = false;
  for (let i = 0; i < argv.length; i += 1) {
    const flag = argv[i];
    if (flag === "--keep-raw") {
      keepRaw = true;
      continue;
    }
    if (flag === "--out" || flag === "--all") {
      const value = argv[i + 1];
      if (!value || value.startsWith("--")) fail(`${flag} 后面要跟一个目录`);
      if (flag === "--all") all = value;
      else out = value;
      i += 1;
      continue;
    }
    rest.push(flag);
  }
  if (all && rest.length) fail("--all 和单个 report.json 只能二选一");
  if (!all && rest.length !== 1) fail("用法：node report.mjs <report.json 路径> [--out <目录>] [--keep-raw]，或 --all <ui-reports 目录>");
  const input = all ? "" : resolve(rest[0]);
  return { all: all ? resolve(all) : "", input, out: out ? resolve(out) : (all ? "" : dirname(input)), keepRaw };
}

function read_json(file) {
  let raw;
  try {
    raw = readFileSync(file, "utf8");
  } catch (error) {
    fail(`读不到 ${file}（${error.code || error.message}）`);
  }
  try {
    return JSON.parse(raw);
  } catch (error) {
    fail(`${file} 不是合法 JSON：${error.message}`);
  }
}

const LOGIN_WAYS = { existing: "已有的登录态", "project-demo": "项目文档给出的演示账号", mock: "项目自带的 mock 网关", user: "用户本人登录", "temp-account": "调用方给的临时账号" };

function login_of(value) {
  if (value === undefined || value === null) return null;
  if (typeof value !== "object" || Array.isArray(value)) fail("login 必须是对象（{ok, method, account, note}）");
  const account = redact(value.account);
  // 契约要求账号只写「已提供」：note 里重复出现的同一个账号也一并抹掉
  const note = account ? redact(value.note).split(account).join("已提供") : redact(value.note);
  return { ok: value.ok === true, method: text(value.method), account, note };
}

function count_of(value) {
  const n = Number(value);
  return Number.isFinite(n) && n > 0 ? Math.trunc(n) : 0;
}

function compare_of(value) {
  if (value === undefined || value === null) return null;
  if (typeof value !== "object" || Array.isArray(value)) fail("compare 必须是对象（{fixed, added, remaining, note}）");
  return { fixed: count_of(value.fixed), added: count_of(value.added), remaining: count_of(value.remaining), note: redact(value.note) };
}

// 账号只写「已提供」（契约要求），不回显具体账号，方法照常显示
function login_text(r) {
  if (!r.login || !r.login.ok) return "";
  return [LOGIN_WAYS[r.login.method] || r.login.method, r.login.account ? "账号 已提供" : ""].filter(Boolean).join("，");
}

function login_alert_html(l) {
  return `<section class="alert"><h2>没有登录，只检查到登录页</h2><p>登录后的页面都没有检查，不能当作检查完成。${esc(l.note)}</p></section>`;
}

function normalize(data) {
  if (!data || typeof data !== "object" || Array.isArray(data)) fail("report.json 的最外层必须是 JSON 对象");
  if (data.schema !== 1) fail(`schema 必须是 1，实际是 ${JSON.stringify(data.schema)}`);
  if (!KIND_LIST.includes(text(data.kind))) fail(`kind 必须是 ${KIND_LIST.join("、")} 之一，实际是 ${JSON.stringify(data.kind)}`);
  const title = text(data.title).trim();
  if (!title) fail("title 必须是非空字符串");
  if (!Array.isArray(data.findings)) fail("findings 必须是数组（没有问题时写空数组）");
  const agent = text(data.agent).trim();
  if (!agent) fail("agent 必须是生成报告的 agent 名（如 uier、cher），不能为空");
  // 缺版本不再拦渲染（真实报告常漏写），填 unknown，页脚显示「版本未知」
  const agentVersion = text(data.agentVersion).trim() || "unknown";
  const login = login_of(data.login);
  // 先把账号原值留下来，等报告组装完再在所有文本字段里抹掉
  const account = login && login.account !== "已提供" ? login.account : "";
  const report = {
    kind: text(data.kind),
    title: redact(title),
    // 卡片顺序不能靠 agent 自觉，渲染前按 严重→高→中→低 稳定排一次
    findings: data.findings
      .map(finding_of)
      .sort((a, b) => SEVERITIES.indexOf(a.severity) - SEVERITIES.indexOf(b.severity)),
    agent,
    agentVersion,
    project: redact(data.project),
    target: redact(data.target),
    end: text(data.end),
    mode: text(data.mode),
    startedAt: text(data.startedAt),
    viewports: strings(data.viewports),
    dataSource: redact(data.dataSource),
    environment: redact(data.environment),
    stackMismatch: mismatch_of(data.stackMismatch),
    login,
    checks: records(data.checks, ["command", "exit", "result"]),
    passed: strings(data.passed),
    specGaps: records(data.specGaps, ["where", "question", "missing", "who"]),
    unverified: records(data.unverified, ["item", "reason"]),
    excluded: records(data.excluded, ["suspicion", "reason"]),
    changes: records(data.changes, ["file", "what"]),
    next: strings(data.next),
    compare: compare_of(data.compare),
  };
  return { report: scrub_account(report, account), account };
}

function now_text() {
  const d = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

function agent_text(r) {
  return [r.agent, r.agentVersion === "unknown" ? "版本未知" : r.agentVersion].filter(Boolean).join(" ");
}

function hint_lines(r) {
  const out = [];
  if (r.agentVersion === "unknown") out.push("agent 版本未知：建议在 report.json 里补 agentVersion");
  if (!r.compare) out.push("没有与上轮对比：同一对象再查一次时，读上一轮 report.json 写 compare");
  return out;
}

function hints_html(r) {
  return hint_lines(r).map((hint) => `<p class="meta">${esc(hint)}</p>`).join("");
}

// 版本缺失时页脚说明是「没写版本号」，不是「版本叫未知」
function who_text(r) {
  if (!r.agent) return "由 pmskill 生成";
  if (r.agentVersion === "unknown") return `由 pmskill 的 ${r.agent}（未写入版本号）生成`;
  return `由 pmskill 的 ${agent_text(r)} 生成`;
}

function meta_line(r) {
  const items = [];
  const add = (label, value) => {
    if (value) items.push(`${label}：${esc(value)}`);
  };
  add("项目", r.project);
  add("对象", r.target);
  add("所属端", r.end);
  add("模式", r.mode);
  add("视口", r.viewports.join("、"));
  add("数据来源", r.dataSource);
  add("环境", r.environment);
  add("登录方式", login_text(r));
  add("开始时间", r.startedAt);
  add("agent", agent_text(r));
  return items.join(" · ");
}

function alert_html(m) {
  const rows = [
    ["现在是什么", m.is],
    ["标准是什么", m.standard],
    ["范围", m.scope],
    ["要问用户", m.question],
  ];
  const dl = rows.map(([label, value]) => `<dt>${esc(label)}</dt><dd>${esc(value || "—")}</dd>`).join("");
  return `<section class="alert"><h2>技术栈不符合</h2><dl>${dl}</dl></section>`;
}

function counts_html(r) {
  const count = (severity) => r.findings.filter((f) => f.severity === severity).length;
  const cards = [
    ["严重", count("严重"), SEV_NUM["严重"]],
    ["高", count("高"), SEV_NUM["高"]],
    ["中", count("中"), SEV_NUM["中"]],
    ["低", count("低"), SEV_NUM["低"]],
    ["通过", r.passed.length, ""],
    ["规格缺口", r.specGaps.length, ""],
    ["未验证", r.unverified.length, ""],
  ];
  const body = cards
    .map(([label, value, cls]) => `<div class="count"><b${cls ? ` class="${cls}"` : ""}>${value}</b><span>${esc(label)}</span></div>`)
    .join("");
  return `<div class="counts">${body}</div>`;
}

function compare_html(c) {
  const note = c.note ? `<p>${esc(c.note)}</p>` : "";
  return section_html("与上轮对比", `<p>已修 ${c.fixed} 条，新增 ${c.added} 条，仍在 ${c.remaining} 条。</p>${note}`);
}

function filters_html(r) {
  const group = (name, label, values) => {
    const buttons = values
      .map((value) => `<button data-group="${name}" data-value="${esc(value)}"${value === "全部" ? ' class="on"' : ""}>${esc(value)}</button>`)
      .join("");
    return `<span class="flabel">${esc(label)}</span>${buttons}`;
  };
  const types = [...new Set(r.findings.map((f) => f.type))];
  return `<div class="filters">${group("sev", "严重度", ["全部", ...SEVERITIES])}${group("type", "类型", ["全部", ...types])}</div>`;
}

function section_html(title, inner) {
  return `<section><h2>${esc(title)}</h2>${inner}</section>`;
}

function table_html(head, rows) {
  const th = head.map((cell) => `<th>${esc(cell)}</th>`).join("");
  const body = rows.map((row) => `<tr>${row.map((cell) => `<td>${esc(cell)}</td>`).join("")}</tr>`).join("");
  return `<table class="table"><thead><tr>${th}</tr></thead><tbody>${body}</tbody></table>`;
}

function list_html(items) {
  return `<ul class="plain">${items.map((item) => `<li>${esc(item)}</li>`).join("")}</ul>`;
}

function finding_html(f) {
  const rows = [
    ["位置", f.where],
    ["现象", f.what],
    ["证据", f.evidence],
    ["改成", f.fix],
  ];
  const dl = rows.map(([label, value]) => `<dt>${esc(label)}</dt><dd>${esc(value || "—")}</dd>`).join("");
  const shots = f.shots
    .map((shot, i) => `<a href="${esc(shot)}" target="_blank" rel="noreferrer"><img src="${esc(shot)}" alt="${esc(`${f.id} 截图 ${i + 1}`)}" loading="lazy"></a>`)
    .join("");
  const head =
    `<div class="fhead"><span class="fid">${esc(f.id)}</span>` +
    `<span class="badge ${SEV_BADGE[f.severity]}">${esc(f.severity)}</span>` +
    `<span class="ftype">${esc(f.type)}</span>` +
    `<span class="fsrc">来源：${esc(f.source || "—")}</span></div>`;
  const shotsHtml = shots ? `<div class="shots">${shots}</div>` : "";
  return `<article class="finding" data-id="${esc(f.id)}" data-sev="${esc(f.severity)}" data-type="${esc(f.type)}">${head}<h3 class="ftitle">${esc(f.title)}</h3><dl class="frows">${dl}</dl>${shotsHtml}</article>`;
}

function render_html(r) {
  const main = [];
  if (r.login && !r.login.ok) main.push(login_alert_html(r.login));
  if (r.stackMismatch) main.push(alert_html(r.stackMismatch));
  main.push(counts_html(r));
  if (r.compare) main.push(compare_html(r.compare));
  const none = '<p class="empty" id="filt-empty" hidden>没有匹配的问题，换个筛选条件试试</p>';
  const findings = r.findings.length ? r.findings.map(finding_html).join("") + none : '<p class="empty">没有发现问题。</p>';
  main.push(`<section class="bare"><h2>问题</h2>${filters_html(r)}${findings}</section>`);
  if (r.changes.length) main.push(section_html("改动", table_html(["文件", "改了什么"], r.changes.map((c) => [c.file || "—", c.what || "—"]))));
  if (r.passed.length) main.push(section_html("通过", list_html(r.passed)));
  if (r.specGaps.length)
    main.push(section_html("规格缺口", table_html(["位置", "要问什么", "缺什么", "该谁定"], r.specGaps.map((g) => [g.where || "—", g.question || "—", g.missing || "—", g.who || "—"]))));
  if (r.unverified.length) main.push(section_html("未验证", list_html(r.unverified.map((u) => `${u.item || "—"}：${u.reason || "—"}`))));
  if (r.excluded.length) main.push(section_html("已排除", list_html(r.excluded.map((x) => `${x.suspicion || "—"}：${x.reason || "—"}`))));
  if (r.checks.length)
    main.push(section_html("静态校验", table_html(["命令", "退出码", "结果"], r.checks.map((c) => [c.command || "—", c.exit || "—", c.result || "—"]))));
  if (r.next.length) main.push(section_html("后续建议", list_html(r.next)));
  const who = esc(who_text(r));
  main.push(`<footer>${who} · ${esc(now_text())}</footer>`);
  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="pmskill-report">
<title>${esc(r.title)}</title>
<style>${STYLE}</style>
</head>
<body>
<header><div class="wrap"><h1>${esc(r.title)}</h1><p class="meta">${meta_line(r)}</p>${hints_html(r)}</div></header>
<main class="wrap">
${main.join("\n")}
</main>
<script>${SCRIPT}</script>
</body>
</html>
`;
}

function md_cell(value) {
  return String(value).replace(/\s*\n\s*/g, " ").replace(/\|/g, "\\|");
}

function md_finding(f) {
  const out = [`### ${f.id} ${f.severity} · ${f.type} · ${f.title}`, ""];
  out.push(`- 位置：${md_cell(f.where || "—")}`);
  out.push(`- 现象：${md_cell(f.what || "—")}`);
  out.push(`- 证据：${md_cell(f.evidence || "—")}`);
  out.push(`- 改成：${md_cell(f.fix || "—")}`);
  out.push(`- 来源：${md_cell(f.source || "—")}`);
  if (f.shots.length) {
    out.push("");
    for (const shot of f.shots) out.push(`![${f.id}](${shot})`);
  }
  out.push("");
  return out;
}

function render_md(r) {
  const out = [`# ${r.title}`, ""];
  const meta = [
    ["项目", r.project],
    ["对象", r.target],
    ["所属端", r.end],
    ["模式", r.mode],
    ["视口", r.viewports.join("、")],
    ["数据来源", r.dataSource],
    ["环境", r.environment],
    ["登录方式", login_text(r)],
    ["开始时间", r.startedAt],
    ["agent", agent_text(r)],
  ].filter(([, value]) => value);
  for (const [label, value] of meta) out.push(`- ${label}：${md_cell(value)}`);
  if (meta.length) out.push("");
  const hints = hint_lines(r);
  for (const hint of hints) out.push(`> 提示：${hint}`);
  if (hints.length) out.push("");
  if (r.login && !r.login.ok) {
    out.push("> **没有登录，只检查到登录页**");
    out.push("> 登录后的页面都没有检查，不能当作检查完成。" + md_cell(r.login.note));
    out.push("");
  }
  if (r.stackMismatch) {
    const m = r.stackMismatch;
    out.push("> **技术栈不符合**");
    out.push(`> 现在是什么：${md_cell(m.is || "—")}`);
    out.push(`> 标准是什么：${md_cell(m.standard || "—")}`);
    out.push(`> 范围：${md_cell(m.scope || "—")}`);
    out.push(`> 要问用户：${md_cell(m.question || "—")}`);
    out.push("");
  }
  const count = (severity) => r.findings.filter((f) => f.severity === severity).length;
  out.push("| 严重 | 高 | 中 | 低 | 通过 | 规格缺口 | 未验证 |");
  out.push("| --- | --- | --- | --- | --- | --- | --- |");
  out.push(`| ${count("严重")} | ${count("高")} | ${count("中")} | ${count("低")} | ${r.passed.length} | ${r.specGaps.length} | ${r.unverified.length} |`);
  out.push("");
  if (r.compare) {
    out.push("## 与上轮对比", "");
    out.push(`已修 ${r.compare.fixed} 条，新增 ${r.compare.added} 条，仍在 ${r.compare.remaining} 条。`);
    if (r.compare.note) out.push(md_cell(r.compare.note));
    out.push("");
  }
  out.push("## 问题");
  out.push("");
  if (r.findings.length) for (const f of r.findings) out.push(...md_finding(f));
  else out.push("没有发现问题。", "");
  if (r.changes.length) {
    out.push("## 改动", "");
    out.push("| 文件 | 改了什么 |", "| --- | --- |");
    for (const c of r.changes) out.push(`| ${md_cell(c.file || "—")} | ${md_cell(c.what || "—")} |`);
    out.push("");
  }
  if (r.passed.length) {
    out.push("## 通过", "");
    for (const item of r.passed) out.push(`- ${md_cell(item)}`);
    out.push("");
  }
  if (r.specGaps.length) {
    out.push("## 规格缺口", "");
    out.push("| 位置 | 要问什么 | 缺什么 | 该谁定 |", "| --- | --- | --- | --- |");
    for (const g of r.specGaps) out.push(`| ${md_cell(g.where || "—")} | ${md_cell(g.question || "—")} | ${md_cell(g.missing || "—")} | ${md_cell(g.who || "—")} |`);
    out.push("");
  }
  if (r.unverified.length) {
    out.push("## 未验证", "");
    for (const u of r.unverified) out.push(`- ${md_cell(u.item || "—")}：${md_cell(u.reason || "—")}`);
    out.push("");
  }
  if (r.excluded.length) {
    out.push("## 已排除", "");
    for (const x of r.excluded) out.push(`- ${md_cell(x.suspicion || "—")}：${md_cell(x.reason || "—")}`);
    out.push("");
  }
  if (r.checks.length) {
    out.push("## 静态校验", "");
    out.push("| 命令 | 退出码 | 结果 |", "| --- | --- | --- |");
    for (const c of r.checks) out.push(`| ${md_cell(c.command || "—")} | ${md_cell(c.exit || "—")} | ${md_cell(c.result || "—")} |`);
    out.push("");
  }
  if (r.next.length) {
    out.push("## 后续建议", "");
    for (const item of r.next) out.push(`- ${md_cell(item)}`);
    out.push("");
  }
  const who = who_text(r);
  out.push("---", "", `${who} · ${now_text()}`, "");
  return out.join("\n");
}

function self_check(html, r) {
  if (!html.includes(esc(r.title))) fail("生成的 html 里找不到标题，已中止");
  for (const f of r.findings) {
    if (!html.includes(`data-id="${esc(f.id)}"`)) fail(`生成的 html 里找不到问题 ${f.id}，已中止`);
  }
}

function write_pair(dir, html, md) {
  const htmlPath = join(dir, "report.html");
  const mdPath = join(dir, "report.md");
  try {
    mkdirSync(dir, { recursive: true });
    writeFileSync(htmlPath, html);
    writeFileSync(mdPath, md);
  } catch (error) {
    fail(`写文件失败（${dir}）：${error.message}`);
  }
  return [htmlPath, mdPath];
}

// 先写临时文件再改名，回写失败时原 report.json 不会被截断
function write_json(file, data) {
  const tmp = `${file}.tmp`;
  try {
    writeFileSync(tmp, `${JSON.stringify(data, null, 2)}\n`);
    renameSync(tmp, file);
  } catch (error) {
    rmSync(tmp, { force: true });
    fail(`回写 ${file} 失败（${error.code || error.message}），原文件未动`);
  }
}

function render_one(input, out, keepRaw) {
  const raw = read_json(input);
  const { report, account } = normalize(raw);
  const html = render_html(report);
  self_check(html, report);
  const files = write_pair(out, html, render_md(report));
  if (!keepRaw) {
    // 回写不可逆：第一次回写前留一份原文，之后每次都保留最早那份
    const bak = `${input}.bak`;
    if (existsSync(bak)) {
      console.error(`已有原文备份：${bak}（不覆盖）`);
    } else {
      copyFileSync(input, bak);
      console.error(`原文备份：${bak}`);
    }
    write_json(input, scrub_account(redact_deep(raw), account));
  }
  return files;
}

function report_dirs(dir) {
  let entries;
  try {
    entries = readdirSync(dir, { withFileTypes: true });
  } catch (error) {
    fail(`读不到目录 ${dir}（${error.code || error.message}）`);
  }
  // 指到某份报告目录本身时直接渲染这一份，否则扫下一层
  if (existsSync(join(dir, "report.json"))) return [dir];
  return entries
    .filter((entry) => entry.isDirectory() && existsSync(join(dir, entry.name, "report.json")))
    .map((entry) => join(dir, entry.name))
    .sort();
}

function batch(dir, keepRaw) {
  const dirs = report_dirs(dir);
  if (!dirs.length) fail(`这个目录下没有 report.json：${dir}`);
  let ok = 0;
  let bad = 0;
  for (const item of dirs) {
    try {
      for (const file of render_one(join(item, "report.json"), item, keepRaw)) console.log(file);
      ok += 1;
    } catch (error) {
      console.error(`report.mjs: ${item}：${error.message}`);
      bad += 1;
    }
  }
  console.log(`成功 ${ok} / 失败 ${bad}`);
  if (bad) process.exit(2);
}

function main() {
  try {
    const args = parse_args(process.argv.slice(2));
    if (args.all) return batch(args.all, args.keepRaw);
    for (const file of render_one(args.input, args.out, args.keepRaw)) console.log(file);
  } catch (error) {
    // 只打一行原因，不把 Node 堆栈甩给产品经理
    console.error(`report.mjs: ${error.message}`);
    process.exit(2);
  }
}

main();
