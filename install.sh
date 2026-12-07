#!/usr/bin/env bash
# 安装本仓库的 agent 到本机的 oh-my-opencode-slim marketplace
#
# 本地运行：  ./install.sh                       一次装齐 cher + uier + prder（默认）
#            OCR_AGENT=cher ./install.sh         只装 cher
#            OCR_AGENT=uier ./install.sh         只装 uier
#            OCR_AGENT=prder ./install.sh        只装 prder
# 远程运行：  curl -fsSL https://cdn.jsdelivr.net/gh/houpe/pmskill@main/install.sh | bash
#            curl -fsSL ... | OCR_AGENT=uier bash
#
# 可用环境变量：
#   OCR_AGENT=cher|uier|prder|"cher uier prder"   要装的 agent（默认三个都装）
#   VERSION=1.1.1                     指定版本（默认取各自最新版）
#   MIRROR=jsdelivr|gitmirror|ghfast|github   强制某个下载源
#   NPM_REGISTRY=...                  覆盖 npm 源（默认 npmmirror）
#   CLI="npx oh-my-opencode-slim"     换用指定 CLI
#   SKILLS_HOME=...                   skill 安装位置
#   PMSKILL_PRESET_TIMEOUT=180        自动建 preset 的超时秒数
#   PMSKILL_WARM_ENGINE=1             装机时预热 impeccable 引擎（默认不预热，首次用到才下载）
set -euo pipefail

OCR_AGENT="${OCR_AGENT:-cher uier prder}"
VERSION="${VERSION:-}"
REPO="${REPO:-houpe/pmskill}"
BRANCH="${BRANCH:-main}"

agent_id() {
  case "$1" in
    cher) ID="cher/cher"; LATEST="1.3.4" ;;
    uier) ID="cher/uier"; LATEST="1.5.9" ;;
    prder) ID="cher/prder"; LATEST="1.0.1" ;;
    *) echo "未知的 OCR_AGENT：$1（可选 cher、uier、prder，或 \"cher uier prder\"）" >&2; return 1 ;;
  esac
}

# ---- npm 源：默认走国内镜像 ----------------------------------------------
NPM_REGISTRY="${NPM_REGISTRY:-https://registry.npmmirror.com}"
export npm_config_registry="$NPM_REGISTRY"
CLI="${CLI:-}"

# ---- bundle 下载源：国内优先，逐个降级 -----------------------------------
PATH_IN_REPO=""
url_jsdelivr() { echo "https://cdn.jsdelivr.net/gh/${REPO}@${BRANCH}/${PATH_IN_REPO}"; }
url_gitmirror() { echo "https://raw.gitmirror.com/${REPO}/${BRANCH}/${PATH_IN_REPO}"; }
url_ghfast()    { echo "https://ghfast.top/https://raw.githubusercontent.com/${REPO}/${BRANCH}/${PATH_IN_REPO}"; }
url_github()    { echo "https://raw.githubusercontent.com/${REPO}/${BRANCH}/${PATH_IN_REPO}"; }

build_mirrors() {
  case "${MIRROR:-auto}" in
    jsdelivr) echo jsdelivr ;;
    gitmirror) echo gitmirror ;;
    ghfast) echo ghfast ;;
    github) echo github ;;
    auto|*) echo "jsdelivr ghfast gitmirror github" ;;
  esac
}

fetch_bundle() {
  local out="$1" agent="$2" version="$3" m url
  for m in $(build_mirrors); do
    url="$(url_$m)"
    printf '   尝试 %-9s %s\n' "$m" "$url"
    if curl -fsSL --connect-timeout 8 --max-time 40 "$url" -o "$out" 2>/dev/null && grep -q '"manifest"' "$out" 2>/dev/null; then
      echo "   ✓ $m 成功（$(wc -c < "$out" | tr -d ' ') 字节）"
      return 0
    fi
    echo "   ✗ $m 不可达或内容不是 bundle"
  done
  echo "✗ 所有下载源都失败。可手动下载后本地安装：" >&2
  echo "  ${PATH_IN_REPO} → OCR_AGENT=${agent} VERSION=${version} ./install.sh" >&2
  return 1
}

