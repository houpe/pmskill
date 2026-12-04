#!/usr/bin/env bash
# 安装本仓库的 agent 到本机的 oh-my-opencode-slim marketplace
#
# 本地运行：  ./install.sh                     装 cher（默认）
#             OCR_AGENT=uier ./install.sh          装 uier
# 远程运行：  curl -fsSL https://cdn.jsdelivr.net/gh/houpe/pmskill@main/install.sh | bash
#             curl -fsSL https://cdn.jsdelivr.net/gh/houpe/pmskill@main/install.sh | OCR_AGENT=uier bash
#
# 可用环境变量：
#   OCR_AGENT=cher|uier      要装的 agent（默认 cher）
#   VERSION=1.0.5        指定版本（默认取该 agent 的最新版）
#   MIRROR=jsdelivr|gitmirror|ghfast|github   强制使用某个下载源
#   NPM_REGISTRY=...     覆盖 npm 源（默认 npmmirror）
#   CLI="npx oh-my-opencode-slim"             换用 npx 而不是 bunx（不设则 bunx 优先、自动回退 npx）
#   SKILLS_HOME=...      uier 依赖的 skill 装到哪（默认 OpenCode 配置目录下的 skills）
# 注意：macOS 自带的 bash 3.2 会把紧跟在 $变量 后面的中文字符并进变量名（报 unbound variable）。
# 变量后面挨着中文或全角标点时，一律写 ${变量}。
set -euo pipefail

OCR_AGENT="${OCR_AGENT:-cher}"
case "$OCR_AGENT" in
  cher) ID="cher/cher"; LATEST="1.0.5" ;;
  uier) ID="cher/uier"; LATEST="1.0.4" ;;
  *) echo "未知的 OCR_AGENT：${OCR_AGENT}（可选 cher、uier）" >&2; exit 1 ;;
esac
VERSION="${VERSION:-$LATEST}"
REPO="${REPO:-houpe/pmskill}"
BRANCH="${BRANCH:-main}"
PATH_IN_REPO="packages/${OCR_AGENT}/${VERSION}.json"

# ---- npm 源：默认走国内镜像 ----------------------------------------------
NPM_REGISTRY="${NPM_REGISTRY:-https://registry.npmmirror.com}"
export npm_config_registry="$NPM_REGISTRY"
CLI="${CLI:-}"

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
SKILLS_HOME="${SKILLS_HOME:-${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}/skills}"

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

# ---- uier 内联的 ztocc 设计体系 -------------------------------------------
# bundle 的 prompt 里用标记块内联了 DESIGN.md 正文；装 uier 时落成 ztocc-design 技能。
# 只落独立正文（静态检查器/整套资源是可选项），不联网、不加 marketplace 必需技能、不改 preset。
DESIGN_SKILL_NAME="ztocc-design"
DESIGN_SKILL_MARKER="<!-- generated by oh-my-opencode-slim uier install: ztocc-design -->"
DESIGN_SKILL_DESC="ZTOCC（中通冷链）产品界面设计体系与验收依据：官网、鲸天、客户平台、小程序。设计、实现或验收界面时先读。"
TMP=""
DESIGN_BLOCK=""
DESIGN_TMPFILE=""

cleanup() {
  [ -z "${TMP}" ] || rm -rf "$TMP"
  [ -z "${DESIGN_BLOCK}" ] || rm -f "$DESIGN_BLOCK"
  [ -z "${DESIGN_TMPFILE}" ] || rm -f "$DESIGN_TMPFILE"
}
trap cleanup EXIT

extract_design_block() {
  # $1 = 输出文件；0=有块 3=已发布 1.0.0 无标记（唯一兼容） 2=读取失败或标记畸形
  # 带标记块的新版必须恰好一个非空 start/end 且 start 在前：缺块、重复、倒序都算坏包。
  "$JS" -e '
    const fs = require("fs");
    let prompt;
    try { prompt = JSON.parse(fs.readFileSync(process.argv[1], "utf8")).manifest.prompt; }
    catch (error) { console.error(`✗ 读取 bundle 失败：${error.message}`); process.exit(2); }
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
  ' "$BUNDLE" "$1" "$VERSION"
}

