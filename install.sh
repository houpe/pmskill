#!/usr/bin/env bash
# 安装 cher/ocr-reviewer 到本机的 oh-my-opencode-slim marketplace
#
# 本地运行：  ./install.sh
# 远程运行：  curl -fsSL https://cdn.jsdelivr.net/gh/houpe/ocr-reviewer@main/install.sh | bash
#
# 可用环境变量：
#   VERSION=1.0.1        指定版本
#   MIRROR=jsdelivr|gitmirror|ghfast|github   强制使用某个下载源
#   NPM_REGISTRY=...     覆盖 npm 源（默认 npmmirror）
#   CLI="npx oh-my-opencode-slim"             换用 npx 而不是 bunx
set -euo pipefail

ID="cher/cher"
VERSION="${VERSION:-1.0.1}"
REPO="${REPO:-houpe/ocr-reviewer}"
BRANCH="${BRANCH:-main}"
PATH_IN_REPO="packages/cher/${VERSION}.json"

# ---- npm 源：默认走国内镜像 ----------------------------------------------
NPM_REGISTRY="${NPM_REGISTRY:-https://registry.npmmirror.com}"
export npm_config_registry="$NPM_REGISTRY"
CLI="${CLI:-bunx oh-my-opencode-slim}"

# ---- bundle 下载源：国内优先，逐个降级 ------------------------------------
url_jsdelivr()  { echo "https://cdn.jsdelivr.net/gh/${REPO}@${BRANCH}/${PATH_IN_REPO}"; }
url_gitmirror() { echo "https://raw.gitmirror.com/${REPO}/${BRANCH}/${PATH_IN_REPO}"; }
url_ghfast()    { echo "https://ghfast.top/https://raw.githubusercontent.com/${REPO}/${BRANCH}/${PATH_IN_REPO}"; }
url_github()    { echo "https://raw.githubusercontent.com/${REPO}/${BRANCH}/${PATH_IN_REPO}"; }

build_mirrors() {
  case "${MIRROR:-auto}" in
    jsdelivr)  echo jsdelivr ;;
    gitmirror) echo gitmirror ;;
    ghfast)    echo ghfast ;;
    github)    echo github ;;
    auto|*)    echo "jsdelivr github gitmirror ghfast" ;;
  esac
}

fetch_bundle() {
  local out="$1"
  local m url
  for m in $(build_mirrors); do
    url="$(url_$m)"
    printf '   尝试 %-9s %s\n' "$m" "$url"
    if curl -fsSL --connect-timeout 8 --max-time 40 "$url" -o "$out" 2>/dev/null && [ -s "$out" ]; then
      # 粗校验：必须是含 manifest 的 JSON
      if grep -q '"manifest"' "$out" 2>/dev/null; then
        echo "   ✓ $m 成功（$(wc -c < "$out" | tr -d ' ') 字节）"
        return 0
      fi
      echo "   ✗ $m 内容不是 bundle，换下一个"
    else
      echo "   ✗ $m 不可达"
    fi
  done
  echo "所有下载源都失败。可手动下载后本地安装：" >&2
  echo "  $VERSION.json → VERSION=$VERSION ./install.sh" >&2
  return 1
}

# ---- 定位 bundle ---------------------------------------------------------
SELF="${BASH_SOURCE[0]:-}"
if [ -n "$SELF" ] && [ -f "$SELF" ]; then
  HERE="$(cd "$(dirname "$SELF")" && pwd)"
else
  HERE=""
fi

if [ -n "$HERE" ] && [ -f "$HERE/packages/cher/${VERSION}.json" ]; then
  BUNDLE="$HERE/packages/cher/${VERSION}.json"
  echo "→ 使用本地 bundle：$BUNDLE"
else
  TMP="$(mktemp -d)"
  trap 'rm -rf "$TMP"' EXIT
  BUNDLE="$TMP/${VERSION}.json"
  echo "→ 下载 bundle（镜像优先）"
  fetch_bundle "$BUNDLE"
fi

# ---- 依赖检查 ------------------------------------------------------------
if ! command -v bunx >/dev/null 2>&1 && ! command -v npx >/dev/null 2>&1; then
  echo "缺少 bunx 和 npx。装 bun：https://bun.sh  或装 Node.js" >&2
  exit 1
fi
echo "→ npm 源：$NPM_REGISTRY"

# ---- 安装 ----------------------------------------------------------------
echo "→ 清理旧记录（含改名前的 cher/ocr-reviewer）"
$CLI marketplace uninstall "$ID" --global >/dev/null 2>&1 || true
$CLI marketplace uninstall "cher/ocr-reviewer" --global >/dev/null 2>&1 || true

echo "→ 导入"
$CLI marketplace import "$BUNDLE"

echo "→ 启用（用户级，所有项目可用）"
$CLI marketplace enable "$ID" --user

echo "→ 校验"
$CLI marketplace status | grep -A3 "\"$ID\"" || true

cat <<'EOF'

装好了。重启 opencode 后，agent 列表里会多出 cher。

试一次：
  用 cher 审 feature/x 分支相对 main 的改动

卸载：
  bunx oh-my-opencode-slim marketplace uninstall cher/cher --global
EOF
