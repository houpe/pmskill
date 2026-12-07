#!/usr/bin/env node
/**
 * ZTOCC 设计体系检查器（只读静态启发式）
 *
 * 用法：
 *   node check.mjs <目录或文件>            # 扫 CSS / SCSS / LESS / WXSS / Vue / JSX / TSX / JS / TS / HTML（依赖取最近的 package.json）
 *                                          # .js/.ts 只跑颜色类规则（脚本里的字符串不是样式声明）
 *   node check.mjs src --json              # 机器可读输出
 *   node check.mjs src --quiet             # 只输出违规项
 *
 * 判据来自 DESIGN.md §2–§7 与 §10 已知缺陷。
 * 只查硬编码色值与数值，不查布局、视觉重心与交互状态，那些仍需人工评审。
 * 退出码：0 完成且无 🚫；1 有 🚫 级问题；2 输入错误或没有可扫描文件（未完成扫描）。
 */

import { readdir, readFile, lstat } from "node:fs/promises";
import { join, extname, basename, relative, dirname, resolve, isAbsolute } from "node:path";

const EXTS = new Set([".css", ".scss", ".less", ".sass", ".wxss", ".vue", ".jsx", ".tsx", ".js", ".ts", ".html", ".htm"]);
// 脚本里大部分字符串不是样式声明（"padding: 13px" 之类），只有颜色类规则在 .js/.ts 上跑
const SCRIPT_EXTS = new Set([".js", ".ts"]);
const SCRIPT_RULES = new Set(["banned-blue", "default-link-blue", "brand-literal", "wrong-dark-cyan", "board-color-leak", "bg-drift"]);
// 压缩产物（*.min.css 等）混在源码目录里只贡献噪声
const MINIFIED = /\.min\.(css|js|jsx|tsx|html?|vue)$/i;
// 构建产物（带哈希的 CSS 如 index-CmsYh8RM.css）不是源码，扫进来只制造假阳性
const HASHED_CSS = /-[A-Za-z0-9_-]{8,}\.css$/;
// 只认文件名恰为 package.json 的 JSON：组件库依赖只写在这里，其它 .json 仍不扫
const isPkgJson = (p) => basename(p) === "package.json";
// 桌面端只许 Element Plus / el-table-v2，小程序只许 uni-ui（DESIGN.md §1）
const FOREIGN_UI = new Set([
  "ant-design-vue", "antd", "@ant-design/icons", "@ant-design/icons-vue", "vant", "@vant/ui",
  "view-design", "iview", "iview-ui", "view-ui-plus", "naive-ui", "tdesign-vue-next", "tdesign-vue",
  "tdesign-react", "tdesign-miniprogram", "@arco-design/web-vue", "@arco-design/web-react",
]);
// raw/、screenshots/ 是抓取存档与截图，ui-reports/、.uier-tmp/ 是 agent 生成的报告与临时截图，docs/ 是文档页，都不是产品代码，扫进来只会淹没真实问题
const SKIP_DIRS = new Set(["node_modules", ".git", "dist", "build", ".next", "coverage", ".cache", "raw", "screenshots", "ui-reports", ".uier-tmp", "docs", "reference-ztoccui", "reference-official-framework", "vendor"]);
// 第三方组件库自带的样式产物不是项目自己的设计，一律不扫
const THIRD_PARTY = /(element-plus|element-ui|vxe|antd|iview)/i;
// 页面文件才决定「这是不是一个页面项目」；只扫 css 时不判技术栈
const PAGE_EXTS = new Set([".html", ".htm"]);
// 无 HTML 的源码目录（.jsx/.tsx）靠依赖认出是页面项目
const JSX_EXTS = new Set([".jsx", ".tsx"]);
const FRAMEWORK_DEPS = ["vue", "react", "svelte", "@angular/core", "element-plus", "@zto/ztocc-ui", "antd"];
const OTHER_STACKS = ["react", "svelte", "@angular/core", "jquery", "bootstrap", "layui"];

/* ── 判据表 ─────────────────────────────────────────────────────── */

// 页面底色只由页面级容器决定；组件自己的灰底（禁用态色块等）不算页面底色（DESIGN.md D5）
// 按段精确匹配：\b 在 # . 前不成立，单词边界写法永远匹配不到 #app / .app-container
const PAGE_SEG = /^(?:html|body)(?:\.[\w-]+)*$|^#app$|^\.(?:app-container|main-container|main-wrapper|page-container|layout-container)$|^#console-body$|^\.console-body$|^:root$/;
// 暗色主题不在规范范围，块内底色与底色变量都不判；主题类可能叫 driver-theme-dark
const DARK_CTX = /(^|[ .-])dark\b|data-theme|prefers-color-scheme/i;