# ---- uier 依赖的两个 skill ------------------------------------------------
UIUX_REPO="nextlevelbuilder/ui-ux-pro-max-skill"
UIUX_TAG="v2.15.0"
UIUX_DIR=".claude/skills/ui-ux-pro-max"
UIUX_TARBALL="https://pmskill.ztocc.work/skills/ui-ux-pro-max-${UIUX_TAG}.tar.gz"
IMPECCABLE_REPO="pbakaus/impeccable"
IMPECCABLE_TAG="skill-v4.13.2"
IMPECCABLE_DIR=".opencode/skills/impeccable"
IMPECCABLE_TARBALL="https://pmskill.ztocc.work/skills/impeccable-${IMPECCABLE_TAG}.tar.gz"
SKILLS_HOME="${SKILLS_HOME:-${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}/skills}"

skill_installed() {
  [ -f "$SKILLS_HOME/$1/SKILL.md" ] || [ -f "$HOME/.agents/skills/$1/SKILL.md" ]
}

install_skill() {
  # $1 名字  $2 owner/repo  $3 tag  $4 仓库里的技能目录  $5 本站包地址
  local name="$1" repo="$2" tag="$3" dir="$4" site="$5" tmp src m url
  tmp="$(mktemp -d)"
  src=""
  for m in site ghfast gitmirror github; do
    case "$m" in
      site)      url="$site" ;;
      ghfast)    url="https://ghfast.top/https://github.com/$repo/archive/$tag.tar.gz" ;;
      gitmirror) url="https://gitmirror.com/https://github.com/$repo/archive/$tag.tar.gz" ;;
      github)    url="https://codeload.github.com/$repo/tar.gz/refs/tags/$tag" ;;
    esac
    printf '   尝试 %-9s %s\n' "$m" "$url"
    rm -rf "$tmp"/* "$tmp"/.[!.]* 2>/dev/null || true
    if curl -fsSL --connect-timeout 8 --max-time 240 "$url" | tar -xz -C "$tmp" 2>/dev/null; then
      src="$(find "$tmp" -maxdepth 4 -type d -path "*/$dir" | head -1)"
      if [ -n "$src" ] && [ -f "$src/SKILL.md" ]; then break; fi
      src=""
    fi
    echo "   ✗ $m 没拿到"
  done
  if [ -z "$src" ]; then
    rm -rf "$tmp"
    echo "✗ 装不上 ${name}：网络太慢或镜像不可达；网络恢复后重跑本脚本即可（已装好的会跳过）" >&2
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

quiet_run() {
  # $1 日志文件；其余是命令。成功静音，失败把日志原样打到 stderr（保住失败可见）
  local log="$1"; shift
  if "$@" > "$log" 2>&1; then
    return 0
  fi
  cat "$log" >&2
  return 1
}

reap_engine() {
  # 超时后只清本次预热新起的进程，别碰用户自己开的
  local launcher="$1" before="$2" pid
  if command -v pgrep >/dev/null 2>&1; then
    for pid in $(pgrep -f "$launcher"); do
      case " $before " in
        *" $pid "*) ;;
        *) kill "$pid" 2>/dev/null || true ;;
      esac
    done
  else
    pkill -f "$launcher" 2>/dev/null || true
  fi
}

warm_engine() {
  local launcher="$SKILLS_HOME/impeccable/scripts/impeccable"
  local base="https://ghfast.top/https://github.com/pbakaus/impeccable/releases/download"
  local before
  if [ "${PMSKILL_WARM_ENGINE:-0}" != "1" ]; then
    echo "   ! impeccable 引擎没预热：首次用到设计检测器时才会下载（几分钟），不影响其它功能。" >&2
    return 0
  fi
  echo "→ 预热 impeccable 引擎"
  before="$(pgrep -f "$launcher" 2>/dev/null | tr '\n' ' ')"
  if with_timeout 240 env IMPECCABLE_DOWNLOAD_BASE="$base" "$launcher" --version >/dev/null 2>&1; then
    echo "   ✓ 引擎就绪（经镜像）"
    return 0
  fi
  reap_engine "$launcher" "$before"
  if with_timeout 240 "$launcher" --version >/dev/null 2>&1; then
    echo "   ✓ 引擎就绪（直连）"
    return 0
  fi
  reap_engine "$launcher" "$before"
  echo "   ! 引擎没下下来：设计检测器暂时用不了，参考文档照常。不影响 uier 使用。" >&2
}

