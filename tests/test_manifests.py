"""检查实际发布清单；模型输出另用 tests/evals 里的样例验证。"""
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def latest(agent):
    versions = (ROOT / 'packages' / agent).glob('*.json')
    path = max(versions, key=lambda p: tuple(map(int, p.stem.split('.'))))
    return json.loads(path.read_text(encoding='utf-8'))['manifest']


def bundle_text():
    guide = (ROOT / 'DESIGN.md').read_text(encoding='utf-8')
    start, end = '<!-- bundle:start -->', '<!-- bundle:end -->'
    return guide.split(start, 1)[1].split(end, 1)[0]


class ManifestTests(unittest.TestCase):
    def test_inherit_session(self):
        for agent in ('cher', 'uier', 'prder'):
            with self.subTest(agent=agent):
                self.assertEqual(latest(agent)['model'], {'source': 'session'})

    def test_ztocc_reference_ships_with_uier(self):
        # A marketplace install has no access to this repo's DESIGN.md.
        prompt = latest('uier')['prompt']
        for host in ('ztocc.com/home', 'jt.ztocc.com/dashboard', 'my.ztocc.com/'):
            self.assertTrue(host in prompt, f'安装包里找不到实测来源 {host}')
        guide = (ROOT / 'DESIGN.md').read_text(encoding='utf-8')
        start, end = '<!-- bundle:start -->', '<!-- bundle:end -->'
        for text in (guide, prompt):
            self.assertEqual(text.count(start), 1)
            self.assertEqual(text.count(end), 1)
        reference = guide.split(start, 1)[1].split(end, 1)[0].strip()
        self.assertEqual(prompt.split(start, 1)[1].split(end, 1)[0].strip(), reference)

    def test_reference_covers_authenticated_products(self):
        # A login-only bundle offers no usable reference for either order table.
        prompt = latest('uier')['prompt']
        for item in ('/app/#/scanning/manage', '/#/logisticsTracking/orderInquiry',
                     'el-table-v2', '#4ED5CC'):
            with self.subTest(item=item):
                self.assertTrue(item in prompt, f'分发给 agent 的规则缺少 {item}')

    def test_uier_requires_name(self):
        routes = latest('uier')['routing']['delegateWhen']
        self.assertTrue(routes)
        for route in routes:
            self.assertRegex(route.lower(), r'\buser\b.*\bnam(?:e|es|ed)\b.*\buier\b')

    def test_no_preset_result(self):
        prompt = latest('uier')['prompt']
        self.assertFalse('改动文件新增 0 个' in prompt, '不能预设类型检查的结果')

    def test_review_both_layers(self):
        prompt = latest('cher')['prompt']
        self.assertTrue('diff --cached' in prompt, '工作区审查不能只看未暂存改动')
        self.assertFalse('才动手，且只修' in prompt, '只读审查不能兼任修复')

    def test_mobile_reference_ships(self):
        # 小程序是独立体系：入仓的是目标值和现状标注，不是桌面端缩放。
        root = ROOT / 'design' / 'ztocc' / 'mobile'
        tokens = json.loads((root / 'ztocc-tokens.mobile.json').read_text(encoding='utf-8'))
        css = (root / 'globals.mobile.css').read_text(encoding='utf-8')
        self.assertEqual(tokens['brand']['canonical'], '#00BEBE')
        self.assertEqual(tokens['color']['bg']['page'], '#F2F2F2')
        self.assertIn('#00BEBE', tokens['brand']['canonicalNote'])
        self.assertIn('--ztocc-bg-page: #F5F5F5', css)
        self.assertIn('--ztocc-h-button: 88rpx', css)
        self.assertIn('env(safe-area-inset-bottom)', css)
        for path in root.iterdir():
            if path.is_file():
                text = path.read_text(encoding='utf-8')
                self.assertNotRegex(text, r'/(?:Users|home)/', f'{path.name} 不能带个人绝对路径')
                self.assertNotIn('与 PC 权威值一致', text, f'{path.name} 与桌面 #00BEBE 的表述冲突')
        self.assertIn('有意差异', (root / 'ztocc-tokens.mobile.json').read_text(encoding='utf-8'))

    def test_mobile_rules_reach_agents(self):
        bundle = bundle_text()
        for item in ('uni-ui', '28rpx', '88rpx', '渐变 `270deg, #4ED5CC 0%, #00BEBE 100%`', '375'):
            with self.subTest(item=item):
                self.assertIn(item, bundle)

    def test_strict_unless_user_says_non_ztocc(self):
        # 默认从严：只有用户明说不是 ZTOCC 项目才放宽，自动判断不能自行放宽。
        bundle = bundle_text()
        self.assertIn('默认按 ZTOCC 规范从严核对', bundle)
        self.assertIn('只有用户明说「这不是 ZTOCC 项目」', bundle)
        self.assertIn('项目自身', bundle)
        self.assertIn('不因此放宽', bundle)

    def test_two_cyans_standard(self):
        # 青色以后台为准，只留淡青和深青两个；其余青都要在提示词里点名不合规。
        self.assertIn('青色只有两个', bundle_text())
        for agent in ('uier', 'cher'):
            prompt = latest(agent)['prompt']
            for item in ('#00BEBE', '#00263C', '#00B9B9', '#01BEBE', '#06B0B0', '#00DDDD',
                         '#004B64', '#1F2D3D'):
                self.assertIn(item, prompt, f'{agent} 提示词缺少青色标准 {item}')

    def test_icons_are_fill_not_stroke(self):
        # 图标配方曾写 24 网格描边，和 check.mjs 的 icon-stroke 规则自相矛盾。
        for agent in ('uier', 'cher'):
            prompt = latest(agent)['prompt']
            self.assertNotIn('stroke-width: 1.8', prompt)
            self.assertNotIn('24×24', prompt)
            self.assertIn('1024', prompt)

    def test_component_library_and_logo_required(self):
        for agent in ('uier', 'cher'):
            prompt = latest(agent)['prompt']
            for item in ('组件只用本端这套', 'Element Plus', 'el-table-v2', 'uni-ui',
                         'jt-logo.png', 'ztocc-logo.png', 'my-logo@2x.png', '180×40'):
                self.assertIn(item, prompt, f'{agent} 提示词缺少 {item}')

    def test_checker_path_ships(self):
        for agent in ('uier', 'cher'):
            prompt = latest(agent)['prompt']
            self.assertIn('skills/ztocc-design', prompt)
            self.assertIn('check.mjs', prompt, f'{agent} 提示词没有检查器路径')

    def test_stack_rule_ships(self):
        # 技术栈是硬规定：不是 Vue 3 + @zto/ztocc-ui / uni-app + uni-ui 就单列提醒并问要不要迁。
        bundle = bundle_text()
        for item in ('技术栈是硬规定', 'Vue 3 +', '@zto/ztocc-ui', 'uni-app + uni-ui',
                     '要不要迁到 Vue 3 + @zto/ztocc-ui', '手机端 H5'):
            self.assertIn(item, bundle, f'速查缺少技术栈规则 {item}')
        for agent in ('uier', 'cher'):
            self.assertIn('技术栈不符合', latest(agent)['prompt'], f'{agent} 提示词没有技术栈不符合')

    def test_report_is_written_to_disk(self):
        for agent in ('uier', 'cher'):
            prompt = latest(agent)['prompt']
            for item in ('ui-reports/', 'report.json', 'report.mjs', 'report.html', '!.gitignore'):
                self.assertIn(item, prompt, f'{agent} 提示词缺少落盘说明 {item}')

    def test_login_ladder_ships(self):
        # 登录：先用项目自带的演示办法，没有就请用户登录，都不行才标未验证并醒目提示。
        prompt = latest('uier')['prompt']
        for item in ('先找项目自带的登录办法', '请在浏览器里登录，登录后我继续', '不猜密码',
                     '本次没有登录，只检查到登录页', '"ok": false'):
            self.assertIn(item, prompt, f'uier 提示词缺少登录规则 {item}')

    def test_url_mode_and_masking_ship(self):
        # 评委卡点：给网址就能查；报告落盘前脱敏；带版本；修完再查。
        prompt = latest('uier')['prompt']
        for item in ('点名给的是网址', '不起服务、不读源码', '196****5555', '已脱敏', 'agentVersion',
                     'compare', '修完再查'):
            self.assertIn(item, prompt, f'uier 提示词缺少 {item}')
        for agent in ('uier', 'cher'):
            p = latest(agent)['prompt']
            for item in ('手机号保留前 3 后 4', '已脱敏', 'agentVersion', '严重 → 高 → 中 → 低'):
                self.assertIn(item, p, f'{agent} 提示词缺少 {item}')

    def test_display_names(self):
        self.assertEqual(latest('cher')['displayName'], 'cher')
        self.assertEqual(latest('uier')['displayName'], 'uier')
        self.assertEqual(latest('prder')['displayName'], 'prder')
        self.assertTrue(latest('cher')['prompt'].startswith('你是 cher'))
        self.assertTrue(latest('uier')['prompt'].startswith('你是 uier'))
        self.assertTrue(latest('prder')['prompt'].startswith('你是 prder'))

    def test_style_is_detected_not_requested(self):
        bundle = bundle_text()
        for item in ('自动判断', '移动端小程序', '后台管理', '官网'):
            self.assertIn(item, bundle)
        self.assertNotIn('先选产品', bundle)

    def test_uier_can_implement(self):
        manifest = latest('uier')
        for tool in ('write', 'edit'):
            self.assertIn(tool, manifest['tools'], f'uier 实现界面缺少 {tool} 工具')
        prompt = manifest['prompt']
        for item in ('设计', '实现', '自检', '分页', '图标', '组件'):
            self.assertIn(item, prompt, f'uier 提示词缺少 {item}')
        routes = ' '.join(manifest['routing']['delegateWhen']).lower()
        self.assertIn('design', routes)
        self.assertIn('modify', routes)

    def test_cher_reviews_ui_logic(self):
        prompt = latest('cher')['prompt']
        for item in ('UI 逻辑', '分页', '状态', '图标', '组件'):
            self.assertIn(item, prompt, f'cher 提示词缺少 UI 逻辑检查：{item}')

    def test_weight_field_not_int(self):
        prompt = latest('cher')['prompt']
        self.assertRegex(prompt, r'\| C6 \| 重量字段不得用 (?:int|整数)')
        self.assertIn('41 条', prompt)

    def test_invariant_count(self):
        prompt = latest('cher')['prompt']
        rows = re.findall(r'^\| ([A-I]\d+) \|', prompt, re.M)
        self.assertEqual(len(set(rows)), len(rows))
        for text in (prompt, (ROOT / 'README.md').read_text(encoding='utf-8')):
            counts = re.findall(r'(?:业务不变式[（ ]*(\d+) 条|(\d+) 条业务不变式)', text)
            self.assertEqual({int(a or b) for a, b in counts}, {len(rows)})
