#!/usr/bin/env bash
# 安装本仓库的 agent 到本机的 oh-my-opencode-slim marketplace
#
# 本地运行：  ./install.sh                     装 cher（默认）
#             OCR_AGENT=uier ./install.sh          装 uier
# 远程运行：  curl -fsSL https://cdn.jsdelivr.net/gh/houpe/ocr-reviewer@main/install.sh | bash
#             curl -fsSL https://cdn.jsdelivr.net/gh/houpe/ocr-reviewer@main/install.sh | OCR_AGENT=uier bash
#
# 可用环境变量：
#   OCR_AGENT=cher|uier      要装的 agent（默认 cher）
#   VERSION=1.0.2        指定版本（默认取该 agent 的最新版）
#   MIRROR=jsdelivr|gitmirror|ghfast|github   强制使用某个下载源
#   NPM_REGISTRY=...     覆盖 npm 源（默认 npmmirror）
#   CLI="npx oh-my-opencode-slim"             换用 npx 而不是 bunx
#   SKILLS_HOME=...      uier 依赖的 skill 装到哪（默认 ~/.config/opencode/skills）
# 注意：macOS 自带的 bash 3.2 会把紧跟在 $变量 后面的中文字符并进变量名（报 unbound variable）。
# 变量后面挨着中文或全角标点时，一律写 ${变量}。
set -euo pipefail

OCR_AGENT="${OCR_AGENT:-cher}"
case "$OCR_AGENT" in
  cher) ID="cher/cher"; LATEST="1.0.2" ;;
  uier) ID="cher/uier"; LATEST="1.0.0" ;;
  *) echo "未知的 OCR_AGENT：${OCR_AGENT}（可选 cher、uier）" >&2; exit 1 ;;
esac
VERSION="${VERSION:-$LATEST}"
REPO="${REPO:-houpe/ocr-reviewer}"
BRANCH="${BRANCH:-main}"
PATH_IN_REPO="packages/${OCR_AGENT}/${VERSION}.json"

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
  echo "  packages/$OCR_AGENT/$VERSION.json → OCR_AGENT=$OCR_AGENT VERSION=$VERSION ./install.sh" >&2
  return 1
}

# ---- uier 依赖的 skill：没装就装，已装的不动 -------------------------------
# marketplace 的包只是一个清单文件，带不了 skill 的文件，所以在这里装齐。
# 钉版本：升级时改下面的 tag，再重跑安装（已装的 skill 不会被覆盖）。
UIUX_REPO="nextlevelbuilder/ui-ux-pro-max-skill"
UIUX_TAG="v2.15.0"
UIUX_DIR=".claude/skills/ui-ux-pro-max"        # 仓库里的技能目录
IMPECCABLE_REPO="pbakaus/impeccable"
IMPECCABLE_TAG="skill-v4.13.2"
IMPECCABLE_DIR=".opencode/skills/impeccable"   # OpenCode 专用构建，不带它自带的子代理
SKILLS_HOME="${SKILLS_HOME:-$HOME/.config/opencode/skills}"

skill_installed() {
  # OpenCode 会扫描的两个全局位置，任一处有 SKILL.md 就算已装
  [ -f "$SKILLS_HOME/$1/SKILL.md" ] || [ -f "$HOME/.agents/skills/$1/SKILL.md" ]
}

install_skill() {
  # $1 名字  $2 owner/repo  $3 tag  $4 仓库里的技能目录
  local name="$1" repo="$2" tag="$3" dir="$4"
  local tmp src m url
  tmp="$(mktemp -d)"
  src=""
  for m in github ghfast; do
    case "$m" in
      github) url="https://codeload.github.com/$repo/tar.gz/refs/tags/$tag" ;;
      ghfast) url="https://ghfast.top/https://github.com/$repo/archive/$tag.tar.gz" ;;
    esac
    printf '   尝试 %-9s %s\n' "$m" "$url"
    rm -rf "$tmp"/* "$tmp"/.[!.]* 2>/dev/null || true
    if curl -fsSL --connect-timeout 8 --max-time 180 "$url" | tar -xz -C "$tmp" 2>/dev/null; then
      # 压缩包顶层目录名随仓库和 tag 变（tag 开头的 v 会被去掉），按路径找技能目录
      src="$(find "$tmp" -maxdepth 4 -type d -path "*/$dir" | head -1)"
      if [ -n "$src" ] && [ -f "$src/SKILL.md" ]; then break; fi
      src=""
    fi
    echo "   ✗ $m 没拿到"
  done
  if [ -z "$src" ]; then
    rm -rf "$tmp"
    echo "✗ 装不上 ${name}。手动安装：下载 https://github.com/$repo/archive/$tag.tar.gz，" >&2
    echo "  把里面的 $dir 复制到 $SKILLS_HOME/$name/ 后重跑本脚本。" >&2
    return 1
  fi
  mkdir -p "$SKILLS_HOME"
  rm -rf "$SKILLS_HOME/$name"
  cp -R "$src" "$SKILLS_HOME/$name"
  rm -rf "$tmp"
  echo "   ✓ ${name} 已装到 $SKILLS_HOME/${name}（${tag}）"
}

