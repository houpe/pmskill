"""design/ztocc/check.mjs 的只读静态检查契约；每个用例跑真实 node 进程。"""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / 'design' / 'ztocc' / 'check.mjs'


def run(*args):
    return subprocess.run(['node', str(CHECK), *args], capture_output=True, text=True, timeout=20)


def report(*args):
    proc = run(*args, '--json')
    return proc, json.loads(proc.stdout)


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, body):
        path = self.dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding='utf-8')
        return path

    def test_clean_sample_passes(self):
        self.write('ok.css', '.card { color: #00BEBE; font-size: 14px; padding: 8px 16px; transition: color 0.2s; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual((data['scanned'], data['total']), (1, 0))
        self.assertIn('未发现违规项', run(str(self.dir)).stdout)

    def test_severe_rules_exit_1(self):
        self.write('bad.css', 'a { color: #409EFF; font-size: 10px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertEqual({f['rule'] for f in data['findings']}, {'banned-blue', 'tiny-font'})
        self.assertTrue(all(f['level'] == '🚫' for f in data['findings']))

    def test_spinner_exception(self):
        self.write('spin.css', '.loading .spinner { border-color: #00B9B9; animation: rotate 1s infinite; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_warning_only_exits_0(self):
        self.write('warn.css', 'a { padding: 10px 12px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([(f['rule'], f['level']) for f in data['findings']], [('odd-spacing', '⚠️')])

    def test_ms_transition_is_measured(self):
        self.write('slow.css', 'a { transition: all 500ms; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([f['rule'] for f in data['findings']], ['slow-motion'])

    def test_stroke_reset_is_not_flagged(self):
        self.write('icon.css', '.icon { stroke-width: 0; }\n')
        self.assertEqual(report(str(self.dir))[0].returncode, 0)
        self.write('icon.css', '.icon { stroke: 1px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [f['rule'] for f in data['findings']]), (1, ['icon-stroke']))

    def test_token_declarations_are_exempt(self):
        self.write('tokens.css', '--color-ztocc-web-footer: #00b9b9;\n--brand: #409EFF;\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('banned-blue', 2)])

    def test_selector_on_own_line_keeps_context(self):
        # `{` 独占一行时，上一条选择器不能带到新规则上（否则 .spinner 的豁免会漏掉 .bad）
        self.write('sel.css', '.spinner {\n  color: red;\n}\n.bad\n{\n  stroke: 1px;\n}\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [f['rule'] for f in data['findings']]), (1, ['icon-stroke']), proc.stdout)

    def test_inline_block_comment_is_ignored(self):
        # 注释里的旧值不是代码
        self.write('c1.css', '.card { color: #00BEBE; } /* 旧值 #409EFF */\n')
        self.assertEqual(report(str(self.dir))[1]['total'], 0)

    def test_code_after_inline_block_comment_is_scanned(self):
        # 注释在行首时，后面的真代码仍要扫
        self.write('c2.css', '/* 注释 */ .a { color: #409EFF; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([f['rule'] for f in data['findings']], ['banned-blue'], proc.stdout)

    def test_line_comment_is_ignored(self):
        # SCSS 行内 // 注释；url(http://) 里的 // 不能被误切
        self.write('c3.css', '.a { color: #00BEBE; } // 旧 #409EFF\n.b { background: url(http://x/y.png); }\n')
        self.assertEqual(report(str(self.dir))[1]['total'], 0)

    def test_card_shadow_across_lines(self):
        # .el-card 与 box-shadow 不在同一行是最常见写法
        self.write('card.css', '.el-card {\n  background: #fff;\n  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);\n}\n')
        proc, data = report(str(self.dir))
        self.assertEqual([f['rule'] for f in data['findings']], ['card-shadow'], proc.stdout)

    def test_multi_value_transition_takes_longest(self):
        # 多值 transition 只看第一个会漏掉真正慢的那个
        self.write('multi.css', '.a { transition: color 0.2s, transform 500ms; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([f['rule'] for f in data['findings']], ['slow-motion'], proc.stdout)

    def test_missing_target_exits_2(self):
        proc = run(str(self.dir / 'nope.css'))
        self.assertEqual(proc.returncode, 2)
        self.assertIn('无法读取', proc.stderr)
        self.assertEqual(proc.stdout, '')

    def test_empty_input_exits_2(self):
        self.write('readme.md', '# 没有可扫描文件\n')
        proc = run(str(self.dir))
        self.assertEqual(proc.returncode, 2)
        self.assertIn('没有可扫描的文件', proc.stderr)
        self.assertEqual(proc.stdout, '')

    def test_capture_dirs_are_skipped(self):
        self.write('ok.css', 'a { color: #00BEBE; }\n')
        self.write('raw/bad.css', 'a { color: #409EFF; }\n')
        self.write('screenshots/bad.css', 'a { font-size: 10px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['scanned'], data['total']), (0, 1, 0), proc.stdout)

    def test_symlink_does_not_escape(self):
        scan = self.dir / 'scan'
        scan.mkdir()
        (scan / 'ok.css').write_text('a { color: #00BEBE; }\n', encoding='utf-8')
        with tempfile.TemporaryDirectory() as outside_dir:
            outside = Path(outside_dir, 'outside.css')
            outside.write_text('a { color: #409EFF; }\n', encoding='utf-8')
            link = scan / 'esc.css'
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest('当前平台不支持 symlink')
            proc, data = report(str(scan))
            self.assertEqual((proc.returncode, data['scanned'], data['total']), (0, 1, 0), proc.stdout)

    def test_target_symlink_exits_2(self):
        real = self.write('real.css', 'a { color: #409EFF; }\n')
        link = self.dir / 'link.css'
        try:
            link.symlink_to(real)
        except (OSError, NotImplementedError):
            self.skipTest('当前平台不支持 symlink')
        proc = run(str(link))
        self.assertEqual(proc.returncode, 2, proc.stdout)
        self.assertIn('符号链接', proc.stderr)
        self.assertEqual(proc.stdout, '')

    def test_symlinked_ancestor_is_scanned(self):
        self.write('real/ok.css', 'a { color: #00BEBE; }\n')
        alias = self.dir / 'alias'
        try:
            alias.symlink_to(self.dir / 'real', target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('当前平台不支持 symlink')
        proc, data = report(str(alias / 'ok.css'))  # 末级是普通文件，祖先只是别名
        self.assertEqual((proc.returncode, data['scanned'], data['total']), (0, 1, 0), proc.stdout)

    def test_fifo_does_not_hang(self):
        self.write('ok.css', 'a { color: #00BEBE; }\n')
        fifo = self.dir / 'pipe.css'
        try:
            os.mkfifo(fifo)
        except (AttributeError, OSError):
            self.skipTest('当前平台不支持 mkfifo')
        proc, data = report(str(self.dir))  # run() 自带 20s 超时，卡住即失败
        self.assertEqual((proc.returncode, data['scanned'], data['total']), (0, 1, 0), proc.stdout)
        self.assertEqual(run(str(fifo)).returncode, 2)

    @unittest.skipIf(os.geteuid() == 0, 'root 无视文件权限')
    def test_unreadable_file_exits_2(self):
        path = self.write('locked.css', 'a { color: #00BEBE; }\n')
        path.chmod(0o000)
        self.addCleanup(path.chmod, 0o644)
        proc = run(str(path))
        self.assertEqual(proc.returncode, 2)
        self.assertIn('无法读取', proc.stderr)


if __name__ == '__main__':
    unittest.main()
