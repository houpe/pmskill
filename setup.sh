#!/usr/bin/env bash
# pmskill 一键安装：补齐 Node / bun，再装 cher + uier + prder。
#
# 产品经理用法：把下面这句发给你正在用的 AI（它会在终端里跑），或者自己粘到终端：
#   bash <(curl -fsSL https://pmskill.ztocc.work/setup.sh)
#
# 做三件事：① 缺 Node 20+ / bun 就装（优先 brew，其次官方脚本）；② 跑 install.sh；
# ③ 自查并打印下一步。重复运行是安全的（已装的会跳过）。
set -euo pipefail

say() { printf '%s\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }
stop() { printf '✗ %s\n' "$*" >&2; say "把这段输出发给技术同事，或装好上面的东西后重跑本脚本。"; exit 2; }

say "→ 检查 Node.js（需要 20 或更高）"
if have node && node -e 'process.exit(Number(process.versions.node.split(".")[0]) >= 20 ? 0 : 1)' 2>/dev/null; then
  say "   ✓ Node $(node -v)"
else
  if have brew; then
    say "   安装 Node 20（brew，几分钟）"
    brew install node
  else
    stop "没有 Node，也没有 brew。请先装 Node 20+（https://nodejs.org 的 LTS 安装包）"
  fi
fi

say "→ 检查 bun"
if have bun; then
  say "   ✓ bun $(bun -v)"
else
  say "   安装 bun（官方脚本，约 1 分钟）"
  curl -fsSL https://bun.sh/install | bash || stop "bun 装不上（网络）"
  export BUN_INSTALL="${BUN_INSTALL:-$HOME/.bun}"
  export PATH="$BUN_INSTALL/bin:$PATH"
fi

say "→ 安装 pmskill（cher + uier + prder，含检查器、报告渲染器和官方 logo）"
tmp="$(mktemp)"
curl -fsSL https://pmskill.ztocc.work/install.sh -o "$tmp" || stop "下载安装脚本失败（网络）"
bash "$tmp"
rm -f "$tmp"

say ""
say "→ 自查"
if have bunx; then
  bunx oh-my-opencode-slim marketplace status 2>/dev/null | head -6 || true
else
  npx --yes oh-my-opencode-slim marketplace status 2>/dev/null | head -6 || true
fi

say ""
if have ego-browser; then
  say "✓ ego-browser 已装，uier 可以做真实页面检查。"
else
  say "! 没装 ego-browser：装 ego lite（Eaglet 浏览器）后重跑本脚本；没装时 uier 只做静态检查。"
fi
say ""
say "装好了。回到 OpenCode 说一句：用 uier 检查这个页面"
say "也可以说：用 prder 写「订单导入」的 PRD 和原型"
