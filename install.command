#!/bin/bash
# 双击入口：在 Finder 里双击即可安装，参数原样转给 install.sh
cd "$(dirname "$0")" || exit 1
if bash ./install.sh "$@"; then
  echo
  echo "装好了。回到 OpenCode，说一句：用 uier 检查这个页面"
  echo "也可以说：用 prder 写「订单导入」的 PRD 和原型"
  open https://pmskill.ztocc.work/ >/dev/null 2>&1 || true
else
  echo
  echo "安装没完成，把上面的输出发给技术同事"
  read -n 1 -r
  exit 1
fi
