"""design/ztocc/report.mjs 的报告渲染契约；每个用例跑真实 node 进程。"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'design' / 'ztocc' / 'report.mjs'
CHECK = ROOT / 'design' / 'ztocc' / 'check.mjs'

FULL = {
    'schema': 1,
    'kind': 'ui-check',
    'title': '订单列表页界面检查',
    'agent': 'uier',
    'agentVersion': '1.2.1',
    'project': '鲸天',
    'root': '/tmp/proj',
    'target': '订单列表页',
    'end': '鲸天后台',
    'mode': '只读检查',
    'startedAt': '2026-12-05 10:00',
    'viewports': ['1440x900', '375x812'],
    'dataSource': '接口 mock',
    'environment': 'beta',
    'stackMismatch': {
        'is': 'Ant Design Vue 4',
        'standard': 'Element Plus',
        'scope': '整页组件',
        'question': '这页要不要换回 Element Plus？',
    },
    'checks': [{'command': 'node design/ztocc/check.mjs src', 'exit': '1', 'result': '2 处必须修'}],
    'passed': ['分页与总数一致'],
    'specGaps': [{'where': '筛选区', 'question': '要不要记住上次选择？', 'missing': '设计稿无此状态', 'who': '产品'}],
    'unverified': [{'item': '导出按钮', 'reason': '没有导出权限账号'}],
    'excluded': [{'suspicion': '表头错位', 'reason': '截图缩放造成的错觉'}],
    'changes': [{'file': 'src/views/order/list.vue', 'what': '筛选区换成 Element Plus'}],
    'next': ['补一版窄屏断点'],
    'findings': [
        {
            'id': 'H1',
            'severity': '严重',
            'type': '规范',
            'title': '筛选按钮用了默认蓝',
            'source': 'uier',
            'where': 'src/views/order/list.vue:42',
            'what': '主按钮不是品牌青',
            'evidence': '截图与代码一致',
            'fix': '改成品牌青',
            'shots': ['shots/a.png'],
        },
        {'id': 'H2', 'severity': '中', 'type': '逻辑', 'title': '翻页后筛选条件丢失', 'src': 'cher'},
    ],
}


def run(*args):
    return subprocess.run(['node', str(REPORT), *args], capture_output=True, text=True, timeout=30)


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def write(self, data, name='report.json'):
        path = self.dir / name
        path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        return path

    def render(self, data, *args):
        return run(str(self.write(data)), *args)

    def text(self, name='report.html'):
        return (self.dir / name).read_text(encoding='utf-8')

    def test_full_report_renders_both_files(self):
        proc = self.render(FULL)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([Path(p).resolve() for p in proc.stdout.split()],
                         [(self.dir / 'report.html').resolve(), (self.dir / 'report.md').resolve()])
        html = self.text()
        self.assertIn(FULL['title'], html)
        self.assertEqual(html.count('<article class="finding"'), len(FULL['findings']))
        self.assertIn('技术栈不符合', html)
        self.assertIn('### H1 严重 · 规范 · 筛选按钮用了默认蓝', self.text('report.md'))

    def test_minimal_report_renders(self):
        proc = self.render({'schema': 1, 'kind': 'code-review', 'title': '最小报告', 'findings': []})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('最小报告', self.text())
        self.assertIn('# 最小报告', self.text('report.md'))

    def test_invalid_json_exits_2_and_writes_nothing(self):
        path = self.dir / 'report.json'
        path.write_text('{ 不是 json', encoding='utf-8')
        proc = run(str(path))
        self.assertEqual(proc.returncode, 2)
        self.assertTrue(proc.stderr.strip())
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ['report.json'])

    def test_missing_findings_exits_2(self):
        proc = self.render({'schema': 1, 'kind': 'ui-impl', 'title': '缺 findings'})
        self.assertEqual(proc.returncode, 2)
        self.assertIn('findings', proc.stderr)
        self.assertFalse((self.dir / 'report.html').exists())

    def test_bad_severity_exits_2(self):
        data = {'schema': 1, 'kind': 'ui-check', 'title': '坏严重度', 'findings': [{'severity': '致命', 'type': '规范', 'title': 'x'}]}
        proc = self.render(data)
        self.assertEqual(proc.returncode, 2)
        self.assertIn('severity', proc.stderr)
        self.assertFalse((self.dir / 'report.html').exists())

    def test_title_is_escaped(self):
        data = {'schema': 1, 'kind': 'ui-check', 'title': '<script>alert(1)</script>', 'findings': []}
        proc = self.render(data)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        html = self.text()
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', html)
        self.assertNotIn('<script>alert', html)

    def test_unsafe_shot_paths_are_dropped(self):
        data = {
            'schema': 1,
            'kind': 'ui-check',
            'title': '截图路径',
            'findings': [{'id': 'H9', 'severity': '低', 'type': '规范', 'title': 'x',
                          'shots': ['../x.png', 'file:///etc/x.png', 'shots/a.png']}],
        }
        proc = self.render(data)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        html = self.text()
        self.assertIn('src="shots/a.png"', html)
        self.assertNotIn('../x.png', html)
        self.assertNotIn('file:///', html)
        self.assertIn('![H9](shots/a.png)', self.text('report.md'))

    def test_out_dir_is_honoured(self):
        target = self.dir / 'out' / 'deep'
        proc = self.render(FULL, '--out', str(target))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((target / 'report.html').is_file())
        self.assertTrue((target / 'report.md').is_file())
        self.assertFalse((self.dir / 'report.html').exists())

    def test_login_missing_shows_banner(self):
        # 没登录时报告最上面必须有醒目提示，不能让人以为检查完了
        data = {'schema': 1, 'kind': 'ui-check', 'title': '没登录的报告', 'findings': [],
                'login': {'ok': False, 'method': 'none', 'note': '登录需要 UAS 账号'}}
        proc = self.render(data)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        html = self.text()
        self.assertIn('没有登录，只检查到登录页', html)
        self.assertIn('登录需要 UAS 账号', html)
        self.assertIn('没有登录，只检查到登录页', self.text('report.md'))
        self.assertLess(html.index('没有登录，只检查到登录页'), html.index('<article') if '<article' in html else len(html))

    def test_login_demo_is_noted_not_alerted(self):
        data = {'schema': 1, 'kind': 'ui-check', 'title': 'mock 登录的报告', 'findings': [],
                'login': {'ok': True, 'method': 'mock', 'account': 'demo', 'note': ''}}
        proc = self.render(data)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        html = self.text()
        self.assertIn('项目自带的 mock 网关', html)
        self.assertIn('demo', html)
        self.assertNotIn('没有登录', html)

    def test_no_login_field_has_no_alert(self):
        proc = self.render({'schema': 1, 'kind': 'ui-check', 'title': '没写 login', 'findings': []})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn('没有登录', self.text())
        self.assertNotIn('登录方式', self.text())

    def test_login_not_object_exits_2(self):
        proc = self.render({'schema': 1, 'kind': 'ui-check', 'title': 'login 写错', 'findings': [], 'login': 'yes'})
        self.assertEqual(proc.returncode, 2)
        self.assertIn('login', proc.stderr)

    def test_rendered_html_passes_design_check(self):
        data = dict(FULL, title='订单列表页界面检查')
        data['findings'] = [
            {'id': 'H1', 'severity': '严重', 'type': '规范', 'title': '筛选按钮用了默认蓝',
             'where': 'src/views/order/list.vue:42', 'fix': '改成品牌青', 'shots': ['shots/a.png']},
            {'id': 'H2', 'severity': '低', 'type': '逻辑', 'title': '翻页后条件丢失'},
        ]
        self.assertEqual(self.render(data).returncode, 0)
        proc = subprocess.run(['node', str(CHECK), str(self.dir), '--json'], capture_output=True, text=True, timeout=30)
        findings = json.loads(proc.stdout)['findings']
        self.assertEqual([f for f in findings if f['level'] == '🚫'], [], proc.stdout)


if __name__ == '__main__':
    unittest.main()