require_skills() {
  local name
  for name in ui-ux-pro-max impeccable; do
    if ! skill_installed "$name"; then
      echo "✗ 技能没装全：${name}；网络恢复后重跑本脚本" >&2
      return 1
    fi
  done
}

ensure_skills() {
  local line name repo tag dir site
  echo "→ 检查 uier 依赖的两个 skill（已装的不动）"
  for line in "ui-ux-pro-max|$UIUX_REPO|$UIUX_TAG|$UIUX_DIR|$UIUX_TARBALL" "impeccable|$IMPECCABLE_REPO|$IMPECCABLE_TAG|$IMPECCABLE_DIR|$IMPECCABLE_TARBALL"; do
    IFS='|' read -r name repo tag dir site <<< "$line"
    if skill_installed "$name"; then
      echo "   ✓ ${name} 已存在，跳过"
    else
      echo "   装 ${name}"
      # 单个失败不中断：两个都试完，最后统一报缺（否则会静默半途而废）
      install_skill "$name" "$repo" "$tag" "$dir" "$site" || true
    fi
  done
  require_skills
}

# ---- uier 内联的 ztocc-design 设计体系 ------------------------------------
DESIGN_SKILL_NAME="ztocc-design"
DESIGN_SKILL_MARKER="<!-- generated by oh-my-opencode-slim uier install: ztocc-design -->"
DESIGN_SKILL_DESC="ZTOCC（中通冷链）产品界面设计体系与验收依据：官网、鲸天、客户门户、小程序。设计、实现或验收界面时先读。"
TMP=""
DESIGN_BLOCK=""
DESIGN_SKILL_READY=0

cleanup() {
  [ -z "$TMP" ] || rm -rf "$TMP"
  [ -z "$DESIGN_BLOCK" ] || rm -f "$DESIGN_BLOCK"
}
trap cleanup EXIT

extract_design_block() {
  # $1 = 输出文件  $2 = bundle  $3 = 版本
  "$JS" -e '
    const fs = require("fs");
    let prompt;
    try { prompt = JSON.parse(fs.readFileSync(process.argv[1], "utf8")).manifest.prompt; }
    catch (e) { console.error(`✗ 读取 bundle 失败：${e.message}`); process.exit(2); }
    const bundleVersion = process.argv[3];
    const start = "<!-- bundle:start -->";
    const end = "<!-- bundle:end -->";
    const text = typeof prompt === "string" ? prompt : "";
    const starts = text.split(start).length - 1;
    const ends = text.split(end).length - 1;
    if (bundleVersion === "1.0.0" && starts === 0 && ends === 0) process.exit(3);
    if (starts !== 1 || ends !== 1) {
      console.error(`✗ ${bundleVersion} 期望恰好一个 design 标记块，实际 start=${starts} end=${ends}`);
      process.exit(2);
    }
    const from = text.indexOf(start);
    const to = text.indexOf(end);
    if (to < from) { console.error("✗ design 标记顺序颠倒"); process.exit(2); }
    const body = text.slice(from + start.length, to).trim();
    if (!body) { console.error("✗ design 标记块为空"); process.exit(2); }
    fs.writeFileSync(process.argv[2], body + "\n");
  ' "$2" "$1" "$3"
}

design_skill_custom_path() {
  local candidate
  for candidate in "$SKILLS_HOME/$DESIGN_SKILL_NAME" "$HOME/.agents/skills/$DESIGN_SKILL_NAME"; do
    if [ -f "$candidate/SKILL.md" ] && ! grep -qF "$DESIGN_SKILL_MARKER" "$candidate/SKILL.md" 2>/dev/null; then
      echo "$candidate"
      return 0
    fi
  done
  return 1
}

