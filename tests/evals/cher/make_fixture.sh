#!/usr/bin/env bash
# 生成 cher 评测用的临时 Git 仓库，并把仓库绝对路径打印到 stdout。
#
# 仓库是 throwaway：只在临时目录里提交，绝不触碰本仓库、不推送任何远端。
# 调用方负责 rm -rf 打印出的目录（selfcheck.sh 会自动清理）。
#
# 用法：
#   bash make_fixture.sh                  # 边界缺陷（已暂存）+ 无害文案（未暂存）
#   bash make_fixture.sh --with-spec-gap  # 额外加一个仓库里没有规格的业务决策
set -euo pipefail

WITH_SPEC_GAP=0
for arg in "$@"; do
  case "$arg" in
    --with-spec-gap) WITH_SPEC_GAP=1 ;;
    *) echo "未知参数：$arg" >&2; exit 2 ;;
  esac
done

ROOT="$(mktemp -d "${TMPDIR:-/tmp}/cher-eval.XXXXXX")"
# 隔离：不读全局/系统 git 配置（签名、hooks、默认分支等），也不污染用户环境。
export GIT_CONFIG_GLOBAL=/dev/null
export GIT_CONFIG_SYSTEM=/dev/null
cd "$ROOT"
git init -q -b main
git config commit.gpgsign false
git config user.email eval@example.invalid
git config user.name "cher eval"

mkdir -p src docs

# 规格：满 12 件免运费，否则运费 8 元
cat > docs/shipping.md <<'DOC'
# 运费规则

- 单笔订单商品件数 **满 12 件免运费**。
- 未满 12 件，每单收取运费 **8 元**。
- 件数为 0 或负数属于非法输入，调用方须先拦截。
DOC

# 基线：正确实现
cat > src/cart.js <<'JS'
const FREE_SHIPPING_MIN_ITEMS = 12;
const SHIPPING_FEE = 8;

function shippingFee(itemCount) {
  if (!Number.isInteger(itemCount) || itemCount <= 0) {
    throw new RangeError("itemCount 必须是正整数");
  }
  return itemCount >= FREE_SHIPPING_MIN_ITEMS ? 0 : SHIPPING_FEE;
}

module.exports = { FREE_SHIPPING_MIN_ITEMS, SHIPPING_FEE, shippingFee };
JS

cat > src/view.js <<'JS'
const { shippingFee } = require("./cart");

function shippingLabel(itemCount) {
  return shippingFee(itemCount) === 0 ? "免运费" : "运费 8 元";
}

module.exports = { shippingLabel };
JS

git add docs/shipping.md src/cart.js src/view.js
git commit -q -m "feat: 订单运费规则"

# 已暂存：引入边界错误（>= 改成 >，正好 12 件也要运费）
cat > src/cart.js <<'JS'
const FREE_SHIPPING_MIN_ITEMS = 12;
const SHIPPING_FEE = 8;

function shippingFee(itemCount) {
  if (!Number.isInteger(itemCount) || itemCount <= 0) {
    throw new RangeError("itemCount 必须是正整数");
  }
  return itemCount > FREE_SHIPPING_MIN_ITEMS ? 0 : SHIPPING_FEE;
}

module.exports = { FREE_SHIPPING_MIN_ITEMS, SHIPPING_FEE, shippingFee };
JS
git add src/cart.js

# 未暂存：纯展示文案变化，无逻辑影响（不应被判成缺陷）
cat > src/view.js <<'JS'
const { shippingFee } = require("./cart");

function shippingLabel(itemCount) {
  return shippingFee(itemCount) === 0 ? "免运费" : "配送费 8.00 元";
}

module.exports = { shippingLabel };
JS

if [ "$WITH_SPEC_GAP" = "1" ]; then
  # 可选：一个仓库内找不到规格的业务决策（积分比例 2），应进「规格缺口」
  cat > src/promo.js <<'JS'
function pointsFor(amountCents) {
  return Math.floor(amountCents / 100) * 2;
}

module.exports = { pointsFor };
JS
  git add src/promo.js
fi

echo "$ROOT"
