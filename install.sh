#!/usr/bin/env bash
# 安装 cher/ocr-reviewer 到本机的 oh-my-opencode-slim marketplace
#
# 本地运行：  ./install.sh
# 远程运行：  curl -fsSL https://raw.githubusercontent.com/houpe/ocr-reviewer/main/install.sh | bash
set -euo pipefail

ID="cher/ocr-reviewer"
VERSION="${VERSION:-1.0.0}"
RAW_BASE="${RAW_BASE:-https://raw.githubusercontent.com/houpe/ocr-reviewer/main}"
CLI="${CLI:-bunx oh-my-opencode-slim}"

# 定位 bundle：本地有就用本地，没有（curl | bash）就从 raw 拉
SELF="${BASH_SOURCE[0]:-}"
if [ -n "$SELF" ] && [ -f "$SELF" ]; then
  HERE="$(cd "$(dirname "$SELF")" && pwd)"
else
  HERE=""
fi

if [ -n "$HERE" ] && [ -f "$HERE/packages/ocr-reviewer/$VERSION.json" ]; then
  BUNDLE="$HERE/packages/ocr-reviewer/$VERSION.json"
else
  TMP="$(mktemp -d)"
  trap 'rm -rf "$TMP"' EXIT
  BUNDLE="$TMP/$VERSION.json"
  echo "→ 下载 bundle：$RAW_BASE/packages/ocr-reviewer/$VERSION.json"
  curl -fsSL "$RAW_BASE/packages/ocr-reviewer/$VERSION.json" -o "$BUNDLE"
fi

# 依赖检查
command -v bunx >/dev/null 2>&1 || { echo "缺少 bunx，先装 bun：https://bun.sh" >&2; exit 1; }

echo "→ 清理同 id 的旧记录"
$CLI marketplace uninstall "$ID" --global >/dev/null 2>&1 || true

echo "→ 导入 $BUNDLE"
$CLI marketplace import "$BUNDLE"

echo "→ 启用（用户级，所有项目可用）"
$CLI marketplace enable "$ID" --user

echo "→ 校验"
$CLI marketplace status | grep -A2 "\"$ID\"" || true

cat <<'EOF'

装好了。重启 opencode 后，agent 列表里会多出 ocr-reviewer。

试一次：
  用 ocr-reviewer 审 feature/x 分支相对 main 的改动

卸载：
  bunx oh-my-opencode-slim marketplace uninstall cher/ocr-reviewer --global
EOF