install_design_skill() {
  # $1 = 提取出来的正文文件
  local dir="$SKILLS_HOME/$DESIGN_SKILL_NAME" tmpfile existed custom
  if [ -L "$dir" ] || [ -L "$dir/SKILL.md" ]; then
    echo "   ! 未安装 ${DESIGN_SKILL_NAME}：${dir} 是符号链接，拒绝跟随写入。" >&2
    return 0
  fi
  if [ -e "$dir" ] && [ ! -d "$dir" ]; then
    echo "   ! 未安装 ${DESIGN_SKILL_NAME}：${dir} 已存在且不是目录。" >&2
    return 0
  fi
  if custom="$(design_skill_custom_path)"; then
    echo "   ! 未安装 ${DESIGN_SKILL_NAME}：${custom} 是自定义同名技能，未覆盖。" >&2
    return 0
  fi
  DESIGN_SKILL_READY=1
  mkdir -p "$dir"
  tmpfile="$(mktemp "$dir/.SKILL.XXXXXX")"
  printf -- '---\nname: %s\ndescription: "%s"\n---\n\n%s\n\n' \
    "$DESIGN_SKILL_NAME" "$DESIGN_SKILL_DESC" "$DESIGN_SKILL_MARKER" > "$tmpfile"
  cat "$1" >> "$tmpfile"
  existed=0
  [ -f "$dir/SKILL.md" ] && existed=1
  if [ "$existed" = "1" ] && cmp -s "$tmpfile" "$dir/SKILL.md"; then
    rm -f "$tmpfile"
    echo "   ✓ ${DESIGN_SKILL_NAME} 已存在且一致，跳过"
    return 0
  fi
  mv -f "$tmpfile" "$dir/SKILL.md"
  if [ "$existed" = "1" ]; then
    echo "   ✓ ${DESIGN_SKILL_NAME} 已更新：$dir/SKILL.md"
  else
    echo "   ✓ ${DESIGN_SKILL_NAME} 已安装到 $dir/SKILL.md"
  fi
}

# ---- ztocc-design 配套文件：静态检查器 + 官方 logo ------------------------
# 目标相对路径|仓库内相对路径（来源规则同 bundle：本地有就用本地，否则走镜像）
DESIGN_ASSETS="check.mjs|design/ztocc/check.mjs
report.mjs|design/ztocc/report.mjs
AI-RULES.md|design/ztocc/AI-RULES.md
brand/jt-logo.png|design/ztocc/assets/brand/jt-logo.png
brand/jt-favicon.ico|design/ztocc/assets/brand/jt-favicon.ico
brand/my-logo@2x.png|design/ztocc/assets/brand/my-logo@2x.png
brand/my-favicon.ico|design/ztocc/assets/brand/my-favicon.ico
brand/ztocc-logo.png|design/ztocc/assets/brand/ztocc-logo.png
brand/ztocc-favicon.ico|design/ztocc/assets/brand/ztocc-favicon.ico"

install_design_assets() {
  local line target source
  echo "→ 装 ztocc-design 配套文件（静态检查器 + 报告渲染 + 官方 logo）"
  while IFS='|' read -r target source; do
    if [ -n "$target" ]; then install_asset "$target" "$source"; fi
  done <<< "$DESIGN_ASSETS"
}

asset_fail() {
  echo "   ! 没装上 $1：$2（ZTOCC 静态检查 / 官方 logo 暂不可用，重跑本脚本可补装）" >&2
}