// 青色只有两个（DESIGN.md §2.1 D4）；下列是明确的色阶与既存值，#004B64 由 wrong-dark-cyan 专管，避免同一行报两条
const BRAND_LITERALS = new Set([
  "00BEBE", "00263C", "00B9B9", "4ED5CC", "E8FFFB", "00999E", "007A83", "005D68",
  "00424D", "24C7C2", "AFF1E8", "7CE3D9", "D7F8F4", "004B64",
]);
// 页面底色白名单（DESIGN.md §10 D5）
const BG_LITERALS = new Set(["F3F9FE", "F2F3F5", "F5F5F5", "FFFFFF"]);
// 自定义属性只有名字带页面语义词才算页面底色，success/danger 这类状态色不算
const PAGE_TOKEN = /(^|[-_])(page|canvas|body|layout)([-_]|$)/;
// 表头/行底色按 token 边界匹配，arrow 里的 row 不算表头
const TABLE_TOKEN = /(^|[-_])(table|header|row|cell)([-_]|$)/;
// 只有底色类变量才判：--x-table-ink 是文字色，不是底色
const BG_VAR = /(^|[-_])(bg|background|canvas)([-_]|$)/;

const RULES = [
  {
    id: "banned-blue",
    level: "🚫",
    title: "Element 默认蓝未被覆写",
    test: (line) =>
      /#409e?ff/i.test(line) || /#79bbff|#a0cfff|#c6e2ff|#d9ecff|#ecf5ff/i.test(line)
        ? "命中 Element 默认蓝及色阶，品牌色应为 #00BEBE；色阶 light-3/5/7/8/9 须一并重算（DESIGN.md §10 D1/D3）"
        : null,
  },
  {
    id: "default-link-blue",
    level: "🚫",
    title: "链接使用浏览器默认蓝或下划线",
    test: (line) =>
      /(:|\s)(blue|#0000ff|rgb\(\s*0\s*,\s*0\s*,\s*255\s*\))\b/i.test(line) && /(color|link|a\s*[{,])/i.test(line)
        ? "默认蓝链接，品牌色应为 #00BEBE 且无下划线（DESIGN.md §10 D6）"
        : null,
  },
  {
    id: "brand-literal",
    level: "⚠️",
    title: "品牌青存在多个字面量",
    test: (line, sel) => {
      const hexes = line.match(/#[0-9a-f]{6}\b|#[0-9a-f]{3}\b/gi);
      const hit = hexes && hexes.find((hex) => isStrayCyan(hex, line + " " + sel));
      if (!hit) return null;
      // 深色命中多是文字墨色，建议改成亮青会把正文改坏（评委实测 40 条里 12 条）
      return hexToHsl(hexKey(hit)).l < 0.3
        ? `发现 ${hit}，深青应收敛为 #00263C（以后台为准）；这也是文字墨色常用值，确认它不是正文色`
        : `发现 ${hit}，青色只有两个：淡青 #00BEBE、深青 #00263C（以后台为准）；主色应收敛为 #00BEBE（DESIGN.md §2.1 D4）；spinner 用 #00B9B9 属例外`;
    },
  },
  {
    id: "wrong-dark-cyan",
    level: "⚠️",
    title: "深青不是后台标准值",
    test: (line) => {
      const m = line.match(/#004b64|#1f2d3d/i);
      if (!m) return null;
      // 只查上色属性：深青当文字色是正常用法，报出来全是误判
      if (!/(background|border|box-shadow|outline|fill)\s*[-a-z]*\s*:/i.test(line)) return null;
      return `深青标准值是 #00263C（以后台为准，DESIGN.md D9）；#004B64 是官网底条旧值，#1F2D3D 是旧框架侧栏变量`;
    },
  },
  {
    id: "tiny-font",
    level: "🚫",
    title: "字号低于 12px",
    test: (line) => {
      const m = line.match(/font-size\s*:\s*(\d+(?:\.\d+)?)\s*(rpx|px)/i);
      if (!m) return null;
      const px = toPx(m[1], m[2]);
      if (px >= 12) return null;
      const shown = m[2].toLowerCase() === "rpx" ? `${m[1]}rpx（=${px}px）` : `${m[1]}px`;
      return `font-size: ${shown}，下限为 12px（DESIGN.md §3.3）`;
    },
  },
  {
    id: "odd-spacing",
    level: "⚠️",
    title: "间距非 4 的倍数",
    test: (line, sel, raw) => {
      // 官方既定值豁免：行内带 official 标记的数值来自 ztocc-phecda-web，不改
      // 标记写在注释里，所以看未剥注释的原始行
      if (/official/i.test(raw || "")) return null;
      const m = line.match(/\b(?:padding|margin|gap|row-gap|column-gap)\b[^:]*:\s*([^;]+)/i);
      if (!m) return null;
      // 组件自定义属性（--track-padding 等）不是布局间距
      if (/(?:^|[;{])\s*--[\w-]*$/.test(line.slice(0, m.index))) return null;
      const vals = [...m[1].matchAll(/(-?\d+(?:\.\d+)?)(rpx|px)/gi)].map((x) => {
        const px = toPx(x[1], x[2]);
        return { px, shown: x[2].toLowerCase() === "rpx" ? `${x[1]}rpx（=${px}px）` : `${x[1]}px` };
      });
      const bad = vals.filter((v) => v.px % 4 !== 0 && Math.abs(v.px) > 0);
      return bad.length ? `间距含非 4 倍数：${bad.map((v) => v.shown).join(", ")}（DESIGN.md §5.3）` : null;
    },
  },
  {
    id: "card-shadow",
    level: "⚠️",
    title: "卡片使用阴影分层",
    test: (line, sel) => {
      const m = line.match(/box-shadow\s*:\s*([^;}]+)/i);
      if (!m) return null;
      const value = m[1].trim();
      // none、以及 0 0 0 … 这类零阴影属复位写法，不算分层
      if (/^none\b/i.test(value) || /^0(?:px)?\s+0(?:px)?\s+0(?:px)?\b/i.test(value)) return null;
      if (!/\.(?:el-)?card\b/i.test(line + " " + sel)) return null;
      return "后台卡片应以 1px 描边分层，阴影只留给浮层（DESIGN.md §6）";
    },
  },
  {
    id: "board-color-leak",
    level: "⚠️",
    title: "看板高饱和色出现在通用样式",
    test: (line) => {
      if (!/#ff0000|#ff932e|#07c007/i.test(line)) return null;
      return "高饱和三色仅限看板/告警组件，通用样式里出现即越界（DESIGN.md §2.3）";
    },
  },
  {
    id: "slow-motion",
    level: "⚠️",
    title: "过渡时长超过 400ms",
    test: (line) => {
      const m = line.match(/transition[^:]*:\s*([^;}]+)/i) || line.match(/animation-duration\s*:\s*([^;}]+)/i);
      if (!m) return null;
      const longest = longestMs(m[1]);
      return longest !== null && longest > 400 ? `${longest}ms 超过 400ms 上限（DESIGN.md §7）` : null;
    },
  },
  {
    id: "loop-animation",
    level: "⚠️",
    title: "循环动画",
    test: (line) => {
      if (/\binfinite\b/i.test(line) === false) return null;
      // spinner 旋转/dash 是现网既定值，属例外
      if (/\b(loading|spinner|circular|path|rotate|dash)\b/i.test(line)) return null;
      return "禁止循环动画（现网只有 loading spinner 循环，DESIGN.md §7 / §8.8.2）";
    },
  },
  {
    id: "bg-drift",
    level: "⚠️",
    title: "页面底色使用了非标值",
    test: (line, sel) => {
      if (!isPageSel(sel)) return null; // 行内样式没有选择器上下文，同样不判
      // 前置边界：`(--x-background: …)` 这种自定义属性不是普通背景声明
      const bg = line.match(/(?:^|[\s;{])background(?:-color)?\s*:\s*([^;}]+)/i);
      const v = line.match(/(--[\w-]+)\s*:\s*([^;}]+)/);
      const cands = [];
      if (bg) cands.push({ value: bg[1] });
      if (v && BG_VAR.test(v[1]) && (PAGE_TOKEN.test(v[1]) || TABLE_TOKEN.test(v[1]))) cands.push({ value: v[2], name: v[1] });
      for (const c of cands) {
        const bad = (c.value.match(/#[0-9a-f]{6}\b|#[0-9a-f]{3}\b/gi) || []).find((hex) => !BG_LITERALS.has(hexKey(hex)));
        if (!bad) continue;
        if (!c.name) return `${bad} 不在底色白名单，业务页用 #F3F9FE，表单页用 #F2F3F5（DESIGN.md §10 D5）`;
        if (PAGE_TOKEN.test(c.name)) return `自定义属性 ${c.name} 用了 ${bad}，不在底色白名单，业务页用 #F3F9FE，表单页用 #F2F3F5（DESIGN.md §10 D5）`;
        return { title: "表头/行底色非标", message: `自定义属性 ${c.name} 用了 ${bad}，表头/行底色应收敛为 #FAFAFA（jt 表头）或 #FFFFFF（MY 门户表头）` };
      }
      return null;
    },
  },
  {
    id: "letter-spacing",
    level: "🚫",
    title: "使用了 letter-spacing",
    // 旋转飘带常配 letter-spacing 做装饰，同块 transform: rotate 后 3 行内放行
    test: (line, sel, raw, ctx) => {
      if (ctx && ctx.rotate > 0) return null;
      const m = line.match(/letter-spacing\s*:\s*([^;}]+)/i);
      if (!m) return null;
      const v = m[1].trim().toLowerCase();
      if (/^(normal|0(?:px|em|rem)?|inherit|initial|unset)$/.test(v)) return null;
      // ≤0.5px 的西文微调不制造视觉负担，降为建议而非必须修；em/rem 按 16px 折算
      const px = v.match(/^(-?\d*\.?\d+)(px|em|rem)$/);
      const size = px && Math.abs(parseFloat(px[1]) * (px[2] === 'px' ? 1 : 16));
      if (px && size <= 0.5) {
        return { level: "⚠️", message: `${m[1].trim()} 是 ≤0.5px 的微调，属改进；正文仍应 normal（DESIGN.md §8.10）` };
      }
      return `全站 0 处非 normal，中文靠字号与字重分层（DESIGN.md §8.10）；西文需微调请限定 :lang(en) 作用域`;
    },
  },
  {
    id: "icon-stroke",
    level: "🚫",
    title: "给 iconfont 图标加描边",
    test: (line, sel) => {
      if (!/(^|[^-])stroke(-width)?\s*:/i.test(line)) return null;
      // stroke-width: 0 / stroke: none 是复位写法，不是加描边
      if (/stroke(?:-width)?\s*:\s*(?:none|0)\b/i.test(line)) return null;
      if (/\b(loading|spinner|circular|progress)\b/i.test(line + " " + sel)) return null;
      return `图标为 iconfont 1024 网格纯填充（fill），加 stroke 会糊成一坨（DESIGN.md §8.7.2）；spinner 描边属例外`;
    },
  },
  {
    id: "fast-motion",
    level: "⚠️",
    title: "过渡时长低于 150ms",
    test: (line) => {
      const m = line.match(/transition[^:]*:\s*([^;}]+)/i);
      if (!m) return null;
      const ms = longestMs(m[1]);
      return ms !== null && ms > 0 && ms < 150
        ? `${ms}ms 低于 150ms，与输入框 0.2s 不同步（现网按钮 0.1s 即 D20，DESIGN.md §7.1）`
        : null;
    },
  },
];

/* ── 遍历 ───────────────────────────────────────────────────────── */

async function collect(target, acc = []) {
  // lstat 只看末级：祖先是别名时由 OS 正常解析（macOS /var → /private/var 照常扫描）
  const s = await lstat(target);
  if (s.isSymbolicLink()) abort(`${target} 是符号链接，不跟随到目标`);
  if (s.isFile()) {
    if ((EXTS.has(extname(target)) && !MINIFIED.test(basename(target)) && !THIRD_PARTY.test(basename(target)) && !HASHED_CSS.test(basename(target))) || isPkgJson(target)) acc.push(target);
    return acc;
  }
  if (!s.isDirectory()) return acc; // FIFO / socket 之类，不读
  for (const entry of await readdir(target, { withFileTypes: true })) {
    if (entry.isSymbolicLink()) continue; // 不跟 symlink：不读扫描范围之外的数据
    if (entry.isDirectory()) {
      if (SKIP_DIRS.has(entry.name)) continue;
      // public/static/ 是前端打包输出目录，整目录不是源码
      if (entry.name === "static" && basename(target) === "public") continue;
      await collect(join(target, entry.name), acc);
    } else if (entry.isFile() && EXTS.has(extname(entry.name)) && !MINIFIED.test(entry.name) && !THIRD_PARTY.test(entry.name) && !HASHED_CSS.test(entry.name)) {
      // isFile() 挡掉命名管道等非普通文件，否则 readFile 会一直等
      acc.push(join(target, entry.name));
    }
  }
  return acc;
}

/* ── 技术栈判定 ─────────────────────────────────────────────────── */

/** 最近的 package.json：目标根上有就用，没有往上找（最多 6 层，遇 .git 停）。返回路径、原文与依赖名集合。 */
async function nearestPkg(target) {
  const isFile = await lstat(target).then((s) => s.isFile()).catch(() => false);
  let dir = isFile ? dirname(target) : target;
  for (let depth = 0; depth < 6; depth++) {
    const pkg = join(dir, "package.json");
    if (await lstat(pkg).then((s) => s.isFile() && !s.isSymbolicLink()).catch(() => false)) {
      const text = await readFile(pkg, "utf8").catch(() => null);
      if (text === null) return null;
      const deps = new Set();
      try {
        const json = JSON.parse(text.replace(/^\uFEFF/, ""));
        for (const k of ["dependencies", "devDependencies", "peerDependencies"]) {
          for (const n of Object.keys(json[k] || {})) deps.add(n);
        }
      } catch {
        // 读不成合法 JSON 就不判栈，避免拿半个项目误报；文件本身仍按包扫描处理
      }
      return { path: pkg, text, deps };
    }
    if (await lstat(join(dir, ".git")).then(() => true).catch(() => false)) break;
    const up = dirname(dir);
    if (up === dir) break;
    dir = up;
  }
  return null;
}

/** 技术栈一致性：每次扫描最多报一条，挂在第一个页面文件上。 */
function stackFinding(deps, files, texts) {
  const pages = files.filter((f) => PAGE_EXTS.has(extname(f)));
  const vues = files.filter((f) => extname(f) === ".vue");
  const jsxs = files.filter((f) => JSX_EXTS.has(extname(f)));
  // 只扫了 css 之类看不出来，不判；没有 HTML 的 .tsx 源码目录靠依赖认定为页面项目
  if (!pages.length && !vues.length && !(jsxs.length && FRAMEWORK_DEPS.some((n) => deps.has(n)))) return null;
  const pageTexts = pages.map((f) => texts.get(f) || "");
  const styleTexts = files.filter((f) => [".css", ".scss", ".less", ".sass", ".vue"].includes(extname(f))).map((f) => texts.get(f) || "");
  const hasVue =
    deps.has("vue") ||
    deps.has("@zto/ztocc-ui") ||
    vues.length > 0 ||
    pageTexts.some((t) => /vue\.global|vue\.runtime/.test(t)) ||
    pageTexts.some((t) => /<script\b[^>]*\bsrc\s*=\s*["'][^"']*vue[^"']*\.js/i.test(t));
  const hasEl =
    deps.has("element-plus") ||
    pageTexts.some((t) => t.includes("element-plus")) ||
    styleTexts.some((t) => t.includes("--el-color-primary"));
  const hasZtocc = deps.has("@zto/ztocc-ui");
  const hasUni =
    ["@dcloudio/uni-app", "@dcloudio/uni-ui", "uni-ui"].some((n) => deps.has(n)) ||
    pageTexts.some((t) => /@dcloudio|uni-app|uni-ui/.test(t));
  const other = OTHER_STACKS.find((n) => deps.has(n)) || (jsxs.length ? "React" : "") || (files.some((f) => extname(f) === ".svelte") ? "Svelte" : "");

  const desktop = "ZTOCC 桌面端标准栈是 Vue 3 + @zto/ztocc-ui（Element Plus 可共存），小程序与手机端 H5 是 uni-app + uni-ui；请确认是否迁移";
  let message = null;
  if (other && !hasVue) message = `技术栈里有 ${other}。${desktop}`;
  else if (!hasVue && !other && pages.length) message = `没有检测到 Vue，页面是手写 HTML/JS。${desktop}`;
  else if (hasVue && !hasEl && !hasZtocc && !hasUni) message = "用了 Vue 但没有 Element Plus 或 @zto/ztocc-ui。桌面端新页面用 @zto/ztocc-ui（Z 前缀组件，Element Plus 可共存），小程序用 uni-ui";
  if (!message) return null;
  return {
    file: outPath(pages[0] || vues[0] || jsxs[0] || files[0]),
    line: 1,
    rule: "stack-mismatch",
    level: "⚠️",
    title: "技术栈不符合 ZTOCC 标准",
    message,
    snippet: "",
  };
}

/** 组件库依赖逐行报；JSON 不合法时抛出，由调用方决定是中断还是跳过 */
function foreignFindings(file, text) {
  const pkg = JSON.parse(text.replace(/^\uFEFF/, ""));
  const lines = text.split(/\r?\n/);
  const out = [];
  for (const section of ["dependencies", "devDependencies", "peerDependencies"]) {
    for (const name of Object.keys(pkg[section] || {})) {
      if (!FOREIGN_UI.has(name)) continue;
      const at = Math.max(0, lines.findIndex((l) => l.includes(`"${name}"`)));
      out.push({
        file: outPath(file),
        line: at + 1,
        rule: "foreign-ui-lib",
        level: "⚠️",
        title: "依赖了非 ZTOCC 组件库",
        message: `依赖了 ${name}：ZTOCC 桌面端新页面用 @zto/ztocc-ui（Z 前缀组件，Element Plus 可共存）或存量 el-table-v2（客户门户），小程序只用 uni-ui；确认后换成本端组件`,
        snippet: lines[at].trim().slice(0, 140),
      });
    }
  }
  return out;
}

/** @zto/ztocc-ui 接入：包名作用域、插件注册、基础样式。每次扫描最多三条。 */
function ztoccUiFinding(deps, files, texts, pkgPath) {
  const list = [...texts.values()];
  const usesZ = list.some((t) => /<z-[a-z]|<Z(?:Button|Input|Tag|Table|Pagination|Dialog|Form|tableColumn|headerSearch|modelForm)\b/.test(t));
  const unscoped = deps.has("ztocc-ui") || list.some((t) => /["']ztocc-ui(?:\/|["'])/.test(t));
  const scoped = deps.has("@zto/ztocc-ui") || list.some((t) => /["']@zto\/ztocc-ui(?:\/|["'])/.test(t));
  const file = outPath(pkgPath || files[0] || "");
  const out = [];
  if (unscoped) {
    out.push({
      file,
      line: 1,
      rule: "ztocc-ui-scope",
      level: "🚫",
      title: "组件库包名缺少 @zto 作用域",
      message: "包名必须是 @zto/ztocc-ui，写成 ztocc-ui 会 404；图标入口是 @zto/ztocc-ui/icons（组件库接入规范 §1 / §4.3）",
      snippet: "",
    });
  }
  if (!scoped || !usesZ) return out;
  const hasPlugin = list.some((t) => /\.use\(\s*(?:ZtoccUi|zui)\s*\)/.test(t));
  const hasStyle = list.some((t) => /(?:@zto\/ztocc-ui|zui)\/dist\/style\.css/.test(t));
  if (!hasPlugin) {
    out.push({
      file,
      line: 1,
      rule: "ztocc-ui-plugin",
      level: "🚫",
      title: "Z 组件未注册插件",
      message: "用了 Z 前缀组件但没有 app.use(ZtoccUi)；入口要在 app.mount() 前注册，微前端每个 createApp 实例都要注册（组件库接入规范 §3.3 / §6.4）",
      snippet: "",
    });
  }
  if (!hasStyle) {
    out.push({
      file,
      line: 1,
      rule: "ztocc-ui-style",
      level: "🚫",
      title: "缺少组件库基础样式",
      message: "用了 Z 前缀组件但没有全局引入 @zto/ztocc-ui/dist/style.css；只注册插件不会加载组件 CSS（组件库接入规范 §3.4 / §7）",
      snippet: "",
    });
  }
  return out;
}

/* ── 主流程 ─────────────────────────────────────────────────────── */

const args = process.argv.slice(2);
const jsonOut = args.includes("--json");
const quiet = args.includes("--quiet");
const target = args.find((a) => !a.startsWith("--"));

function abort(message) {
  console.error(`check.mjs: ${message}`);
  process.exit(2);
}

if (!target) {
  console.error("用法: node check.mjs <目录或文件> [--json] [--quiet]");
  process.exit(2);
}

// 目标是绝对路径时按目标根输出相对路径；按 cwd 算会写成 ../../Users/…，研发没法直接 grep
const absTarget = resolve(target);
const targetRoot = isAbsolute(target)
  ? await lstat(absTarget).then((s) => (s.isDirectory() ? absTarget : dirname(absTarget))).catch(() => absTarget)
  : process.cwd();

/** findings 与 summary.top 里的文件路径 */
function outPath(file) {
  return relative(targetRoot, file);
}

const files = await collect(target).catch((err) => abort(`无法读取 ${target}（${err.code || err.message}）`));
// 目录根上的 package.json 一并扫；子目录里的不找（递归只认 EXTS，不会带出嵌套 package.json）
const rootPkg = join(target, "package.json");
if (await lstat(rootPkg).then((s) => s.isFile() && !s.isSymbolicLink()).catch(() => false)) files.push(rootPkg);
if (!files.length) abort(`${target} 下没有可扫描的文件（${[...EXTS].join(" ")} package.json），不视为通过`);

const findings = [];
const texts = new Map(); // 文件全文，供技术栈判定复用，避免二次读盘
let scanned = 0;

/**
 * 剥注释时用等长空白替代，保持列与行不变，行号不漂。
 * 状态跨行：块注释可能延续到下一行，逐字符扫描才能正确处理。
 */
function stripComment(line, inBlock) {
  let out = "";
  let i = 0;
  let block = inBlock;
  while (i < line.length) {
    if (block) {
      const end = line.indexOf("*/", i);
      if (end === -1) return { text: out + " ".repeat(line.length - i), inBlock: true };
      out += " ".repeat(end + 2 - i);
      i = end + 2;
      block = false;
    } else {
      const open = line.indexOf("/*", i);
      const lineComment = line.indexOf("//", i);
      // url(http://...) 里的 // 不是注释：前面紧邻 ':' 时跳过
      const isUrl = lineComment !== -1 && line[lineComment - 1] === ":";
      const cut = lineComment !== -1 && !isUrl && (open === -1 || lineComment < open) ? lineComment : open;
      if (cut === -1) return { text: out + line.slice(i), inBlock: false };
      out += line.slice(i, cut);
      if (cut === open) {
        const end = line.indexOf("*/", cut + 2);
        if (end === -1) return { text: out + " ".repeat(line.length - cut), inBlock: true };
        out += " ".repeat(end + 2 - cut);
        i = end + 2;
      } else {
        return { text: out, inBlock: false };
      }
    }
  }
  return { text: out, inBlock: block };
}

/** 选择器上下文：允许 `.bad` 与 `{` 分行，也允许 `.a,` 跨行。 */
function nextSelector(line, ctx) {
  const t = line.trim();
  if (!t) return ctx;
  if (t.includes("{")) {
    const before = t.split("{")[0].trim();
    // `.bad` 独占一行时，上一行的待定选择器才是本条规则的选择器
    return { sel: before || ctx.pending || ctx.sel, pending: "" };
  }
  // 不含 { : ; } 的行多半是选择器首行，记下来等下一行的 {
  if (!/[{}:;]/.test(t)) return { sel: ctx.sel, pending: ctx.pending ? `${ctx.pending} ${t}` : t };
  return { sel: ctx.sel, pending: "" };
}

/** 多值 transition 取最长时长，只看第一个会漏掉真正慢的那个。 */
function longestMs(value) {
  const all = [...value.matchAll(/(\d*\.?\d+)\s*(ms|s)\b/gi)].map((m) =>
    m[2].toLowerCase() === "ms" ? parseFloat(m[1]) : parseFloat(m[1]) * 1000
  );
  return all.length ? Math.max(...all) : null;
}

/** rgb()/rgba() 与 #RRGGBB 是同一种颜色，交判定前归一成大写十六进制；只认逗号写法，空格分隔新语法原样留着。 */
function rgbToHex(line) {
  return line.replace(/\brgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*(?:,\s*[\d.]+%?\s*)?\)/gi, (raw, ...args) => {
    const rgb = args.slice(0, 3).map(Number);
    return rgb.every((n) => n <= 255) ? "#" + rgb.map((n) => n.toString(16).padStart(2, "0")).join("").toUpperCase() : raw;
  });
}

/** 白名单比对键：3 位补全成 6 位大写（#fff → FFFFFF）。 */
function hexKey(hex) {
  const h = hex.slice(1);
  return (h.length === 3 ? [...h].map((c) => c + c).join("") : h).toUpperCase();
}

/** rpx 按小程序 750 设计稿折算：1rpx = 0.5px。 */
function toPx(num, unit) {
  return unit.toLowerCase() === "rpx" ? parseFloat(num) / 2 : parseFloat(num);
}

/** 6 位十六进制（不带 #）→ { h: 0–360, s: 0–1, l: 0–1 }。 */
function hexToHsl(key) {
  const [r, g, b] = [0, 2, 4].map((i) => parseInt(key.slice(i, i + 2), 16) / 255);
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const d = max - min;
  const l = (max + min) / 2;
  if (!d) return { h: 0, s: 0, l };
  const s = d / (1 - Math.abs(2 * l - 1));
  const h = max === r ? ((g - b) / d + 6) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return { h: h * 60, s, l };
}

/** 品牌青区间（hue 160–200、饱和度 ≥0.25、亮度 0.12–0.95）内的字面量算漂移。 */
function isStrayCyan(hex, context) {
  const key = hexKey(hex);
  if (BRAND_LITERALS.has(key)) {
    // spinner 实测取 micro-app 层 primary #00B9B9（DESIGN.md §8.8.2），只在该上下文放行
    return key === "00B9B9" && !/\b(loading|spinner|circular)\b/i.test(context);
  }
  const { h, s, l } = hexToHsl(key);
  return h >= 160 && h <= 200 && s >= 0.25 && l >= 0.12 && l <= 0.95;
}

/** 页面级选择器：按 , > + ~ 与空格切段后逐段精确匹配（暗色块内一律不算）。 */
function isPageSel(sel) {
  if (DARK_CTX.test(sel)) return false;
  return sel.split(/[,>+~\s]+/).some((seg) => PAGE_SEG.test(seg));
}

/** 剥掉注释后：空行与本体系 token 定义行不参与判定，避免自伤 */
function isNoise(code) {
  const t = code.trim();
  if (!t) return true;
  if (/^--(?:color-)?(?:ztocc|el)-[a-z0-9-]+\s*:/i.test(t)) return true; // token 声明处（含 --color-ztocc-* 前缀）
  return false;
}

for (const file of files.filter((f) => !isPkgJson(f))) {
  const text = await readFile(file, "utf8").catch((err) => abort(`无法读取 ${file}（${err.code || err.message}），本次未完成扫描`));
  scanned++;
  texts.set(file, text);
  const script = SCRIPT_EXTS.has(extname(file));
  const lines = text.split(/\r?\n/);
  let inBlock = false; // 跨行块注释
  let ctx = { sel: "", pending: "" }; // 选择器上下文，供跨行规则判断
  let rot = 0; // transform: rotate( 之后 3 行内放行 letter-spacing
  lines.forEach((line, i) => {
    const stripped = stripComment(line, inBlock);
    inBlock = stripped.inBlock;
    const code = stripped.text;
    if (isNoise(code)) return;
    ctx = nextSelector(code, ctx);
    const isRot = /transform\s*:\s*rotate\(/i.test(code);
    if (isRot) rot = 7; // 本行 + 后续 3 行
    ctx.rotate = rot;
    const norm = rgbToHex(code); // 归一化只给规则用，snippet 仍是原文
    for (const rule of RULES) {
      if (script && !SCRIPT_RULES.has(rule.id)) continue;
      const msg = rule.test(norm, ctx.sel, line, ctx);
      if (msg) {
        // 规则默认整条同级；返回 {level,message,title} 时按行覆盖（如字距降级、表头底色换标题）
        const { level = rule.level, message, title = rule.title } = typeof msg === "string" ? { message: msg } : msg;
        findings.push({
          file: outPath(file),
          line: i + 1,
          rule: rule.id,
          level,
          title,
          message,
          snippet: line.trim().slice(0, 140),
        });
      }
    }
    if (!isRot) rot = /\}/.test(code) ? 0 : Math.max(0, rot - 1);
  });
}

// package.json 不是样式表，按依赖段解析，一行一条
const scannedPkgs = new Set(); // 已按包扫过的路径，避免依赖判定再报一遍
for (const file of files.filter(isPkgJson)) {
  const text = await readFile(file, "utf8").catch((err) => abort(`无法读取 ${file}（${err.code || err.message}），本次未完成扫描`));
  scanned++;
  try {
    findings.push(...foreignFindings(file, text));
  } catch (err) {
    abort(`${file} 不是合法 JSON（${err.message}），本次未完成扫描`);
  }
  scannedPkgs.add(resolve(file));
}

// 技术栈与组件库依赖都取最近的 package.json；目标是子目录时，根上的那份不在 files 里也能判
const near = await nearestPkg(target);
if (near && !scannedPkgs.has(resolve(near.path))) {
  try {
    findings.push(...foreignFindings(near.path, near.text));
  } catch {
    // 不在扫描范围内的 package.json 读不成 JSON 就跳过，不因此中断扫描
  }
}

// 技术栈只看依赖与页面文件，一次扫描最多一条
const stack = stackFinding(near ? near.deps : new Set(), files.filter((f) => !isPkgJson(f)), texts);
if (stack) findings.push(stack);

// @zto/ztocc-ui 接入：作用域、插件注册、基础样式
findings.push(...ztoccUiFinding(near ? near.deps : new Set(), files.filter((f) => !isPkgJson(f)), texts, near?.path));

/* ── 汇总与封顶 ─────────────────────────────────────────────────── */

const CAP_PER_RULE = 40;
const TEXT_SAMPLE = 10;
const UNCAPPED_RULES = new Set(["stack-mismatch", "foreign-ui-lib"]);

const byRule = new Map();
for (const f of findings) {
  const e = byRule.get(f.rule) || { level: f.level, title: f.title, count: 0, files: new Map() };
  e.count++;
  e.files.set(f.file, (e.files.get(f.file) || 0) + 1);
  byRule.set(f.rule, e);
}
// 命中量大时要给落点：取次数最多的前 3 个文件
for (const e of byRule.values()) {
  e.top = [...e.files].sort((a, b) => b[1] - a[1]).slice(0, 3).map(([file, count]) => ({ file, count }));
  delete e.files;
}

// 单规则最多留 CAP 条；技术栈与组件库依赖是结论型条目，不能被截断
const shown = [];
const kept = new Map();
for (const f of findings) {
  if (UNCAPPED_RULES.has(f.rule)) {
    shown.push(f);
    continue;
  }
  const n = (kept.get(f.rule) || 0) + 1;
  kept.set(f.rule, n);
  if (n <= CAP_PER_RULE) shown.push(f);
}
const summary = { total: findings.length, shown: shown.length, truncated: shown.length < findings.length, byRule: Object.fromEntries(byRule) };

/* ── 报告 ───────────────────────────────────────────────────────── */
if (jsonOut) {
  console.log(JSON.stringify({ scanned, total: findings.length, findings: shown, summary }, null, 2));
} else {
  const byLevel = { "🚫": [], "⚠️": [] };
  for (const f of findings) (byLevel[f.level] ||= []).push(f);

  if (!quiet) {
    console.log(`\nZTOCC 设计体系检查 — ${scanned} 个文件，${findings.length} 处问题\n`);
  }

  for (const level of ["🚫", "⚠️"]) {
    const list = byLevel[level] || [];
    if (!list.length) continue;
    console.log(`${level} ${level === "🚫" ? "必须修" : "建议修"}（${list.length}）`);
    const grouped = new Map();
    for (const f of list) {
      if (!grouped.has(f.rule)) grouped.set(f.rule, []);
      grouped.get(f.rule).push(f);
    }
    for (const [rule, items] of grouped) {
      const top = byRule.get(rule).top.map((t) => `${t.file}×${t.count}`).join("、");
      console.log(`\n  [${rule}] ${items.length} 条 — ${items[0].title}（最多：${top}）`);
      console.log(`    ${items[0].message}`);
      for (const it of items.slice(0, TEXT_SAMPLE)) {
        console.log(`    ${it.file}:${it.line}  ${it.snippet}`);
      }
      const cut = UNCAPPED_RULES.has(rule) ? 0 : Math.max(0, items.length - CAP_PER_RULE);
      if (cut > 0) console.log(`    …共 ${items.length} 条，仅列前 ${TEXT_SAMPLE} 条；超出单规则上限还有 ${cut} 条未收录`);
      else if (items.length > TEXT_SAMPLE) console.log(`    …还有 ${items.length - TEXT_SAMPLE} 条`);
    }
    console.log("");
  }

  if (!findings.length && !quiet) {
    console.log("✅ 未发现违规项。注意：本工具只查硬编码色值与数值，不查布局、视觉重心与交互状态，那些仍需人工评审。\n");
  }
}

// 用 exitCode 而不是 process.exit：管道输出是异步写，硬退会截断 --json
process.exitCode = findings.some((f) => f.level === "🚫") ? 1 : 0;