with_timeout() {
  # macOS 没有 timeout 命令，用 perl 的 alarm
  local secs="$1"; shift
  perl -e 'alarm shift; exec @ARGV' "$secs" "$@"
}

warm_engine() {
  # impeccable 的引擎二进制首次运行才下载；装的时候先下一遍，直连优先、镜像兜底。下不下来不影响装包。
  local launcher="$SKILLS_HOME/impeccable/scripts/impeccable"
  local base="https://ghfast.top/https://github.com/pbakaus/impeccable/releases/download"
  echo "→ 下载 impeccable 引擎（首次运行才需要）"
  if with_timeout 240 "$launcher" --version >/dev/null 2>&1; then
    echo "   ✓ 引擎就绪"
  elif with_timeout 240 env IMPECCABLE_DOWNLOAD_BASE="$base" "$launcher" --version >/dev/null 2>&1; then
    echo "   ✓ 引擎就绪（经镜像）"
  else
    echo "   ! 引擎没下下来：设计检测器暂时用不了，参考文档照常可读。不影响使用 uier。" >&2
    echo "     网络好了以后重试：$launcher --version" >&2
    echo "     或走镜像：IMPECCABLE_DOWNLOAD_BASE=$base $launcher --version" >&2
  fi
}

ensure_skills() {
  echo "→ 检查 uier 依赖的两个 skill（已装的不动）"
  if skill_installed ui-ux-pro-max; then
    echo "   ✓ ui-ux-pro-max 已存在，跳过"
  else
    echo "   装 ui-ux-pro-max"
    install_skill ui-ux-pro-max "$UIUX_REPO" "$UIUX_TAG" "$UIUX_DIR"
  fi
  if skill_installed impeccable; then
    echo "   ✓ impeccable 已存在，跳过"
    WARM_ENGINE=0
  else
    echo "   装 impeccable"
    install_skill impeccable "$IMPECCABLE_REPO" "$IMPECCABLE_TAG" "$IMPECCABLE_DIR"
    WARM_ENGINE=1
  fi
}

# ---- 定位 bundle ---------------------------------------------------------
SELF="${BASH_SOURCE[0]:-}"
if [ -n "$SELF" ] && [ -f "$SELF" ]; then
  HERE="$(cd "$(dirname "$SELF")" && pwd)"
else
  HERE=""
fi

if [ -n "$HERE" ] && [ -f "$HERE/packages/${OCR_AGENT}/${VERSION}.json" ]; then
  BUNDLE="$HERE/packages/${OCR_AGENT}/${VERSION}.json"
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

# ---- uier 的 skill 依赖 ---------------------------------------------------
WARM_ENGINE=0
if [ "$OCR_AGENT" = "uier" ]; then
  ensure_skills
fi

# ---- 安装 ----------------------------------------------------------------
echo "→ 清理旧记录"
$CLI marketplace uninstall "$ID" --global >/dev/null 2>&1 || true
# cher 1.0.0 时的旧 ID
[ "$OCR_AGENT" = "cher" ] && $CLI marketplace uninstall "cher/ocr-reviewer" --global >/dev/null 2>&1 || true

echo "→ 导入"
$CLI marketplace import "$BUNDLE"

echo "→ 启用（用户级，所有项目可用）"
$CLI marketplace enable "$ID" --user

echo "→ 校验"
$CLI marketplace status | grep -A3 "\"$ID\"" || true

# 引擎下载可能很慢，放在最后：包已经装好，这一步卡住可以直接中断
if [ "$WARM_ENGINE" = "1" ]; then
  warm_engine
fi

AGENT_NAME="$OCR_AGENT"
AGENT_ID="$ID"
AGENT_CLI="$CLI"
if [ "$OCR_AGENT" = "uier" ]; then
  TRY_HINT="用 uier 校验订单列表页的筛选区改动"
  EXTRA_HINT="
uier 点名才启动，依赖 ui-ux-pro-max 和 impeccable 两个 skill（上面已装好）。
它用的模型在清单里固定为能收图的模型；换机器要改模型，在 oh-my-opencode-slim 配置的 agents.uier.model 里覆盖。
"
else
  TRY_HINT="用 cher 审 feature/x 分支相对 main 的改动"
  EXTRA_HINT=""
fi

cat <<EOF

装好了。重启 opencode 后，agent 列表里会多出 ${AGENT_NAME}。

试一次：
  $TRY_HINT
$EXTRA_HINT
卸载：
  $AGENT_CLI marketplace uninstall $AGENT_ID --global
EOF