install_asset() {
  # $1 目标相对路径  $2 仓库内相对路径
  local rel="$1" source="$2" dir="$SKILLS_HOME/$DESIGN_SKILL_NAME" target tmp="" src part
  target="$dir/$rel"
  if [ -L "$target" ]; then
    echo "   ! 跳过 ${rel}（符号链接）" >&2
    return 0
  fi
  if [ -n "$HERE" ] && [ -f "$HERE/$source" ]; then
    src="$HERE/$source"
  else
    src="$(mktemp)"
    tmp="$src"
    if ! fetch_asset "$src" "$source"; then
      rm -f "$src"
      asset_fail "$rel" "所有下载源都失败"
      return 0
    fi
  fi
  if ! asset_valid "$src" "$rel"; then
    [ -z "$tmp" ] || rm -f "$tmp"
    asset_fail "$rel" "内容校验不通过"
    return 0
  fi
  if [ -f "$target" ] && cmp -s "$src" "$target"; then
    [ -z "$tmp" ] || rm -f "$tmp"
    echo "   ✓ ${rel} 已存在且一致"
    return 0
  fi
  mkdir -p "$(dirname "$target")"
  part="$(mktemp "$(dirname "$target")/.asset.XXXXXX")"
  if cp "$src" "$part" && mv -f "$part" "$target"; then
    echo "   ✓ ${rel} 已装到 $target"
  else
    rm -f "$part"
    asset_fail "$rel" "写入失败"
  fi
  [ -z "$tmp" ] || rm -f "$tmp"
}

fetch_asset() {
  # $1 输出文件  $2 仓库内相对路径；下载且内容校验通过才算成功
  local out="$1" rel="$2" m url
  for m in $(build_mirrors); do
    PATH_IN_REPO="$rel"
    url="$(url_$m)"
    if curl -fsSL --connect-timeout 8 --max-time 60 "$url" -o "$out" 2>/dev/null && asset_valid "$out" "$rel"; then
      return 0
    fi
  done
  return 1
}

asset_valid() {
  # $1 文件  $2 目标相对路径
  case "$2" in
    # .mjs 按名字认内容：check.mjs 是检查器，report.mjs 是报告渲染器
    *.mjs)
      case "$2" in
        *report.mjs) grep -qF 'pmskill-report' "$1" ;;
        *) grep -qF 'ZTOCC 设计体系检查' "$1" ;;
      esac ;;
    *.md)  head -1 "$1" | grep -qF '# ZTOCC UI 规则' ;;
    *.png|*.ico)
      # 按魔数认，不按扩展名：仓库里的 jt-favicon.ico 实际是 PNG
      case "$(head -c 8 "$1" | od -An -tx1 | tr -d ' \n')" in
        89504e470d0a1a0a|00000100*) return 0 ;;
      esac
      return 1 ;;
    *) return 1 ;;
  esac
}

# ---- bundle 静态校验 ------------------------------------------------------
display_name() {
  # 收尾打印用包里的 displayName：PM 看到的是 uier / cher，不是内部 id
  "$JS" -e '
    const manifest = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8")).manifest;
    process.stdout.write(manifest.displayName || "");
  ' "$1"
}

validate_bundle() {
  "$JS" -e '
    const fs = require("fs");
    let bundle;
    try { bundle = JSON.parse(fs.readFileSync(process.argv[1], "utf8")); }
    catch (e) { console.error(`✗ bundle 不是合法 JSON：${e.message}`); process.exit(2); }
    const manifest = bundle && bundle.manifest;
    if (!manifest || typeof manifest !== "object") { console.error("✗ bundle 缺少 manifest"); process.exit(2); }
    if (manifest.id !== process.argv[2]) { console.error(`✗ bundle 的 id 是 ${manifest.id}，与期望的 ${process.argv[2]} 不符`); process.exit(2); }
    if (manifest.version !== process.argv[3]) { console.error(`✗ bundle 的版本是 ${manifest.version}，与期望的 ${process.argv[3]} 不符`); process.exit(2); }
  ' "$1" "$2" "$3"
}

# ---- 定位 -----------------------------------------------------------------
SELF="${BASH_SOURCE[0]:-}"
if [ -n "$SELF" ] && [ -f "$SELF" ]; then
  HERE="$(cd "$(dirname "$SELF")" && pwd)"
else
  HERE=""
fi

# ---- 依赖 -----------------------------------------------------------------
# 缺前置的机器走不到安装，把 README「从零到能用」清单直接打出来，照做就能回来重跑
print_prereqs() {
  cat <<'EOF'
还差前置，照着做（每步都有自查）：
  1) node -v                      # 没版本号就装 https://nodejs.org
  2) opencode --version           # 没装就先装 OpenCode V2
  3) bunx oh-my-opencode-slim@latest install
     bunx oh-my-opencode-slim marketplace status
  4) 回来重跑：curl -fsSL https://pmskill.ztocc.work/install.sh | bash
  5) command -v ego-browser       # uier 做真实页面检查需要 ego lite（Eaglet 浏览器）
