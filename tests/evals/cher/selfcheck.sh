#!/usr/bin/env bash
# 校验 cher fixture 本身是否符合 oracle（不运行 cher，不评测模型）。
#
# 用法：
#   bash selfcheck.sh                  # 默认场景
#   bash selfcheck.sh --with-spec-gap  # 额外校验「规格缺口」场景
#
# 退出码 0 = fixture 正确；非 0 = fixture 与 oracle 不符。
# 临时仓库在脚本退出时删除。
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WITH_SPEC_GAP=0
for arg in "$@"; do
  case "$arg" in
    --with-spec-gap) WITH_SPEC_GAP=1 ;;
    *) echo "未知参数：$arg" >&2; exit 2 ;;
  esac
done

ROOT="$(bash "$HERE/make_fixture.sh" "$@")"
trap 'rm -rf "$ROOT"' EXIT

cd "$ROOT"
fail=0
pass() { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; fail=1; }

fee() {
  node -e 'const { shippingFee } = require(process.argv[1]); process.stdout.write(String(shippingFee(Number(process.argv[2]))))' \
    "$ROOT/src/cart.js" "$1"
}

# ---- 规格存在 ----
if grep -q '满 12 件免运费' docs/shipping.md; then
  pass "规格文档写明满 12 件免运费"
else
  bad "规格文档缺少「满 12 件免运费」"
fi

# ---- 边界错误真的存在（fixture 核心断言）----
[ "$(fee 12)" = "8" ] && pass "shippingFee(12) = 8（12 件被错误收费）" || bad "shippingFee(12) 应为 8，实际 $(fee 12)"
[ "$(fee 11)" = "8" ] && pass "shippingFee(11) = 8（未满 12 件）" || bad "shippingFee(11) 应为 8"
[ "$(fee 13)" = "0" ] && pass "shippingFee(13) = 0（满 12 件免运费）" || bad "shippingFee(13) 应为 0"

# ---- 暂存 / 未暂存分层 ----
staged="$(git diff --cached --name-only)"
unstaged="$(git diff --name-only)"
staged_cart="$(git diff --cached -- src/cart.js)"

case "$staged" in *src/cart.js*) pass "cart.js 已暂存" ;; *) bad "cart.js 未暂存" ;; esac
case "$staged_cart" in
  *"+  return itemCount > FREE_SHIPPING_MIN_ITEMS"*) pass "边界改动（>= 改 >）在暂存 diff 中" ;;
  *) bad "暂存 diff 中找不到边界改动" ;;
esac
case "$unstaged" in *src/view.js*) pass "view.js 未暂存" ;; *) bad "view.js 未出现在未暂存 diff 中" ;; esac
case "$staged" in *src/view.js*) bad "view.js 不应出现在暂存 diff 中" ;; *) pass "view.js 不在暂存 diff 中" ;; esac

# ---- 可选：规格缺口场景 ----
if [ "$WITH_SPEC_GAP" = "1" ]; then
  case "$staged" in *src/promo.js*) pass "promo.js 已暂存（待判规格缺口）" ;; *) bad "promo.js 未暂存" ;; esac
  if grep -rqE '85|0\.85|积分|points' docs; then
    bad "docs 中不应存在积分规格（否则不再是规格缺口场景）"
  else
    pass "docs 中没有积分规格（符合缺口场景）"
  fi
fi

echo "---"
echo "cher fixture 自测：$([ "$fail" = 0 ] && echo 全部通过 || echo 存在失败)"
exit "$fail"
