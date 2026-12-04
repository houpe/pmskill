#!/usr/bin/env python3
"""从 src/template.html 生成两份固定页：fixture（含问题写法）与 fixture.clean（全合规）。

模板里每处差异用成对标记包住，标记独占一行：

    <!--flaw:S1,U3--> ... <!--ENDMARK-->
    <!--ok:S1,U3-->   ... <!--ENDMARK-->
    /*flaw:S4*/       ... /*ENDMARK*/

flaw 模式只保留 flaw 段，ok 模式只保留 ok 段；标记行本身一律删除，
所以生成物里看不到任何标记或注释。产物是确定性的，连跑两次逐字节相同。

用法：python3 tests/evals/ztocc-list/build.py
"""
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TEMPLATE = HERE / "src" / "template.html"
LOGO = REPO / "design" / "ztocc" / "assets" / "brand" / "jt-logo.png"

START = re.compile(r"^\s*(?:<!--|/\*)\s*(flaw|ok):[\w,]+\s*(?:-->|\*/)\s*$")
END = re.compile(r"^\s*(?:<!--|/\*)\s*ENDMARK\s*(?:-->|\*/)\s*$")
FORBIDDEN = re.compile(r"bug|埋点|oracle|<!--|/\*", re.I)


def render(lines, mode):
    out, keep = [], None
    for line in lines:
        if START.match(line):
            if keep is not None:
                sys.exit("标记嵌套：" + line.strip())
            keep = START.match(line).group(1) == mode
            continue
        if END.match(line):
            if keep is None:
                sys.exit("多余的结束标记：" + line.strip())
            keep = None
            continue
        if keep is not False:
            out.append(line)
    if keep is not None:
        sys.exit("标记未闭合")
    return "".join(out)


def main():
    text = TEMPLATE.read_text(encoding="utf-8")
    for mode, folder in (("flaw", "fixture"), ("ok", "fixture.clean")):
        html = render(text.splitlines(True), mode)
        if FORBIDDEN.search(html):
            sys.exit(f"{folder} 生成物仍含标记或注释")
        target = HERE / folder
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(html, encoding="utf-8")
        shutil.copyfile(LOGO, target / "jt-logo.png")
        print(f"{target.relative_to(REPO)}/index.html  {len(html)} 字节")


if __name__ == "__main__":
    main()