EOF
}

if ! command -v node >/dev/null 2>&1 && ! command -v bunx >/dev/null 2>&1 && ! command -v npx >/dev/null 2>&1; then
  print_prereqs
  exit 2
fi
# opencode 本身是这些 agent 的运行环境，缺了装完也用不了：直接停
if ! command -v opencode >/dev/null 2>&1; then
  echo "✗ 先装 OpenCode V2（opencode --version 没有输出），装好后重跑本脚本。" >&2
  exit 2
fi

if [ -z "$CLI" ]; then
  if command -v bunx >/dev/null 2>&1; then
    CLI="bunx oh-my-opencode-slim"
  elif command -v npx >/dev/null 2>&1; then
    CLI="npx oh-my-opencode-slim"
  else
    print_prereqs
    exit 2
  fi
fi
if command -v node >/dev/null 2>&1; then
  JS=node
elif command -v bun >/dev/null 2>&1; then
  JS=bun
else
  print_prereqs
  exit 2
fi

echo "→ npm 源：$NPM_REGISTRY"
echo "→ 使用 CLI：$CLI"

# preset 缺失时用官方初始化命令补建，整个脚本最多试一次
PRESET_READY=0

enable_failed() {
  echo "✗ 包已安装，但启用失败；没有动其他项目的配置。" >&2
  echo "  自动建 preset 之后 enable 仍然失败，通常是账号权限或网络问题。" >&2
  echo "  把上面的输出发给我们；或者先跑 \`$CLI install\`，再重跑本脚本。" >&2
}

TMP="$(mktemp -d)"

