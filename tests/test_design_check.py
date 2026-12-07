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

    def test_other_cyans_are_brand_literals(self):
        # 青色只有两个：#00BEBE 与 #00263C，其余一律算偏差
        self.write('cyan.css', '.a { color: #06B0B0; }\n.b { background: #00DDDD; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('brand-literal', 1), ('brand-literal', 2)])

    def test_spinner_exception_only_covers_00b9b9(self):
        # spinner 例外只放行 #00B9B9，#06B0B0 在 spinner 上也照报
        self.write('spin2.css', '.spinner { color: #00B9B9; }\n.spinner { background: #06B0B0; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [(f['rule'], f['line']) for f in data['findings']]), (0, [('brand-literal', 2)]), proc.stdout)

    def test_dark_cyan_on_paint_property_is_flagged(self):
        # #004B64 / #1F2D3D 出现在背景、描边类属性上即非标深青
        self.write('dark.css', 'a { background: #004B64; }\n.sidebar { background-color: #1F2D3D; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('wrong-dark-cyan', 1), ('wrong-dark-cyan', 2)])

    def test_dark_cyan_as_text_color_is_allowed(self):
        # 深青当文字色不算（避免把深色文字误判）
        self.write('dark2.css', 'a { color: #1F2D3D; }\n')
        self.assertEqual(report(str(self.dir))[1]['total'], 0)

    def test_stray_cyans_in_range_are_brand_literals(self):
        # 评委实测：非标准青（区间内）必须报，不再只认四个字面量
        self.write('stray.css', '.a { color: #159a91; }\n.b { color: #19a099; }\n.c { color: #0f5e57; }\n.d { color: #1f8a70; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('brand-literal', n) for n in (1, 2, 3, 4)])
        self.assertIn('#159a91', data['findings'][0]['message'])

    def test_whitelisted_cyans_are_not_literals(self):
        self.write('okcyan.css', '.a { color: #00BEBE; }\n.b { background: #00263C; }\n.c { background: #4ED5CC; }\n.d { background: #E8FFFB; }\n.e { color: #00999E; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_cyan_rgb_is_literal_but_var_and_grays_are_not(self):
        self.write('mix.css', '.a { background: rgb(21,154,145); }\n.b { color: var(--brand); }\n.c { background: #FAFAFA; }\n.d { color: #303133; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('brand-literal', 1)], proc.stdout)

    def test_brand_literal_dark_cyan_advises_deep_cyan(self):
        # 深色命中（L<0.3）多用于文字墨色，不能建议改成亮青
        self.write('ink.css', '--drp-text-ink: #1e3431;\n--drp-primary: #159a91;\n.a { background: #0f5e57; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('brand-literal', 1), ('brand-literal', 2), ('brand-literal', 3)])
        dark, light, mid = [f['message'] for f in data['findings']]
        self.assertIn('#1e3431', dark)
        self.assertIn('#00263C', dark)
        self.assertIn('文字墨色', dark)
        self.assertIn('#00BEBE', light)
        self.assertNotIn('文字墨色', light)
        self.assertIn('#00263C', mid)

    def test_foreign_ui_lib_in_package_json(self):
        self.write('package.json', '{\n  "dependencies": {\n    "ant-design-vue": "^4.0.0",\n    "element-plus": "^2.7.0"\n  }\n}\n')
        proc, data = report(str(self.dir / 'package.json'))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('foreign-ui-lib', 3)])

    def test_element_plus_only_package_json_passes(self):
        self.write('package.json', '{"devDependencies": {"element-plus": "^2.7.0"}}\n')
        self.assertEqual(report(str(self.dir / 'package.json'))[1]['total'], 0)

    def test_directory_root_package_json_is_scanned(self):
        # 目录根上的 package.json 一并扫；子目录里的不找（只看这一层）
        self.write('ok.css', 'a { color: #00BEBE; }\n')
        self.write('package.json', '{"dependencies": {"vant": "^4.0.0"}}\n')
        self.write('sub/package.json', '{"dependencies": {"antd": "^5.0.0"}}\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['scanned'], [f['rule'] for f in data['findings']]), (0, 2, ['foreign-ui-lib']), proc.stdout)

    def test_handwritten_html_reports_stack_mismatch(self):
        # 手写 HTML 页面：ZTOCC 标准栈是 Vue 3 + Element Plus，需提醒是否迁移
        self.write('index.html', '<div class="a"></div>\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([(f['rule'], f['level'], f['line']) for f in data['findings']], [('stack-mismatch', '⚠️', 1)], proc.stdout)
        self.assertIn('手写 HTML', data['findings'][0]['message'])

    def test_vendor_vue_and_element_plus_passes(self):
        # public/vendor 内置 Vue + Element Plus 也是合规栈，package.json 里没有 vue
        self.write('index.html', '<script src="vendor/vue/vue.global.prod.js"></script>\n<script src="vendor/element-plus/index.full.min.js"></script>\n')
        self.write('package.json', '{"dependencies": {"ztocc-lib": "^1.0.0"}}\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_vue_project_with_element_plus_passes(self):
        self.write('package.json', '{"dependencies": {"vue": "^3.4.0", "element-plus": "^2.7.0"}}\n')
        self.write('src/a.vue', '<template><el-button>OK</el-button></template>\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_vue_project_with_ztocc_ui_passes(self):
        self.write('package.json', '{"dependencies": {"vue": "^3.4.0", "@zto/ztocc-ui": "0.2.7"}}\n')
        self.write('src/main.ts', 'import ZtoccUi from "@zto/ztocc-ui";\nimport "@zto/ztocc-ui/dist/style.css";\napp.use(ZtoccUi);\n')
        self.write('src/a.vue', '<template><z-button>OK</z-button></template>\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_ztocc_ui_missing_plugin_and_style(self):
        self.write('package.json', '{"dependencies": {"vue": "^3.4.0", "@zto/ztocc-ui": "0.2.7"}}\n')
        self.write('src/a.vue', '<template><z-button>OK</z-button></template>\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertEqual({f['rule'] for f in data['findings']}, {'ztocc-ui-plugin', 'ztocc-ui-style'})

    def test_ztocc_ui_unscoped_package_is_flagged(self):
        self.write('package.json', '{"dependencies": {"vue": "^3.4.0", "element-plus": "^2.7.0", "ztocc-ui": "0.2.7"}}\n')
        self.write('src/a.vue', '<template><z-button>OK</z-button></template>\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertEqual([f['rule'] for f in data['findings']], ['ztocc-ui-scope'])

    def test_ztocc_ui_phecda_alias_passes(self):
        self.write('package.json', '{"dependencies": {"vue": "^3.4.0", "@zto/ztocc-ui": "0.2.7"}}\n')
        self.write('src/main.ts', 'import zui from "zui";\nimport "zui/dist/style.css";\napp.use(zui);\n')
        self.write('src/a.vue', '<template><z-button>OK</z-button></template>\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_react_project_reports_stack_mismatch(self):
        self.write('package.json', '{"dependencies": {"react": "^18.0.0"}}\n')
        self.write('index.html', '<div id="root"></div>\n')
        self.write('src/app.jsx', 'export default () => null;\n')
        proc, data = report(str(self.dir))
        stack = [f for f in data['findings'] if f['rule'] == 'stack-mismatch']
        self.assertEqual((proc.returncode, len(stack)), (0, 1), proc.stdout)
        self.assertIn('react', stack[0]['message'])

    def test_parent_package_json_supplies_deps(self):
        # 目标只是子目录时，依赖从上层 package.json 找（只读依赖，不扫它）
        self.write('package.json', '{"dependencies": {"vue": "^3.4.0", "element-plus": "^2.7.0"}}\n')
        page = self.write('pages/index.html', '<div></div>\n')
        proc, data = report(str(page.parent))
        self.assertEqual((proc.returncode, data['scanned'], data['total']), (0, 1, 0), proc.stdout)

    def test_css_only_skips_stack_rule(self):
        self.write('a.css', 'a { color: #00BEBE; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_other_json_files_still_exit_2(self):
        proc = run(str(self.write('foo.json', '{"dependencies": {"antd": "^5.0.0"}}\n')))
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, '')

    def test_warning_only_exits_0(self):
        self.write('warn.css', 'a { padding: 10px 12px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([(f['rule'], f['level']) for f in data['findings']], [('odd-spacing', '⚠️')])

    def test_by_rule_top_lists_top_files(self):
        # 命中量大时要知道改哪几个文件：top 按次数降序取前 3
        self.write('a.css', '.x { padding: 3px; }\n' * 3)
        self.write('b.css', '.y { padding: 5px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        top = data['summary']['byRule']['odd-spacing']['top']
        self.assertEqual((top[0]['count'], top[1]['count']), (3, 1))
        self.assertTrue(top[0]['file'].endswith('a.css'))
        self.assertTrue(top[1]['file'].endswith('b.css'))
        self.assertIn('a.css×3', run(str(self.dir)).stdout)

    def test_absolute_target_reports_paths_relative_to_target_root(self):
        # 在别的目录里用绝对路径扫：路径按目标根算，研发能直接 grep（不是 ../../Users/…）
        self.write('src/style/tokens.scss', '.x { padding: 3px; }\n')
        with tempfile.TemporaryDirectory() as elsewhere:
            proc = subprocess.run(['node', str(CHECK), str(self.dir), '--json'],
                                  capture_output=True, text=True, timeout=20, cwd=elsewhere)
        data = json.loads(proc.stdout)
        files = [f['file'] for f in data['findings']]
        self.assertEqual((proc.returncode, files), (0, ['src/style/tokens.scss']), proc.stdout)
        for file in files:
            self.assertFalse(file.startswith('..'), file)
            self.assertTrue(file.startswith('src/'), file)
        top = data['summary']['byRule']['odd-spacing']['top']
        self.assertEqual([t['file'] for t in top], ['src/style/tokens.scss'])

    def test_letter_spacing_inside_rotate_block_is_exempt(self):
        # 旋转飘带常配 letter-spacing 做装饰，transform: rotate 同块放行
        self.write('ribbon.css', '.r { transform: rotate(45deg); letter-spacing: 4px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_letter_spacing_five_lines_after_rotate_is_exempt(self):
        # 旋转飘带里 rotate 与 letter-spacing 常常隔几行（司机项目 App.vue 隔 5 行）
        body = ".ribbon {\n  transform: rotate(45deg);\n  color: red;\n  font-size: 12px;\n  opacity: .8;\n  width: 10px;\n  letter-spacing: 4px;\n}\n"
        self.write('ribbon7.css', body)
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_letter_spacing_without_rotate_still_reports(self):
        self.write('ls.css', '.t { letter-spacing: 4px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([(f['rule'], f['level']) for f in data['findings']], [('letter-spacing', '🚫')], proc.stdout)

    def test_odd_spacing_skips_custom_property_declarations(self):
        # 组件变量 --track-padding 不是布局间距
        self.write('sp.css', '.x { --pure-segmented-track-padding: 2px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_odd_spacing_still_reports_real_padding(self):
        self.write('sp2.css', '.x { padding: 13px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([f['rule'] for f in data['findings']], ['odd-spacing'], proc.stdout)

    def test_wxss_is_scanned_and_rpx_converted(self):
        # 1rpx = 0.5px：13rpx = 6.5px 非 4 倍数；24rpx = 12px 字号合格
        self.write('mp/index.wxss', '.card {\n  padding: 13rpx;\n  font-size: 24rpx;\n}\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [f['rule'] for f in data['findings']]), (0, ['odd-spacing']), proc.stdout)
        self.assertIn('13rpx', data['findings'][0]['message'])

    def test_rpx_font_below_12px_is_tiny(self):
        self.write('package.json', '{"dependencies": {"vue": "^3.4.0", "element-plus": "^2.7.0"}}\n')
        self.write('page.vue', '<style scoped>\n.t {\n  font-size: 20rpx;\n}\n.u {\n  font-size: 24rpx;\n}\n</style>\n')
        proc, data = report(str(self.dir))
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('tiny-font', 3)], proc.stdout)
        self.assertIn('20rpx', data['findings'][0]['message'])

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

    def test_bg_drift_only_reports_page_containers(self):
        # 页面底色规则只管页面级容器；组件自己的灰底（禁用态色块等）不是页面底色
        self.write('bg.css', '.tag-disabled{background:#F0F2F5}\nbody{background:#F0F2F5}\n#console-body{background:#F9F9F9}\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [f['line'] for f in data['findings']]), (0, [2, 3]), proc.stdout)

    def test_bg_drift_component_gray_is_not_reported(self):
        self.write('bg2.css', '.tag-disabled { background: #F0F2F5; }\n')
        self.assertEqual(report(str(self.dir))[1]['total'], 0)

    def test_bg_drift_inside_media_still_reports(self):
        # @media 包一层的 body 仍是页面底色
        self.write('bg3.css', '@media (min-width: 768px) {\n  body { background: #F9F9F9; }\n}\n')
        proc, data = report(str(self.dir))
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('bg-drift', 2)], proc.stdout)

    def test_element_blue_as_rgb_is_banned(self):
        # rgb() 与 #RRGGBB 是同一个颜色，规则不能只认十六进制
        self.write('rgb.css', 'a { color: rgb(64,158,255); }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [f['rule'] for f in data['findings']]), (1, ['banned-blue']), proc.stdout)
        self.assertIn('rgb(64,158,255)', data['findings'][0]['snippet'])  # 原文保留

    def test_brand_cyan_as_rgb_is_brand_literal(self):
        self.write('rgb2.css', '.a { background: rgb(1,190,190); }\n.b { background: rgb(6,176,176); }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [f['rule'] for f in data['findings']]), (0, ['brand-literal', 'brand-literal']), proc.stdout)
        self.assertIn('#01BEBE', data['findings'][0]['message'])  # 报错信息给归一化值

    def test_dark_cyan_as_rgb_passes(self):
        self.write('rgb3.css', '.a { background: rgb(0,38,60); }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_space_separated_rgb_is_not_rewritten(self):
        # rgb(220 223 230 / 1) 是空格分隔新语法，不归一化、不崩、不误报
        self.write('rgb4.css', '.box { box-shadow: rgb(220 223 230 / 1) 0 0 0 1px inset; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_bg_drift_root_is_page_level(self):
        # :root 上的底色就是页面底色；组件选择器仍不判
        self.write('bg4.css', ':root { background: #F0F2F5; }\n.tag-disabled { background: #F0F2F5; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [(f['rule'], f['line']) for f in data['findings']]), (0, [('bg-drift', 1)]), proc.stdout)

    def test_bg_drift_reports_any_non_whitelisted_page_background(self):
        # 页面级底色：白名单以外一律报；组件自己的灰底仍不判
        self.write('bg5.css', 'body{background:#f2f7f4}\nbody{background:#F3F9FE}\n.tag-disabled{background:#F0F2F5}\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [f['line'] for f in data['findings']]), (0, [1]), proc.stdout)

    def test_bg_drift_dark_block_and_component_body_class_are_not_page(self):
        # 暗色主题块不在规范范围；选择器里含 body 字样的组件类不是页面级
        self.write('bg6.css', 'html.dark { background: #141414; }\n.some-body-panel { background: #F0F2F5; }\n[data-theme="dark"] body { background: #141414; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_bg_drift_app_and_containers_are_page_level(self):
        # # . 前没有 \b，旧的单词边界写法匹配不到 #app / .app-container
        self.write('bg7.css', '#app { background: #f2f7f4; }\n.app-container { background: #F3F9FE; }\n.page-container { background: #f2f7f4; }\n.layout-container { background: #f2f7f4; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('bg-drift', 1), ('bg-drift', 3), ('bg-drift', 4)], proc.stdout)

    def test_bg_drift_custom_property_named_canvas(self):
        # 页面画布常用自定义属性定义，值非白名单同样算底色漂移
        self.write('bg8.css', ':root { --drp-canvas: #f2f7f4; }\n:root { --ztocc-bg: #F3F9FE; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('bg-drift', 1)], proc.stdout)
        self.assertIn('--drp-canvas', data['findings'][0]['message'])

    def test_bg_drift_table_var_advises_table_gray(self):
        # 表头/行底色变量不是页面底色，应给表头灰收敛建议
        self.write('bg9.css', ':root { --drp-table-header-bg: #e7f1ec }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('bg-drift', 1)], proc.stdout)
        msg = data['findings'][0]['message']
        self.assertIn('#FAFAFA', msg)
        self.assertNotIn('业务页', msg)

    def test_ts_color_literal_is_scanned(self):
        # .ts/.js 也要扫颜色：CRM 的 store/modules/epTheme.ts 里 return "#409eff" 曾被漏掉
        self.write('src/store/epTheme.ts', 'export const theme = () => {\n  return "#409eff";\n};\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['scanned']), (1, 1), proc.stdout)
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('banned-blue', 2)], proc.stdout)

    def test_js_non_style_string_does_not_report_style_rules(self):
        # 脚本里字符串不是样式声明：只有颜色类规则在 .ts/.js 上跑，间距类不跑
        self.write('src/a.js', 'const x = "padding: 13px";\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_bg_drift_title_matches_hit_kind(self):
        # 表头/行命中不能顶着「页面底色」的标题，标题要按命中类型给
        self.write('bg13.css', ':root { --drp-table-header-bg: #e7f1ec; }\n:root { --drp-canvas: #f2f7f4; }\n')
        proc, data = report(str(self.dir))
        titles = [f['title'] for f in data['findings']]
        self.assertEqual([f['rule'] for f in data['findings']], ['bg-drift', 'bg-drift'], proc.stdout)
        self.assertIn('表头/行', titles[0])
        self.assertIn('页面底色', titles[1])

    def test_bg_drift_canvas_var_still_page_background(self):
        self.write('bg10.css', ':root { --drp-canvas: #f2f7f4 }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([f['rule'] for f in data['findings']], ['bg-drift'], proc.stdout)
        self.assertIn('业务页', data['findings'][0]['message'])

    def test_bg_drift_state_color_vars_are_not_page_background(self):
        # success/danger 等状态色变量不是页面底色，不能建议改成业务页浅底
        self.write('bg9.css', ':root { --driver-success-bg: #e8f5e9; }\n:root { --x-danger-bg: #ffd5d5; }\n:root { --pure-theme-content-bg: #f0f2f5; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_bg_drift_page_canvas_var_is_reported(self):
        self.write('bg10.css', ':root { --page-canvas: #f2f7f4; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('bg-drift', 1)], proc.stdout)
        self.assertIn('业务页', data['findings'][0]['message'])

    def test_bg_drift_table_token_boundary(self):
        # 表头/行底色按 token 边界：arrow 里的 row 不算表头；--x-table-ink 是文字色不是底色
        self.write('bg11.css', ':root { --drp-table-header-bg: #e7f1ec; }\n:root { --carousel-arrow-background: #151515; }\n:root { --drp-table-ink: #1e3431; }\n')
        proc, data = report(str(self.dir))
        hits = [(f['rule'], f['line']) for f in data['findings'] if f['rule'] == 'bg-drift']
        self.assertEqual((proc.returncode, hits), (0, [('bg-drift', 1)]), proc.stdout)
        self.assertIn('表头', data['findings'][0]['message'])

    def test_bg_drift_dark_theme_class_variants_are_skipped(self):
        # -dark 结尾的主题类、data-theme 都不是亮色规范范围
        self.write('bg12.css', 'html.driver-theme-dark { background: #141414; }\nhtml[data-theme="dark"] { background: #141414; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['total']), (0, 0), proc.stdout)

    def test_docs_and_third_party_css_are_skipped(self):
        # docs/ 是文档页；element-plus 这类产物不是项目自己的样式
        self.write('ok.css', 'a { color: #00BEBE; }\n')
        self.write('docs/a.html', '<style>body { background: #f2f7f4; }</style>\n')
        self.write('public/static/css/element-plus-x.css', 'body { background: #f2f7f4; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['scanned'], data['total']), (0, 1, 0), proc.stdout)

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

    def test_agent_output_dirs_are_skipped(self):
        # ui-reports/ 与 .uier-tmp/ 是 agent 生成的报告与临时截图，不是产品代码
        self.write('index.html', '<script src="vendor/vue/vue.global.prod.js"></script>\n<script src="vendor/element-plus/index.full.min.js"></script>\n')
        self.write('ui-reports/bad.css', 'a { color: #409EFF; }\n')
        self.write('.uier-tmp/bad.css', 'a { font-size: 10px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['scanned'], data['total']), (0, 1, 0), proc.stdout)

    def test_vendor_dir_is_skipped(self):
        # 第三方库自带的样式（如 public/vendor/element-plus/index.css）不算项目自己的问题
        self.write('vendor/lib/index.css', '.x { color: #409EFF; font-size: 10px; }\n')
        self.write('own.css', '.y { padding: 4px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual((data['scanned'], data['total']), (1, 0), proc.stdout)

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

    def test_rule_is_capped_with_summary(self):
        # 同一条规则刷屏时只留前 40 条，总数与分布照实报
        self.write('many.css', '.x { padding: 3px; }\n' * 45)
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(data['total'], 45)
        br = data['summary']['byRule']['odd-spacing']
        self.assertEqual((br['level'], br['title'], br['count']), ('⚠️', '间距非 4 的倍数', 45))
        self.assertEqual([t['count'] for t in br['top']], [45])
        self.assertTrue(br['top'][0]['file'].endswith('many.css'))
        self.assertEqual(data['summary']['total'], 45)
        self.assertEqual(data['summary']['shown'], len(data['findings']))
        self.assertEqual([f['rule'] for f in data['findings']].count('odd-spacing'), 40)
        self.assertTrue(data['summary']['truncated'])
        self.assertIn('还有 5 条', run(str(self.dir)).stdout)

    def test_stack_and_foreign_rules_are_never_capped(self):
        # 技术栈与组件库依赖是结论型条目，不能被封顶吃掉
        self.write('package.json', '{"dependencies": {"react": "^18.0.0", "antd": "^5.0.0"}}\n')
        self.write('index.html', '<div id="root"></div>\n')
        self.write('many.css', '.x { padding: 3px; }\n' * 45)
        proc, data = report(str(self.dir))
        rules = [f['rule'] for f in data['findings']]
        self.assertEqual((proc.returncode, rules.count('odd-spacing')), (0, 40), proc.stdout)
        self.assertEqual(rules.count('stack-mismatch'), 1)
        self.assertEqual(rules.count('foreign-ui-lib'), 1)
        self.assertEqual(data['summary']['byRule']['stack-mismatch']['count'], 1)

    def test_src_target_uses_parent_package_json(self):
        # 目标是 src（只有 .tsx）时，技术栈与组件库都落在上层 package.json 上
        self.write('package.json', '{\n  "dependencies": {\n    "react": "^18.0.0",\n    "antd": "^5.0.0"\n  }\n}\n')
        self.write('src/app.tsx', 'export default () => null;\n')
        proc, data = report(str(self.dir / 'src'))
        self.assertEqual((proc.returncode, data['scanned']), (0, 1), proc.stdout)
        stack = [f for f in data['findings'] if f['rule'] == 'stack-mismatch']
        self.assertEqual(len(stack), 1, proc.stdout)
        self.assertIn('react', stack[0]['message'])
        self.assertEqual(stack[0]['file'], 'app.tsx')  # 绝对目标按目标根算相对，不是 cwd 相对
        foreign = [f for f in data['findings'] if f['rule'] == 'foreign-ui-lib']
        self.assertEqual(len(foreign), 1, proc.stdout)
        self.assertTrue(foreign[0]['file'].endswith('package.json'))
        self.assertEqual(foreign[0]['line'], 4)

    def test_root_package_json_reported_once(self):
        # 根上的 package.json 既被扫、又供依赖判定用，只报一次
        self.write('ok.css', 'a { color: #00BEBE; }\n')
        self.write('package.json', '{"dependencies": {"antd": "^5.0.0"}}\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['scanned']), (0, 2), proc.stdout)
        self.assertEqual([(f['rule'], f['line']) for f in data['findings']], [('foreign-ui-lib', 1)])
        self.assertTrue(data['findings'][0]['file'].endswith('package.json'))

    def test_minified_files_are_skipped(self):
        # 压缩产物混在源码目录里只贡献噪声
        self.write('ok.css', 'a { color: #00BEBE; }\n')
        self.write('lib/theme.min.css', 'a { color: #409EFF; font-size: 10px; }\n')
        self.write('lib/legacy.MIN.css', 'a { color: #409EFF; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['scanned'], data['total']), (0, 1, 0), proc.stdout)

    def test_hashed_build_css_is_skipped(self):
        # 带哈希的打包产物（index-CmsYh8RM.css）不是源码，扫进来只制造假 🚫
        self.write('ok.css', 'a { color: #00BEBE; }\n')
        self.write('public/static/css/index-CmsYh8RM.css', 'a { color: #409EFF; }\n')
        self.write('src/style/index.css', 'a { color: #409EFF; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, data['scanned'], data['total']), (1, 2, 1), proc.stdout)
        self.assertEqual({f['file'] for f in data['findings']}, {'src/style/index.css'})
        self.assertEqual([f['rule'] for f in data['findings']], ['banned-blue'])

    def test_static_dir_outside_public_is_still_scanned(self):
        # 只有 public/static/ 是打包输出；别的 static/ 仍按源码扫（文件名无哈希）
        self.write('static/index.css', 'a { color: #409EFF; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual([f['rule'] for f in data['findings']], ['banned-blue'], proc.stdout)

    def test_small_letter_spacing_is_warning(self):
        # ≤0.5px 的字距微调属改进，不是必须修，退出码不受影响
        self.write('ls.css', '.t { letter-spacing: 0.2px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([(f['rule'], f['level']) for f in data['findings']], [('letter-spacing', '⚠️')], proc.stdout)
        self.assertIn('微调', data['findings'][0]['message'])

    def test_em_letter_spacing_converts_to_px(self):
        # em/rem 按 16px 折算：-0.03em ≈ 0.48px 与 0.2px 同口径降级
        self.write('ls.css', '.t { letter-spacing: -0.03em; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual([(f['rule'], f['level']) for f in data['findings']], [('letter-spacing', '⚠️')], proc.stdout)

    def test_rem_letter_spacing_above_half_px_stays_blocking(self):
        # 0.05rem = 0.8px，超过 0.5px 边界仍按 🚫
        self.write('ls.css', '.t { letter-spacing: 0.05rem; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [f['level'] for f in data['findings']]), (1, ['🚫']), proc.stdout)

    def test_large_letter_spacing_stays_blocking(self):
        # > 0.5px 仍按 🚫（既有 4px 用例之外，再确认边界 2px）
        self.write('ls.css', '.t { letter-spacing: 2px; }\n')
        proc, data = report(str(self.dir))
        self.assertEqual((proc.returncode, [f['level'] for f in data['findings']]), (1, ['🚫']), proc.stdout)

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