design_skill_custom_path() {
  # 兼容目录里已存在的同名技能；只有带生成标记的才算我们的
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
  # $1 = 已提取的正文；调用点必须在 CLI 验包/状态成功之后
  local dir="$SKILLS_HOME/$DESIGN_SKILL_NAME"
  local custom tmpfile existed
  if [ -L "$dir" ] || [ -L "$dir/SKILL.md" ]; then
    echo "   ! 未安装 ${DESIGN_SKILL_NAME}：${dir} 是符号链接，拒绝跟随写入。" >&2
    return 0
  fi
  if [ -e "$dir" ] && [ ! -d "$dir" ]; then
    echo "   ! 未安装 ${DESIGN_SKILL_NAME}：${dir} 已存在且不是目录，未覆盖。" >&2
    return 0
  fi
  if custom="$(design_skill_custom_path)"; then
    echo "   ! 未安装 ${DESIGN_SKILL_NAME}：${custom} 已有同名自定义技能，未覆盖。" >&2
    return 0
  fi
  mkdir -p "$dir"
  tmpfile="$(mktemp "$dir/.SKILL.md.XXXXXX")"
  DESIGN_TMPFILE="$tmpfile"
  {
    printf -- '---\nname: %s\ndescription: "%s"\n---\n\n%s\n' \
      "$DESIGN_SKILL_NAME" "$DESIGN_SKILL_DESC" "$DESIGN_SKILL_MARKER"
    cat "$1"
  } > "$tmpfile"
  existed=0
  if [ -f "$dir/SKILL.md" ]; then existed=1; fi
  if [ "$existed" = "1" ] && cmp -s "$tmpfile" "$dir/SKILL.md"; then
    rm -f "$tmpfile"
    DESIGN_TMPFILE=""
    echo "   ✓ ${DESIGN_SKILL_NAME} 已存在且一致，跳过"
    return 0
  fi
  # 同盘 mv：要么整份新内容生效，要么旧文件保持原样
  mv -f "$tmpfile" "$dir/SKILL.md"
  DESIGN_TMPFILE=""
  if [ "$existed" = "1" ]; then
    echo "   ✓ ${DESIGN_SKILL_NAME} 已更新：${dir}/SKILL.md（内容有变化）"
  else
    echo "   ✓ ${DESIGN_SKILL_NAME} 已安装到 ${dir}/SKILL.md（未加入 marketplace 必需技能，未改 preset 权限）"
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
  BUNDLE="$TMP/${VERSION}.json"
  echo "→ 下载 bundle（镜像优先）"
  fetch_bundle "$BUNDLE"
fi

# ---- 依赖检查 ------------------------------------------------------------
if [ -z "$CLI" ]; then
  if command -v bunx >/dev/null 2>&1; then
    CLI="bunx oh-my-opencode-slim"
  elif command -v npx >/dev/null 2>&1; then
    CLI="npx oh-my-opencode-slim"
  else
    echo "缺少 bunx 和 npx。装 bun：https://bun.sh  或装 Node.js" >&2
    exit 1
  fi
fi
if command -v node >/dev/null 2>&1; then
  JS=node
elif command -v bun >/dev/null 2>&1; then
  JS=bun
else
  echo "找不到 node 或 bun，无法校验 bundle。" >&2
  exit 1
fi
echo "→ npm 源：$NPM_REGISTRY"
echo "→ 使用 CLI：$CLI"

# ---- bundle 静态校验 ------------------------------------------------------
# 只查 JSON、manifest、id/version；完整 schema 由 CLI 的 import/update-file 再校验。
# 先查再动 store，损坏包不会走到任何删除/覆盖。
validate_bundle() {
  "$JS" -e '
    const fs = require("fs");
    let bundle;
    try { bundle = JSON.parse(fs.readFileSync(process.argv[1], "utf8")); }
    catch (error) { console.error(`✗ bundle 不是合法 JSON：${error.message}`); process.exit(2); }
    const manifest = bundle && bundle.manifest;
    if (!manifest || typeof manifest !== "object") { console.error("✗ bundle 缺少 manifest"); process.exit(2); }
    if (manifest.id !== process.argv[2]) { console.error(`✗ bundle 的 id 是 ${manifest.id}，与期望的 ${process.argv[2]} 不符`); process.exit(2); }
    if (manifest.version !== process.argv[3]) { console.error(`✗ bundle 的版本是 ${manifest.version}，与期望的 ${process.argv[3]} 不符`); process.exit(2); }
  ' "$BUNDLE" "$ID" "$VERSION"
}

# ---- 安装 ----------------------------------------------------------------
# 不预先卸载任何 ID：import 同版本幂等，update-file 的版本高低和冲突全交给 CLI 判定。
echo "→ 校验 bundle"
validate_bundle

# ---- uier 的 skill 依赖 ---------------------------------------------------
# 先在写 registry 之前提取并校验设计块：新包标记畸形直接失败，旧包无标记则跳过。
WARM_ENGINE=0
if [ "$OCR_AGENT" = "uier" ]; then
  DESIGN_BLOCK="$(mktemp)"
  if extract_design_block "$DESIGN_BLOCK"; then
    :
  else
    block_status=$?
    rm -f "$DESIGN_BLOCK"
    DESIGN_BLOCK=""
    if [ "$block_status" != "3" ]; then
      echo "✗ bundle 里的设计体系标记不完整，未做任何改动。" >&2
      exit 1
    fi
  fi
  ensure_skills
fi

# 读取失败不能当成「未安装」，否则会覆盖掉读不出来的旧记录
if ! LIST="$($CLI marketplace list)"; then
  echo "✗ 无法读取已安装列表，未做任何改动。" >&2
  exit 1
fi
CUR="$(printf '%s' "$LIST" | "$JS" -e '
  const list = JSON.parse(require("fs").readFileSync(0, "utf8"));
  const hit = list.find((item) => item.manifest.id === process.argv[1]);
  if (hit) process.stdout.write(hit.manifest.version);
' "$ID")"

if [ -z "$CUR" ]; then
  echo "→ 导入（首次安装 ${ID}@${VERSION}）"
  $CLI marketplace import "$BUNDLE"
elif [ "$CUR" = "$VERSION" ]; then
  echo "→ 已安装 ${ID}@${CUR}：同版本按幂等导入（同版本不同内容由 CLI 报冲突，旧版保留）"
  $CLI marketplace import "$BUNDLE"
else
  echo "→ 切换版本 ${ID}：${CUR} → ${VERSION}（由 CLI 判定升级或拒绝，失败不改旧版）"
  $CLI marketplace update-file "$BUNDLE"
fi

echo "→ 启用（用户级，所有项目可用）"
if ! $CLI marketplace enable "$ID" --user; then
  echo "✗ 包已安装，但启用失败；没有动其他项目的配置。" >&2
  echo "  marketplace 启用前要求用户配置里已有 preset（oh-my-opencode-slim 的前置条件）。" >&2
  echo "  先建好 preset 再重跑本脚本（脚本不替你选 preset）：$CLI install" >&2
  exit 1
fi

echo "→ 校验"
if ! VERIFY="$($CLI marketplace verify "$ID")"; then
  printf '%s\n' "$VERIFY" >&2
  echo "✗ verify 未通过：已安装的包不合法，安装未确认成功。" >&2
  exit 1
fi
printf '%s\n' "$VERIFY"

echo "→ 状态"
if ! STATUS="$($CLI marketplace status)"; then
  printf '%s\n' "$STATUS" >&2
  echo "✗ marketplace status 报告问题（退出码非 0），安装未确认成功。" >&2
  exit 1
fi
printf '%s\n' "$STATUS" | "$JS" -e '
  const status = JSON.parse(require("fs").readFileSync(0, "utf8"));
  const [id, version, verifyJson] = process.argv.slice(1);
  const verified = (JSON.parse(verifyJson) || [])[0] || {};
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
' "$ID" "$VERSION" "$VERIFY"

# 只有验包和状态都成功后才落设计技能：任何失败都不动已有的 ztocc-design
if [ -n "$DESIGN_BLOCK" ]; then
  install_design_skill "$DESIGN_BLOCK"
  rm -f "$DESIGN_BLOCK"
  DESIGN_BLOCK=""
fi

# 引擎下载可能很慢，放在最后：包已经装好，这一步卡住可以直接中断
if [ "$WARM_ENGINE" = "1" ]; then
  warm_engine
fi

AGENT_NAME="$OCR_AGENT"
if [ "$OCR_AGENT" = "uier" ]; then AGENT_DISPLAY="UIer"; else AGENT_DISPLAY="CSer"; fi
AGENT_ID="$ID"
AGENT_CLI="$CLI"
if [ "$OCR_AGENT" = "uier" ]; then
  TRY_HINT="用 uier 校验订单列表页的筛选区改动"
  MODEL_SOURCE="$("$JS" -e '
    const manifest = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8")).manifest;
    process.stdout.write((manifest.model && manifest.model.source) || "未声明");
  ' "$BUNDLE")"
  if [ "$MODEL_SOURCE" = "session" ]; then
    MODEL_NOTE="模型默认继承当前会话（model.source = session）；需要图像能力时，自己在会话里选支持图片的模型，脚本不替你选。"
  else
    MODEL_NOTE="模型由包清单固定（model.source = ${MODEL_SOURCE}），不是继承会话；脚本不替你改模型。"
  fi
  EXTRA_HINT="
uier 点名才启动，依赖 ui-ux-pro-max 和 impeccable 两个 skill（上面已装好）。
${MODEL_NOTE}
图像不可用时，UIer 只把截图标成「未验证」，不会假装看过。
"
else
  TRY_HINT="用 cher 审 feature/x 分支相对 main 的改动"
  EXTRA_HINT="
旧 ID cher/ocr-reviewer 本脚本不会自动全局卸载；确认没有项目还在用它之后，再手动执行：
  $AGENT_CLI marketplace uninstall cher/ocr-reviewer --global
"
fi

cat <<EOF

装好了。重启 opencode 后，agent 列表里会多出 ${AGENT_DISPLAY}（调用名 ${AGENT_NAME}）。

试一次：
  $TRY_HINT
$EXTRA_HINT
卸载：
  $AGENT_CLI marketplace uninstall $AGENT_ID --global
EOF