# ---- 单个 agent 的安装 ----------------------------------------------------
install_agent() {
  local agent="$1" id latest version bundle path_in_repo cur list verify name
  agent_id "$agent" || return 1
  id="$ID"; latest="$LATEST"
  version="${VERSION:-$latest}"

  # 版本号只接受 x.y.z，挡掉 ../ 与查询串
  if ! printf '%s' "$version" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
    echo "✗ 版本号 ${version} 不是 x.y.z 格式（例如 1.1.1），未做任何改动。" >&2
    return 1
  fi

  echo
  echo "== ${id}@${version} =="
  path_in_repo="packages/${agent}/${version}.json"
  PATH_IN_REPO="$path_in_repo"
  if [ -n "$HERE" ] && [ -f "$HERE/$path_in_repo" ]; then
    bundle="$HERE/$path_in_repo"
    echo "→ 使用本地 bundle：$bundle"
  else
    bundle="$TMP/${agent}-${version}.json"
    echo "→ 下载 bundle（镜像优先）"
    fetch_bundle "$bundle" "$agent" "$version" || return 1
  fi

  echo "→ 校验 bundle"
  validate_bundle "$bundle" "$id" "$version" || return 1

  if [ "$agent" = "uier" ]; then
    DESIGN_BLOCK="$(mktemp)"
    if extract_design_block "$DESIGN_BLOCK" "$bundle" "$version"; then
      :
    else
      local block_status=$?
      rm -f "$DESIGN_BLOCK"
      DESIGN_BLOCK=""
      if [ "$block_status" != "3" ]; then
        echo "✗ bundle 里的设计体系标记不完整，未做任何改动。" >&2
        return 1
      fi
    fi
    ensure_skills || return 1
    # 双保险：不依赖 ensure_skills 内部实现，装 uier 就必须两个技能都在
    require_skills || return 1
  fi

  # 读取失败不能当成「未安装」，否则会覆盖读不出来的旧记录
  # 直接写文件，不经 shell 变量：CLI 输出里可能带控制字符，变量中转会破坏 JSON
  list_file="$TMP/list-${agent}.json"
  if ! $CLI marketplace list > "$list_file" 2>/dev/null; then
    echo "✗ 无法读取已安装列表，未做任何改动。" >&2
    return 1
  fi
  cur="$("$JS" -e '
    const fs = require("fs");
    const list = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));
    const hit = list.find((item) => item.manifest.id === process.argv[2]);
    if (hit) process.stdout.write(hit.manifest.version);
  ' "$list_file" "$id")"

  if [ -z "$cur" ]; then
    echo "→ 导入（首次安装 ${id}@${version}）"
    quiet_run "$TMP/import-${agent}.json" $CLI marketplace import "$bundle" || return 1
  elif [ "$cur" = "$version" ]; then
    echo "→ 已安装 ${id}@${cur}：同版本按幂等导入"
    quiet_run "$TMP/import-${agent}.json" $CLI marketplace import "$bundle" || return 1
  else
    echo "→ 切换版本 ${id}：${cur} → ${version}"
    quiet_run "$TMP/import-${agent}.json" $CLI marketplace update-file "$bundle" || return 1
  fi
  echo "   ✓ ${id}@${version} 已导入"

  echo "→ 启用（用户级，所有项目可用）"
  if ! quiet_run "$TMP/enable-${agent}.log" $CLI marketplace enable "$id" --user; then
    if [ "$PRESET_READY" = "1" ]; then
      enable_failed
      return 1
    fi
    PRESET_READY=1
    echo "→ 用户配置里还没有 preset，先用 \`$CLI install\` 建默认 preset（官方初始化命令，只建一次）"
    # install 自身失败不能让 set -e 杀掉脚本，下面重试 enable 决定成败
    # --no-tui：脚本里不能弹交互提示（star 仓库的提问会一直等输入）
    preset_timeout="${PMSKILL_PRESET_TIMEOUT:-180}"
    preset_status=0
    with_timeout "$preset_timeout" $CLI install --no-tui >"$TMP/preset-${agent}.log" 2>&1 || preset_status=$?
    if [ "$preset_status" -ge 128 ]; then
      # perl alarm 杀进程是 128+SIGALRM；超时后没有 preset，再 enable 也没有意义
      echo "✗ 自动建 preset 超时（${preset_timeout} 秒）：网络或本地 CLI 卡住，重跑或手动 \`$CLI install\`。" >&2
      return 1
    fi
    if ! quiet_run "$TMP/enable-${agent}.log" $CLI marketplace enable "$id" --user; then
      enable_failed
      return 1
    fi
    echo "  ! preset 已按官方默认建好（openai 模型）；如果当前账号用不了，请在会话里换一个模型"
  fi

  echo "→ 校验"
  verify_file="$TMP/verify-${agent}.json"
  if ! $CLI marketplace verify "$id" > "$verify_file" 2>&1; then
    cat "$verify_file" >&2
    echo "✗ verify 未通过：已安装的包不合法，安装未确认成功。" >&2
    return 1
  fi
  cat "$verify_file"

  echo "→ 状态"
  status_file="$TMP/status-${agent}.json"
  if ! $CLI marketplace status > "$status_file" 2>/dev/null; then
    echo "✗ marketplace status 报告问题（退出码非 0），安装未确认成功。" >&2
    return 1
  fi
  "$JS" -e '
    const fs = require("fs");
    const status = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));
    const [id, version, verifyPath] = process.argv.slice(2);
    const verified = (JSON.parse(fs.readFileSync(verifyPath, "utf8")) || [])[0] || {};
    const observed = (status.verifications || []).find((item) => item.id === id);
    const problems = [];
    if (verified.id !== id || verified.valid !== true || verified.version !== version)
      problems.push(`verify 结果与目标不符：期望 ${id}@${version}，实际 ${verified.id}@${verified.version ?? "?"} valid=${verified.valid}`);
    if (!(status.desiredPackageIds || []).includes(id))
      problems.push(`${id} 已安装但没有在用户配置里启用`);
    if (!observed || observed.valid !== true || observed.version !== version)
      problems.push(`status 里的版本或校验不符：${observed ? `${observed.version} valid=${observed.valid}` : "缺少该包"}`);
    if (problems.length) {
      problems.forEach((problem) => console.error(`✗ ${problem}`));
      process.exit(2);
    }
    console.log(`   ✓ ${id}@${version} 已启用，verify 通过`);
  ' "$TMP/status-${agent}.json" "$id" "$version" "$verify_file" || return 1

  if [ "$agent" = "uier" ] && [ -n "$DESIGN_BLOCK" ]; then
    DESIGN_SKILL_READY=0
    install_design_skill "$DESIGN_BLOCK" || return 1
    rm -f "$DESIGN_BLOCK"
    DESIGN_BLOCK=""
    if [ "$DESIGN_SKILL_READY" = "1" ]; then install_design_assets; fi
  fi

  if [ "$agent" = "uier" ]; then
    warm_engine
  fi

  # 顺序按安装顺序，同名只留一次
  name="$(display_name "$bundle")"
  case " $NAMES " in
    *" ${name:-$agent} "*) ;;
    *) NAMES="$NAMES ${name:-$agent}" ;;
  esac
}

INSTALLED=""
NAMES=""
for agent in $OCR_AGENT; do
  install_agent "$agent" || exit 1
  INSTALLED="$INSTALLED $agent"
done

MODEL_NOTE=""
if printf '%s' "$INSTALLED" | grep -qw uier; then
  agent_id uier
  UIER_VERSION="${VERSION:-$LATEST}"
  MODEL_SOURCE="$("$JS" -e '
    const manifest = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8")).manifest;
    process.stdout.write((manifest.model && manifest.model.source) || "未声明");
  ' "$TMP/uier-${UIER_VERSION}.json" 2>/dev/null || echo "未声明")"
  # 本地 bundle 路径优先；上面下载路径不成立时退回本地文件
  for candidate in "$HERE/packages/uier/${UIER_VERSION}.json" "$TMP/uier-${UIER_VERSION}.json"; do
    [ -f "$candidate" ] && MODEL_SOURCE="$("$JS" -e '
      const manifest = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8")).manifest;
      process.stdout.write((manifest.model && manifest.model.source) || "未声明");
    ' "$candidate")" && break
  done
  if [ "$MODEL_SOURCE" = "session" ]; then
    MODEL_NOTE="uier 模型默认继承当前会话（model.source = session）；需要图像能力时，自己在会话里选支持图片的模型。"
  else
    MODEL_NOTE="uier 模型由包清单固定（model.source = ${MODEL_SOURCE}），不是继承会话；脚本不替你改模型。"
  fi
  MODEL_NOTE="${MODEL_NOTE}
uier 点名才启动：说「设计 / 改」会写代码，说「校验」只读。"
fi

EGO_NOTE=""
if printf '%s' "$INSTALLED" | grep -qw uier; then
  if command -v ego-browser >/dev/null 2>&1; then
    EGO_NOTE="ego-browser：已装，uier 可以做真实页面检查。"
  else
    EGO_NOTE="! 没装 ego-browser：需要先装 ego lite（Eaglet 浏览器，自带 ego-browser 命令行）；装好后 \`command -v ego-browser\` 有输出即可。没装时 uier 只能做静态检查，真实页面会标未验证。"
  fi
fi

EXAMPLES=""
if printf '%s' "$INSTALLED" | grep -qw uier; then
  EXAMPLES="  用 uier 改订单列表页的筛选区，补上分页"
fi
if printf '%s' "$INSTALLED" | grep -qw cher; then
  EXAMPLES="${EXAMPLES:+$EXAMPLES
}  用 cher 审这次改动"
fi
if printf '%s' "$INSTALLED" | grep -qw prder; then
  EXAMPLES="${EXAMPLES:+$EXAMPLES
}  用 prder 写「订单导入」的 PRD 和原型"
fi

cat <<EOF

装好了。重启 opencode 后，agent 列表里会多出：${NAMES}

试一次：
${EXAMPLES}
${MODEL_NOTE}
${EGO_NOTE}

卸载：
  $CLI marketplace uninstall cher/cher --global
  $CLI marketplace uninstall cher/uier --global
  $CLI marketplace uninstall cher/prder --global
EOF