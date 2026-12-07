#!/usr/bin/env python3
"""install.sh 的聚焦行为测试：真实 oh-my-opencode-slim CLI + 仓库真实 bundle。

HOME、XDG_*、OPENCODE_CONFIG_DIR、SKILLS_HOME、TMPDIR、工作目录全部隔离在临时区，
不会碰本机真实安装。

    python3 -m unittest discover -s tests -v
    OH_MY_CLI_JS=/path/to/oh-my-opencode-slim/dist/cli/index.js \
        python3 -m unittest discover -s tests -v
"""
import json
import os
import sys
import re
import shutil
import subprocess
import tarfile
import tempfile
import unittest
import io
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INSTALL_SH = REPO / "install.sh"
COMMAND_SH = REPO / "install.command"
PACKAGES = REPO / "packages"
DESIGN_ROOT = REPO / "design" / "ztocc"
BASH = "/bin/bash"
NODE = shutil.which("node")

# 装进 ztocc-design/ 的配套文件：目标相对路径 → 仓库内相对 design/ztocc/ 的路径
DESIGN_FILES = {
    "check.mjs": "check.mjs",
    "report.mjs": "report.mjs",
    "AI-RULES.md": "AI-RULES.md",
    "brand/jt-logo.png": "assets/brand/jt-logo.png",
    "brand/jt-favicon.ico": "assets/brand/jt-favicon.ico",
    "brand/my-logo@2x.png": "assets/brand/my-logo@2x.png",
    "brand/my-favicon.ico": "assets/brand/my-favicon.ico",
    "brand/ztocc-logo.png": "assets/brand/ztocc-logo.png",
    "brand/ztocc-favicon.ico": "assets/brand/ztocc-favicon.ico",
}


def resolve_cli():
    explicit = os.environ.get("OH_MY_CLI_JS")
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_file():
            raise RuntimeError(f"OH_MY_CLI_JS 指向的 CLI 不存在：{path}")
        if path.suffix not in (".js", ".mjs", ".cjs"):
            raise RuntimeError(f"OH_MY_CLI_JS 请指向 dist/cli/index.js：{path} 是包装脚本（如 bun 入口），node 跑不了它")
        return [str(NODE), str(path)]
    for candidate in (
        REPO / "node_modules/oh-my-opencode-slim/dist/cli/index.js",
        REPO / "node_modules/.bin/oh-my-opencode-slim",
    ):
        if candidate.is_file():
            return [str(NODE), str(candidate)] if candidate.suffix == ".js" else [str(candidate)]
    found = shutil.which("oh-my-opencode-slim")
    if found:
        return [found]
    print("SKIP: test_install 整个模块没有运行——找不到 oh-my-opencode-slim CLI。设 OH_MY_CLI_JS 指向 dist/cli/index.js 再跑；这条不是通过。", flush=True)
    raise unittest.SkipTest(
        "找不到真实的 oh-my-opencode-slim CLI：设置 OH_MY_CLI_JS 指向 dist/cli/index.js，"
        "或在本仓库装好 oh-my-opencode-slim（node_modules/.bin），或加入 PATH。"
    )


CLI_CMD = resolve_cli()
CLI = " ".join(CLI_CMD)
# 默认版本直接从 install.sh 读，避免测试和脚本各写一份
LATEST = dict(re.findall(r'(\w+)\) ID="cher/\w+"; LATEST="([^"]+)"', INSTALL_SH.read_text()))
# 两个 skill 的 tag 和仓库内目录也从脚本读，假 tarball 要与之一致
TAGS = dict(re.findall(r'(\w+)_TAG="([^"]+)"', INSTALL_SH.read_text()))
SKILL_DIRS = dict(re.findall(r'(\w+)_DIR="([^"]+)"', INSTALL_SH.read_text()))

# install.sh 走本地 bundle 时要用的外部命令（用于构造无 bunx 的 PATH）
NEEDED_BINARIES = [
    "bash", "node", "curl", "grep", "wc", "tr", "mktemp", "rm", "mkdir",
    "cp", "mv", "cmp", "find", "tar", "perl", "cat", "dirname", "head",
    "sed", "sort", "env", "chmod", "ln", "uname", "sleep", "xargs", "od",
]


def version_key(version):
    return [int(part) for part in version.split(".")]


def previous_version(agent):
    older = [v for v in (p.stem for p in (PACKAGES / agent).glob("*.json")) if version_key(v) < version_key(LATEST[agent])]
    if not older:
        raise AssertionError(f"仓库缺少 {agent} 的旧版本 bundle（{LATEST[agent]} 之前），升级用例无法用真实文件")
    return sorted(older, key=version_key)[-1]


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ocr-install-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = self.tmp / "repo"
        shutil.copytree(PACKAGES, self.repo / "packages")
        shutil.copy2(INSTALL_SH, self.repo / "install.sh")
        for source in DESIGN_FILES.values():
            local = self.repo / "design/ztocc" / source
            local.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(DESIGN_ROOT / source, local)
        self.home = self.mkdir("home")
        self.config = self.mkdir("home/.config/opencode")
        self.data_home = self.mkdir("home/.local/share")
        self.tmpdir = self.mkdir("tmp")
        self.cwd = self.mkdir("work")
        self.skills = self.mkdir("skills")
        self.bin = self.mkdir("bin")
        self.write_preset()

    # ---- 夹具 ----------------------------------------------------------
    def mkdir(self, rel):
        path = self.tmp / rel
        path.mkdir(parents=True, exist_ok=True)
        return path

    def bundle(self, agent, version=None):
        return self.repo / "packages" / agent / f"{version or LATEST[agent]}.json"

    def write_preset(self, preset="openai"):
        (self.config / "oh-my-opencode-slim.jsonc").write_text(
            json.dumps({"preset": preset, "presets": {preset: {}}}) + "\n"
        )

    def rewrite_bundle(self, agent, version, mutate):
        data = json.loads(self.bundle(agent, version).read_text())
        mutate(data["manifest"])
        self.bundle(agent, version).write_text(json.dumps(data, ensure_ascii=False))

    def fake_engine(self, body="exit 0"):
        launcher = self.skills / "impeccable/scripts/impeccable"
        launcher.parent.mkdir(parents=True, exist_ok=True)
        log = self.tmp / "engine.log"
        launcher.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n{body}\n')
        launcher.chmod(0o755)
        return log

    def preinstall_skills(self, skills_home=None):
        root = Path(skills_home) if skills_home else self.skills
        for name in ("ui-ux-pro-max", "impeccable"):
            (root / name).mkdir(parents=True, exist_ok=True)
            (root / name / "SKILL.md").write_text(f"# {name}\n")

    # 真实下载路径用的假 tarball：顶层目录 <tag>/<技能目录>/SKILL.md，与 GitHub archive 同构
    SKILL_TARS = (("ui-ux-pro-max", "UIUX"), ("impeccable", "IMPECCABLE"))

    def skill_tarballs(self):
        root = self.mkdir("tarballs")
        made = {}
        for name, key in self.SKILL_TARS:
            path = root / f"{name}.tar.gz"
            body = f"# {name}\n".encode()
            info = tarfile.TarInfo(f"{TAGS[key]}/{SKILL_DIRS[key]}/SKILL.md")
            info.size = len(body)
            info.mode = 0o644
            with tarfile.open(path, "w:gz") as tar:
                tar.addfile(info, io.BytesIO(body))
            made[name] = path
        return made

    def fake_skill_curl(self, fail=False):
        made = self.skill_tarballs()
        cases = ""
        for name, _ in self.SKILL_TARS:
            body = "exit 22" if fail else 'exec cat "%s"' % made[name]
            cases += "    *%s*.tar.gz) %s ;;\n" % (name, body)
        path = self.bin / "curl"
        path.write_text('#!/bin/sh\nfor a in "$@"; do\n  case "$a" in\n' + cases + "  esac\ndone\nexit 22\n")
        path.chmod(0o755)
        return f"{self.bin}:{os.environ['PATH']}"

    def corrupt_bundle(self, agent, source_version, target_version, mutate):
        # 损坏夹具：仅用于失败路径，版本号故意前进以触发 update-file
        data = json.loads(self.bundle(agent, source_version).read_text())
        data["manifest"]["version"] = target_version
        mutate(data["manifest"])
        self.bundle(agent, target_version).write_text(json.dumps(data, ensure_ascii=False))

    def env(self, **extra):
        env = {
            # 真实用户是 UTF-8 locale；bash 3.2 会把它后面紧跟的全角标点并进变量名
            "LANG": "en_US.UTF-8",
            "LC_ALL": "en_US.UTF-8",
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.config.parent),
            "XDG_DATA_HOME": str(self.data_home),
            "OPENCODE_CONFIG_DIR": str(self.config),
            "TMPDIR": str(self.tmpdir),
            "SKILLS_HOME": str(self.skills),
            "CLI": CLI,
            "PATH": os.environ["PATH"],
        }
        env.update(extra)
        return env

    def install(self, version=None, agent="cher", stdin=None, **extra):
        env = self.env(**extra)
        if agent:
            env["OCR_AGENT"] = agent
        if version:
            env["VERSION"] = version
        command = [BASH] if stdin is not None else [BASH, str(self.repo / "install.sh")]
        return subprocess.run(command, cwd=str(self.cwd), env=env, input=stdin,
                              capture_output=True, text=True, errors="replace", timeout=180)

    def run_command(self, stdin="", **extra):
        # install.command 双击入口：复制进假仓库，open 换成只记录不弹浏览器
        command = self.repo / "install.command"
        shutil.copy2(COMMAND_SH, command)
        command.chmod(0o755)
        opener = self.bin / "open"
        opener.write_text(f'#!/bin/sh\necho "$@" >> "{self.tmp}/open.log"\n')
        opener.chmod(0o755)
        env = self.env(**extra)
        env.setdefault("OCR_AGENT", "cher")
        env["PATH"] = f"{self.bin}:{env['PATH']}"
        return subprocess.run([BASH, str(command)], cwd=str(self.cwd), env=env, input=stdin,
                              capture_output=True, text=True, errors="replace", timeout=180)

    def cli(self, *args, **extra):
        return subprocess.run(CLI_CMD + ["marketplace", *args], cwd=str(self.cwd),
                              env=self.env(**extra), capture_output=True, text=True, errors="replace", timeout=120)

    # ---- 断言辅助 ------------------------------------------------------
    def store(self):
        return self.data_home / "opencode/storage/oh-my-opencode-slim/marketplace"

    def shown(self, agent="cher"):
        result = self.cli("show", f"cher/{agent}")
        return json.loads(result.stdout) if result.returncode == 0 else None

    def installed_version(self, agent="cher"):
        shown = self.shown(agent)
        return shown["manifest"]["version"] if shown else None

    def installed_digest(self, agent="cher"):
        witness = json.loads(self.cli("list").stdout)
        return next(item["digest"] for item in witness if item["manifest"]["id"] == f"cher/{agent}")

    def enabled_agents(self):
        config = json.loads((self.config / "oh-my-opencode-slim.jsonc").read_text())
        marketplace = config["presets"][config["preset"]].get("marketplace", {})
        removed = marketplace.get("agents_remove", [])
        return [i for i in marketplace.get("agents", []) + marketplace.get("agents_add", []) if i not in removed]

    def design_skill(self):
        return self.skills / "ztocc-design" / "SKILL.md"

    def design_dir(self):
        return self.skills / "ztocc-design"

    def assert_design_files(self, skip=()):
        for target, source in DESIGN_FILES.items():
            if target in skip:
                continue
            self.assertEqual((self.design_dir() / target).read_bytes(),
                             (DESIGN_ROOT / source).read_bytes(), target)

    def fake_asset_curl(self, corrupt=""):
        # 只服务 design/ztocc/ 下的配套文件；URL 末段就是仓库内相对路径（corrupt 传 source 路径）
        path = self.bin / "curl"
        path.write_text(
            "#!/bin/sh\nout=\"\"; url=\"\"; prev=\"\"\n"
            "for a in \"$@\"; do\n  [ \"$prev\" = \"-o\" ] && out=\"$a\"\n"
            "  case \"$a\" in http*) url=\"$a\" ;; esac\n  prev=\"$a\"\ndone\n"
            "rel=\"${url##*design/ztocc/}\"\n"
            f"case \"$rel\" in\n  \"{corrupt}\") printf 'broken' > \"$out\" ;;\n"
            f"  *) cp \"{DESIGN_ROOT}/$rel\" \"$out\" 2>/dev/null || exit 22 ;;\nesac\n"
        )
        path.chmod(0o755)
        return f"{self.bin}:{os.environ['PATH']}"

    def design_block(self):
        start, end = "<!-- bundle:start -->", "<!-- bundle:end -->"
        prompt = json.loads(self.bundle("uier").read_text())["manifest"]["prompt"]
        if start not in prompt or end not in prompt:
            self.fail(f"{self.bundle('uier')} 还没有 {start} … {end} 标记（父会话待同步）")
        return prompt.split(start, 1)[1].split(end, 1)[0].strip()

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}")
        self.assertIn("装好了", result.stdout)

    def assert_failed_cleanly(self, result, version, agent="cher"):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("装好了", result.stdout)
        self.assertEqual(self.installed_version(agent), version)
        self.assertIn(f"cher/{agent}", self.enabled_agents())

    # ---- 安装 / 升级 ---------------------------------------------------
    def test_fresh_install_uses_default_version(self):
        self.assert_success(self.install())
        self.assertEqual(self.installed_version(), LATEST["cher"])
        self.assertIn("cher/cher", self.enabled_agents())

    def test_prder_bundle_is_complete(self):
        manifest = json.loads((PACKAGES / "prder/1.0.1.json").read_text())["manifest"]
        self.assertEqual(manifest["id"], "cher/prder")
        self.assertEqual(manifest["agentName"], "prder")
        self.assertEqual(manifest["version"], "1.0.1")
        self.assertEqual(manifest["skills"], [])
        self.assertNotIn("bash", manifest["tools"])
        for phrase in ("grill-me", "docs/prd/<slug>/", "PRD.md", "prototype.html",
                       "FR-01", "待确认", "只有用户明确点名 prder"):
            self.assertIn(phrase, manifest["prompt"])

    def test_prder_installs_without_uier_skills(self):
        result = self.install(agent="prder")
        self.assert_success(result)
        self.assertIn("cher/prder", self.enabled_agents())
        self.assertFalse((self.skills / "ui-ux-pro-max").exists())
        self.assertFalse(self.design_skill().exists())

    def test_upgrade_from_real_previous_bundle(self):
        self.assert_success(self.install(version=previous_version("cher")))
        self.assert_success(self.install())
        self.assertEqual(self.installed_version(), LATEST["cher"])
        self.assertIn("cher/cher", self.enabled_agents())
        self.assertFalse((self.store() / f"packages/cher/cher/{previous_version('cher')}").exists())

    def test_repeat_install_is_idempotent(self):
        self.assert_success(self.install())
        self.assert_success(self.install())
        self.assertEqual(self.installed_version(), LATEST["cher"])

    def test_upgrade_promotes_uier_model_to_session(self):
        self.preinstall_skills()
        self.assert_success(self.install(version="1.0.0", agent="uier"))
        self.assertEqual(self.shown("uier")["manifest"]["model"]["source"], "explicit")
        self.assert_success(self.install(agent="uier"))
        self.assertEqual(self.shown("uier")["manifest"]["model"], {"source": "session"})
        self.assertIn("cher/uier", self.enabled_agents())

    # ---- 非破坏性边界 --------------------------------------------------
    def test_corrupt_bundle_keeps_old_version(self):
        self.assert_success(self.install(version=previous_version("cher")))
        self.bundle("cher").write_text("{ 不是 json")
        result = self.install()
        self.assert_failed_cleanly(result, previous_version("cher"))
        self.assertIn("bundle", result.stderr)

    def test_bundle_id_mismatch_rejected(self):
        self.assert_success(self.install(version=previous_version("cher")))
        self.rewrite_bundle("cher", LATEST["cher"], lambda m: m.update(id="cher/uier"))
        result = self.install()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("装好了", result.stdout)
        self.assertEqual(self.installed_version(), previous_version("cher"))
        self.assertIn("id", result.stderr)

    def test_bundle_version_mismatch_rejected(self):
        self.assert_success(self.install(version=previous_version("cher")))
        self.rewrite_bundle("cher", LATEST["cher"], lambda m: m.update(version="9.9.9"))
        result = self.install()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("装好了", result.stdout)
        self.assertEqual(self.installed_version(), previous_version("cher"))

    def test_schema_invalid_upgrade_keeps_digest_and_activation(self):
        old = previous_version("cher")
        self.assert_success(self.install(version=old))
        digest_before = self.installed_digest()
        self.rewrite_bundle("cher", LATEST["cher"], lambda m: m.pop("prompt"))
        result = self.install()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("装好了", result.stdout)
        self.assertEqual(self.installed_version(), old)
        self.assertEqual(self.installed_digest(), digest_before)
        self.assertIn("cher/cher", self.enabled_agents())
        self.assertEqual(self.cli("verify", "cher/cher").returncode, 0)

    def test_same_version_different_content_conflicts(self):
        old = previous_version("cher")
        self.assert_success(self.install(version=old))
        self.rewrite_bundle("cher", old, lambda m: m.update(prompt="同版本不同内容"))
        self.assert_failed_cleanly(self.install(version=old), old)
        self.assertEqual(self.cli("verify", "cher/cher").returncode, 0)

    def test_refuses_downgrade(self):
        self.assert_success(self.install())
        self.assert_failed_cleanly(self.install(version=previous_version("cher")), LATEST["cher"])

    def test_does_not_uninstall_other_ids(self):
        legacy = self.tmp / "legacy.json"
        data = json.loads(self.bundle("cher", previous_version("cher")).read_text())
        data["manifest"]["id"] = "cher/ocr-reviewer"
        legacy.write_text(json.dumps(data, ensure_ascii=False))
        self.assertEqual(self.cli("import", str(legacy)).returncode, 0)
        self.assertEqual(self.cli("enable", "cher/ocr-reviewer", "--user").returncode, 0)
        self.assert_success(self.install())
        self.assertIsNotNone(self.shown("ocr-reviewer"))
        self.assertIn("cher/ocr-reviewer", self.enabled_agents())

    # ---- ztocc-design 技能 ---------------------------------------------
    def test_uier_installs_ztocc_design_skill(self):
        block = self.design_block()
        self.preinstall_skills()
        result = self.install(agent="uier")
        self.assert_success(result)
        text = self.design_skill().read_text()
        self.assertTrue(text.startswith('---\nname: ztocc-design\ndescription: "'))
        self.assertIn('\n---\n\n', text)
        self.assertTrue(text.endswith(block + "\n"))
        self.assertIn("ztocc-design", result.stdout)
        self.assertEqual(self.enabled_agents(), ["cher/uier"])

    def test_uier_100_does_not_install_design_skill(self):
        self.preinstall_skills()
        self.assert_success(self.install(version="1.0.0", agent="uier"))
        self.assertFalse((self.skills / "ztocc-design").exists())

    def test_cher_does_not_install_design_skill(self):
        self.assert_success(self.install())
        self.assertFalse((self.skills / "ztocc-design").exists())

    def test_ztocc_design_repeat_install_is_idempotent(self):
        self.preinstall_skills()
        self.assert_success(self.install(agent="uier"))
        before = self.design_skill().read_text()
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assertEqual(self.design_skill().read_text(), before)
        self.assertIn("已存在且一致", result.stdout)

    def test_ztocc_design_does_not_overwrite_custom_skill(self):
        self.preinstall_skills()
        custom = self.skills / "ztocc-design"
        custom.mkdir()
        (custom / "SKILL.md").write_text("# 自定义 ztocc-design\n")
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assertEqual((custom / "SKILL.md").read_text(), "# 自定义 ztocc-design\n")
        self.assertIn("未安装 ztocc-design", result.stderr)
        self.assertNotIn("已更新", result.stdout + result.stderr)
        self.assertNotIn("已安装到", result.stdout)

    def test_ztocc_design_refuses_symlinked_skill(self):
        self.preinstall_skills()
        target = self.mkdir("symlink-target")
        (target / "SKILL.md").write_text("keep\n")
        (self.skills / "ztocc-design").symlink_to(target)
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assertEqual((target / "SKILL.md").read_text(), "keep\n")
        self.assertIn("符号链接", result.stderr)

    def test_ztocc_design_updates_previous_managed_copy(self):
        self.preinstall_skills()
        skill = self.skills / "ztocc-design"
        skill.mkdir()
        (skill / "SKILL.md").write_text(
            '---\nname: ztocc-design\ndescription: "old"\n---\n\n'
            "<!-- generated by oh-my-opencode-slim uier install: ztocc-design -->\n旧内容\n"
        )
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assertIn("已更新", result.stdout)
        self.assertNotIn("旧内容", self.design_skill().read_text())

    # ---- ztocc-design 配套文件（检查器 + 官方 logo）--------------------
    def test_uier_installs_design_assets(self):
        self.preinstall_skills()
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assert_design_files()

    def test_design_assets_repeat_install_is_idempotent(self):
        self.preinstall_skills()
        self.assert_success(self.install(agent="uier"))
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assert_design_files()
        self.assertIn("已存在且一致", result.stdout)

    def test_design_assets_skip_custom_skill(self):
        self.preinstall_skills()
        custom = self.design_dir()
        custom.mkdir()
        (custom / "SKILL.md").write_text("# 自定义 ztocc-design\n")
        result = self.install(agent="uier")
        self.assert_success(result)
        for target in DESIGN_FILES:
            self.assertFalse((custom / target).exists(), target)

    def test_design_assets_fetched_from_mirror(self):
        shutil.rmtree(self.repo / "design")
        path = self.fake_asset_curl()
        self.preinstall_skills()
        result = self.install(agent="uier", PATH=path)
        self.assert_success(result)
        self.assert_design_files()

    def test_design_assets_corrupt_download_warns_and_continues(self):
        shutil.rmtree(self.repo / "design")
        path = self.fake_asset_curl(corrupt=DESIGN_FILES["brand/jt-logo.png"])
        self.preinstall_skills()
        result = self.install(agent="uier", PATH=path)
        self.assert_success(result)
        self.assertIn("! 没装上", result.stderr)
        self.assertFalse((self.design_dir() / "brand/jt-logo.png").exists())
        self.assert_design_files(skip=("brand/jt-logo.png",))

    def test_default_install_uses_1_2_0(self):
        self.preinstall_skills()
        result = self.install(agent="cher uier prder")
        self.assert_success(result)
        self.assertEqual(LATEST, {"cher": "1.3.4", "uier": "1.5.9", "prder": "1.0.1"})
        self.assertEqual(self.installed_version("cher"), "1.3.4")
        self.assertEqual(self.installed_version("uier"), "1.5.9")
        self.assertEqual(self.installed_version("prder"), "1.0.1")

    def test_default_install_without_ocr_agent_includes_three(self):
        self.preinstall_skills()
        result = self.install(agent=None)
        self.assert_success(result)
        for agent in ("cher", "uier", "prder"):
            self.assertIn(f"cher/{agent}", self.enabled_agents())

    # ---- 失败更新不得动已有技能 ----------------------------------------
    def managed_skill(self, text="旧内容\n"):
        skill = self.skills / "ztocc-design"
        skill.mkdir()
        (skill / "SKILL.md").write_text(
            '---\nname: ztocc-design\ndescription: "old"\n---\n\n'
            "<!-- generated by oh-my-opencode-slim uier install: ztocc-design -->\n" + text
        )
        return skill / "SKILL.md"

    def test_schema_invalid_upgrade_keeps_design_skill(self):
        self.preinstall_skills()
        self.assert_success(self.install(agent="uier"))
        before = self.design_skill().read_text()
        self.corrupt_bundle("uier", LATEST["uier"], "9.9.9", lambda m: m.pop("displayName"))
        result = self.install(version="9.9.9", agent="uier")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.design_skill().read_text(), before)
        self.assertEqual(self.installed_version("uier"), LATEST["uier"])

    def test_downgrade_keeps_design_skill(self):
        self.preinstall_skills()
        self.assert_success(self.install(agent="uier"))
        before = self.design_skill().read_text()
        self.assertNotEqual(self.install(version=previous_version("uier"), agent="uier").returncode, 0)
        self.assertEqual(self.design_skill().read_text(), before)

    def test_version_path_traversal_rejected(self):
        # VERSION 直接拼进路径：不带校验时可用 ../ 读到仓库外的任意 JSON 并当作 bundle 安装
        outside = self.tmp / "evil.json"
        outside.write_text(json.dumps({"manifest": {"id": "cher/cher", "version": LATEST["cher"], "prompt": "pwned"}}))
        result = self.install(version="../../evil")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("版本号", result.stderr)
        self.assertIsNone(self.installed_version())
        self.assertFalse(outside.read_text().count("pwned") == 0, "文件本身不变，只是不该被读取")

    def test_malformed_marker_fails_before_registry(self):
        self.preinstall_skills()
        self.rewrite_bundle("uier", LATEST["uier"], lambda m: m.update(prompt=m["prompt"].replace("<!-- bundle:end -->", "")))
        result = self.install(agent="uier")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("标记", result.stderr)
        self.assertIsNone(self.installed_version("uier"))
        self.assertFalse((self.skills / "ztocc-design").exists())

    def test_verify_failure_keeps_design_skill(self):
        self.preinstall_skills()
        skill = self.managed_skill()
        shim = self.shim("verify", 'echo \'[{"id":"cher/uier","version":"0.0.1","valid":true}]\'\nexit 0')
        result = self.install(agent="uier", CLI=shim)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("旧内容", skill.read_text())

    def test_status_failure_keeps_design_skill(self):
        self.preinstall_skills()
        skill = self.managed_skill()
        shim = self.shim("status", 'echo \'{"diagnostics":["注入的 status 失败"]}\'\nexit 1')
        result = self.install(agent="uier", CLI=shim)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("旧内容", skill.read_text())

    # ---- 标记块版本契约 ------------------------------------------------
    @staticmethod
    def _without_block(manifest):
        start, end = "<!-- bundle:start -->", "<!-- bundle:end -->"
        prompt = manifest["prompt"]
        from_, to = prompt.index(start), prompt.index(end) + len(end)
        manifest["prompt"] = prompt[:from_] + prompt[to:]

    @staticmethod
    def _duplicate_block(manifest):
        start, end = "<!-- bundle:start -->", "<!-- bundle:end -->"
        prompt = manifest["prompt"]
        from_, to = prompt.index(start), prompt.index(end) + len(end)
        manifest["prompt"] = prompt + "\n" + prompt[from_:to]

    @staticmethod
    def _reverse_markers(manifest):
        start, end = "<!-- bundle:start -->", "<!-- bundle:end -->"
        prompt = manifest["prompt"]
        from_, to = prompt.index(start), prompt.index(end) + len(end)
        manifest["prompt"] = prompt[:from_] + end + prompt[from_ + len(start):to - len(end)] + start + prompt[to:]

    def test_legit_bundle_without_block_is_rejected(self):
        # 合法 schema 但没有块 → 不能当旧包静默成功
        self.preinstall_skills()
        self.rewrite_bundle("uier", LATEST["uier"], self._without_block)
        result = self.install(agent="uier")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("标记", result.stderr)
        self.assertIsNone(self.installed_version("uier"))
        self.assertFalse((self.skills / "ztocc-design").exists())

    def test_stripped_upgrade_keeps_old_registry_and_skill(self):
        self.preinstall_skills()
        self.assert_success(self.install(agent="uier"))
        before = self.design_skill().read_text()
        self.corrupt_bundle("uier", LATEST["uier"], "1.0.2", self._without_block)
        result = self.install(version="1.0.2", agent="uier")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.installed_version("uier"), LATEST["uier"])
        self.assertEqual(self.design_skill().read_text(), before)

    def test_duplicate_markers_keep_old_registry_and_skill(self):
        self.preinstall_skills()
        self.assert_success(self.install(agent="uier"))
        before = self.design_skill().read_text()
        self.corrupt_bundle("uier", LATEST["uier"], "1.0.2", self._duplicate_block)
        result = self.install(version="1.0.2", agent="uier")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.installed_version("uier"), LATEST["uier"])
        self.assertEqual(self.design_skill().read_text(), before)

    def test_reversed_markers_keep_old_registry_and_skill(self):
        self.preinstall_skills()
        self.assert_success(self.install(agent="uier"))
        before = self.design_skill().read_text()
        self.corrupt_bundle("uier", LATEST["uier"], "1.0.2", self._reverse_markers)
        result = self.install(version="1.0.2", agent="uier")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.installed_version("uier"), LATEST["uier"])
        self.assertEqual(self.design_skill().read_text(), before)

    # ---- skills 目录 ---------------------------------------------------
    def test_uier_downloads_skills_under_multibyte_locale(self):
        # 预置技能目录会绕过 install_skill；这里走真实下载路径，抓 bash 3.2 的「$变量（」吞并 bug
        for lang in ("en_US.UTF-8", "zh_CN.UTF-8"):
            with self.subTest(lang=lang):
                shutil.rmtree(self.skills, True)
                self.skills.mkdir(parents=True, exist_ok=True)
                result = self.install(agent="uier", LANG=lang, LC_ALL=lang,
                                      PATH=self.fake_skill_curl())
                self.assert_success(result)
                for name in ("ui-ux-pro-max", "impeccable"):
                    self.assertTrue((self.skills / name / "SKILL.md").is_file(), name)
                self.assertTrue(self.design_skill().is_file())
                self.assertNotIn("技能没装全", result.stderr)

    def test_skill_download_failure_exits_nonzero(self):
        result = self.install(agent="uier", PATH=self.fake_skill_curl(fail=True))
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("技能没装全", result.stderr)
        self.assertNotIn("装好了", result.stdout)

    def test_uiux_skill_repo_is_the_skill_fork(self):
        # 上游仓库改名为 ui-ux-pro-max-skill；旧名 404 会让全新机器装不上 uier
        text = INSTALL_SH.read_text()
        self.assertIn('UIUX_REPO="nextlevelbuilder/ui-ux-pro-max-skill"', text)
        self.assertNotIn('nextlevelbuilder/ui-ux-pro-max"', text)

    def test_design_skill_uses_xdg_default(self):
        xdg = self.mkdir("xdg")
        (xdg / "opencode").mkdir(parents=True, exist_ok=True)
        (xdg / "opencode" / "oh-my-opencode-slim.jsonc").write_text(
            json.dumps({"preset": "openai", "presets": {"openai": {}}}) + "\n"
        )
        self.preinstall_skills(xdg / "opencode" / "skills")
        result = self.install(agent="uier", SKILLS_HOME="", OPENCODE_CONFIG_DIR="", XDG_CONFIG_HOME=str(xdg))
        self.assert_success(result)
        self.assertTrue((xdg / "opencode/skills/ztocc-design/SKILL.md").is_file())

    def test_design_skill_prefers_opencode_config_dir(self):
        custom = self.mkdir("custom-config")
        (custom / "oh-my-opencode-slim.jsonc").write_text(
            json.dumps({"preset": "openai", "presets": {"openai": {}}}) + "\n"
        )
        self.preinstall_skills(custom / "skills")
        result = self.install(agent="uier", SKILLS_HOME="", OPENCODE_CONFIG_DIR=str(custom))
        self.assert_success(result)
        self.assertTrue((custom / "skills/ztocc-design/SKILL.md").is_file())

    def test_compatible_dir_custom_skill_not_overwritten(self):
        self.preinstall_skills()
        agents_skill = self.home / ".agents/skills/ztocc-design"
        agents_skill.mkdir(parents=True)
        (agents_skill / "SKILL.md").write_text("# 自定义 agents 技能\n")
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assertEqual((agents_skill / "SKILL.md").read_text(), "# 自定义 agents 技能\n")
        self.assertFalse((self.skills / "ztocc-design").exists())
        self.assertIn("未覆盖", result.stderr)

    # ---- 失败不能被吞 --------------------------------------------------
    def test_status_failure_is_not_swallowed(self):
        shim = self.shim("status", 'echo \'{"diagnostics":["cher/cher: 注入的 status 失败"]}\'\nexit 1')
        result = self.install(CLI=shim)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("装好了", result.stdout)
        self.assertIn("marketplace status", result.stderr)

    def cli_shim(self, fail_enable=1, fail_install=False):
        # 代理真实 CLI：记录每次调用，按次数让 enable 失败，可选让 install 失败
        log = self.tmp / "cli.log"
        count = self.tmp / "enable.count"
        path = self.bin / "cli-shim"
        path.write_text(f'''#!/bin/sh
echo "$*" >> "{log}"
case "$1" in
  install)
    {"exit 1" if fail_install else 'exec ' + CLI + ' "$@"'} ;;
  marketplace)
    if [ "$2" = "enable" ]; then
      n=$(cat "{count}" 2>/dev/null || echo 0)
      n=$((n+1))
      echo "$n" > "{count}"
      if [ "$n" -le {fail_enable} ]; then
        echo "Select an active preset before enabling marketplace packages" >&2
        exit 1
      fi
    fi ;;
esac
exec {CLI} "$@"
''')
        path.chmod(0o755)
        return str(path)

    def cli_calls(self, name):
        log = self.tmp / "cli.log"
        parts = name.split()
        return [line for line in log.read_text().splitlines() if line.split()[:len(parts)] == parts]

    def test_missing_preset_bootstraps_with_install_once(self):
        shim = self.cli_shim(fail_enable=1)
        result = self.install(CLI=shim)
        self.assert_success(result)
        self.assertIn("建默认 preset", result.stdout)
        self.assertEqual(len(self.cli_calls("install")), 1)
        self.assertEqual(len(self.cli_calls("marketplace enable")), 2)
        self.assertEqual(self.installed_version(), LATEST["cher"])
        self.assertIn("cher/cher", self.enabled_agents())

    def test_missing_preset_bootstrap_mentions_switch_model(self):
        shim = self.cli_shim(fail_enable=1)
        result = self.install(CLI=shim)
        self.assert_success(result)
        self.assertEqual(result.stdout.count("请在会话里换一个模型"), 1)

    def test_enable_and_install_failure_falls_back_to_error(self):
        shim = self.cli_shim(fail_enable=99, fail_install=True)
        result = self.install(CLI=shim)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("装好了", result.stdout)
        self.assertIn("enable 仍然失败", result.stderr)
        self.assertNotIn("先建好 preset", result.stderr)
        self.assertEqual(self.installed_version(), LATEST["cher"])

    def shim(self, command, body):
        path = self.bin / f"shim-{command}"
        path.write_text(f'#!/bin/sh\nif [ "$1" = "marketplace" ] && [ "$2" = "{command}" ]; then\n{body}\nfi\nexec {CLI} "$@"\n')
        path.chmod(0o755)
        return str(path)

    def test_verify_wrong_version_is_not_success(self):
        shim = self.shim("verify", 'echo \'[{"id":"cher/cher","version":"0.0.1","valid":true}]\'\nexit 0')
        result = self.install(CLI=shim)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("装好了", result.stdout)
        self.assertIn("verify 结果与目标不符", result.stderr)

    def test_status_ok_but_not_enabled_is_not_success(self):
        shim = self.shim("status", 'echo \'{"desiredPackageIds":[],"verifications":[]}\'\nexit 0')
        result = self.install(CLI=shim)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("装好了", result.stdout)
        self.assertIn("没有在用户配置里启用", result.stderr)

    # ---- CLI 选择 ------------------------------------------------------
    def isolated_path(self, with_npx=True):
        for name in NEEDED_BINARIES:
            target = shutil.which(name)
            if target and not (self.bin / name).exists():
                (self.bin / name).symlink_to(target)
        if not (self.bin / "opencode").exists():
            target = shutil.which("opencode")
            if target:
                (self.bin / "opencode").symlink_to(target)
            else:
                (self.bin / "opencode").write_text("#!/bin/sh\necho 2.0.0\n")
                (self.bin / "opencode").chmod(0o755)
        if with_npx and not (self.bin / "npx").exists():
            (self.bin / "npx").write_text(
                f'#!/bin/sh\necho "$@" >> "{self.tmp}/npx.log"\nshift 1\nexec {CLI} "$@"\n'
            )
            (self.bin / "npx").chmod(0o755)
        return str(self.bin)

    def test_falls_back_to_npx_without_bunx(self):
        result = self.install(CLI="", PATH=self.isolated_path())
        self.assert_success(result)
        self.assertIn("oh-my-opencode-slim marketplace import", (self.tmp / "npx.log").read_text())

    def test_explicit_cli_override_works(self):
        self.assert_success(self.install(PATH=self.isolated_path(with_npx=False)))

    def test_cli_wrapper_with_spaced_target_path(self):
        cli_js = Path(CLI_CMD[-1])
        if cli_js.suffix != ".js":
            self.skipTest("当前 CLI 入口不是 dist/cli/index.js，跳过 wrapper 用例")
        target = self.mkdir("cli space")
        (target / "node_modules").symlink_to(cli_js.parents[3])  # 依赖仍从真实 node_modules 解析
        shutil.copytree(cli_js.parent, target / "dist")
        wrapper = self.bin / "omocli"
        wrapper.write_text(f'#!/bin/sh\nexec "{NODE}" "{target / "dist" / "index.js"}" "$@"\n')
        wrapper.chmod(0o755)
        self.assert_success(self.install(CLI=str(wrapper)))

    def test_curl_pipe_bash_remote_path(self):
        source = self.bundle("cher")
        fake_curl = self.bin / "curl"
        fake_curl.write_text(
            "#!/bin/sh\nout=\"\"\nurl=\"\"\nprev=\"\"\n"
            "for a in \"$@\"; do\n  [ \"$prev\" = \"-o\" ] && out=\"$a\"\n"
            "  case \"$a\" in http*) url=\"$a\" ;; esac\n  prev=\"$a\"\ndone\n"
            f"case \"$url\" in\n  *packages/cher/{LATEST['cher']}.json) cp \"{source}\" \"$out\" ;;\n  *) exit 22 ;;\nesac\n"
        )
        fake_curl.chmod(0o755)
        result = self.install(stdin=INSTALL_SH.read_text(), PATH=self.isolated_path())
        self.assert_success(result)
        self.assertEqual(self.installed_version(), LATEST["cher"])

    # ---- 缺前置清单 ---------------------------------------------------
    def test_missing_prereqs_prints_checklist_and_exits_2(self):
        # node/bunx/npx 全缺：不做任何安装，直接把 README 的自查清单打出来
        path = Path(self.isolated_path(with_npx=False))
        (path / "node").unlink()
        result = self.install(CLI="", PATH=str(path))
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("照着做", result.stdout)
        self.assertIn("opencode --version", result.stdout)
        self.assertNotIn("装好了", result.stdout)

    def test_missing_opencode_exits_2(self):
        # 缺 opencode 装完也用不了：直接停，不再警告后继续
        path = Path(self.isolated_path())
        (path / "opencode").unlink()
        result = self.install(CLI="", PATH=str(path))
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("先装 OpenCode V2（opencode --version 没有输出），装好后重跑本脚本。",
                      result.stdout + result.stderr)
        self.assertNotIn("装好了", result.stdout)
        self.assertIsNone(self.installed_version())

    # ---- skills 下载源 ---------------------------------------------------
    def test_skill_packages_prefer_site_url(self):
        text = INSTALL_SH.read_text()
        self.assertIn("https://pmskill.ztocc.work/skills/ui-ux-pro-max-${UIUX_TAG}.tar.gz", text)
        self.assertIn("https://pmskill.ztocc.work/skills/impeccable-${IMPECCABLE_TAG}.tar.gz", text)
        self.assertIn("for m in site ghfast gitmirror github", text)
        self.assertLess(text.index("pmskill.ztocc.work/skills/ui-ux"),
                        text.index("for m in site ghfast gitmirror github"))
        self.assertIn("--max-time 240", text)

    # ---- preset 自动创建超时 --------------------------------------------
    def test_preset_install_timeout_fails_with_hint(self):
        path = self.bin / "slow-cli"
        path.write_text(f'''#!/bin/sh
if [ "$1" = "install" ]; then sleep 5; exit 0; fi
if [ "$1" = "marketplace" ] && [ "$2" = "enable" ]; then
  echo "Select an active preset before enabling marketplace packages" >&2
  exit 1
fi
exec {CLI} "$@"
''')
        path.chmod(0o755)
        result = self.install(CLI=str(path), PMSKILL_PRESET_TIMEOUT="1")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("装好了", result.stdout)
        self.assertIn("自动建 preset 超时（1 秒）", result.stdout + result.stderr)

    # ---- ego-browser 提示 -------------------------------------------------
    def test_notes_missing_ego_browser(self):
        self.preinstall_skills()
        result = self.install(agent="uier", PATH=self.isolated_path(with_npx=False))
        self.assert_success(result)
        self.assertIn("没装 ego-browser", result.stdout)
        self.assertIn("ego lite", result.stdout)

    def test_cher_only_has_no_ego_browser_note(self):
        result = self.install()
        self.assert_success(result)
        self.assertNotIn("ego-browser", result.stdout)

    # ---- 收尾例子按已装 agent 出 ----------------------------------------
    def test_wrapper_cli_gets_actionable_error(self):
        # 指到 bun 包装脚本时给出「请指向 dist/cli/index.js」，而不是后面的「无法读取已安装列表」
        proc = subprocess.run(
            [sys.executable, "-c", "import tests.test_install as t; t.resolve_cli()"],
            capture_output=True, text=True, env={**os.environ, "OH_MY_CLI_JS": str(REPO / "install.sh")},
            cwd=str(REPO),
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("dist/cli/index.js", proc.stderr)

    def test_setup_script_is_runnable_by_ai(self):
        # 产品经理把一句话发给 AI，AI 跑的就是这个脚本
        path = REPO / "setup.sh"
        self.assertTrue(path.is_file())
        self.assertTrue(os.access(path, os.X_OK), "setup.sh 需要可执行")
        text = path.read_text(encoding="utf-8")
        for item in ("pmskill.ztocc.work/setup.sh", "pmskill.ztocc.work/install.sh",
                     "brew install node", "bun.sh/install", "ego-browser",
                     "用 uier 检查这个页面"):
            self.assertIn(item, text, f"setup.sh 缺少 {item}")
        proc = subprocess.run(["/bin/bash", "-n", str(path)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_final_summary_uses_display_names(self):
        # PM 看到的是 uier / cher，不是内部 id cher/uier
        self.preinstall_skills()
        result = self.install(agent="cher uier")
        self.assert_success(result)
        line = next(l for l in result.stdout.splitlines() if "agent 列表里会多出" in l)
        self.assertIn("uier", line)
        self.assertIn("cher", line)
        self.assertNotIn("cher/uier", line)
        self.assertNotIn("cher/cher", line)
        self.assertLess(line.index("cher"), line.index("uier"))

    def test_examples_for_cher_only_do_not_mention_uier(self):
        result = self.install()
        self.assert_success(result)
        self.assertIn("用 cher 审这次改动", result.stdout)
        self.assertNotIn("用 uier", result.stdout)

    def test_examples_for_uier_mention_uier(self):
        self.preinstall_skills()
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assertIn("用 uier 改", result.stdout)

    def test_examples_for_default_install_include_both(self):
        self.preinstall_skills()
        result = self.install(agent="cher uier")
        self.assert_success(result)
        self.assertIn("用 uier 改", result.stdout)
        self.assertIn("用 cher 审这次改动", result.stdout)

    def test_examples_for_default_install_include_prder(self):
        self.preinstall_skills()
        result = self.install(agent=None)
        self.assert_success(result)
        self.assertIn("用 prder 写", result.stdout)

    def test_examples_for_prder_mention_prder(self):
        result = self.install(agent="prder")
        self.assert_success(result)
        self.assertIn("用 prder 写", result.stdout)
        self.assertNotIn("用 uier", result.stdout)
        self.assertNotIn("用 cher 审", result.stdout)

    def test_notes_installed_ego_browser(self):
        fake = self.bin / "ego-browser"
        fake.write_text("#!/bin/sh\nexit 0\n")
        fake.chmod(0o755)
        self.preinstall_skills()
        result = self.install(agent="uier", PATH=self.isolated_path(with_npx=False))
        self.assert_success(result)
        self.assertIn("ego-browser：已装", result.stdout)
        self.assertNotIn("没装 ego-browser", result.stdout)

    # ---- uier 提示 -----------------------------------------------------
    # ---- impeccable 引擎不默认预热 ---------------------------------------
    def test_engine_not_warmed_by_default(self):
        self.preinstall_skills()
        log = self.fake_engine()
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assertIn("引擎没预热", result.stdout + result.stderr)
        self.assertFalse(log.exists(), "默认安装不该调用 impeccable launcher")

    def test_engine_warmed_when_requested(self):
        self.preinstall_skills()
        log = self.fake_engine()
        result = self.install(agent="uier", PMSKILL_WARM_ENGINE="1")
        self.assert_success(result)
        self.assertEqual(log.read_text().split(), ["--version"])
        self.assertIn("引擎就绪", result.stdout)

    def test_engine_failure_is_optional(self):
        self.preinstall_skills()
        self.fake_engine(body="exit 1")
        result = self.install(agent="uier", PMSKILL_WARM_ENGINE="1")
        self.assert_success(result)
        self.assertIn("引擎没下下来", result.stderr)

    def test_uier_session_bundle_mentions_inheritance(self):
        self.preinstall_skills()
        result = self.install(agent="uier")
        self.assert_success(result)
        self.assertIn("继承当前会话", result.stdout)
        self.assertNotIn("不是继承会话", result.stdout)

    def test_uier_explicit_bundle_does_not_claim_inheritance(self):
        self.preinstall_skills()
        result = self.install(version="1.0.0", agent="uier")
        self.assert_success(result)
        self.assertNotIn("继承当前会话", result.stdout)
        self.assertIn("不是继承会话", result.stdout)

    # ---- 安装输出不喷原始 JSON ------------------------------------------
    def test_install_output_hides_raw_cli_json(self):
        result = self.install()
        self.assert_success(result)
        self.assertIn(f"✓ cher/cher@{LATEST['cher']} 已导入", result.stdout)
        self.assertNotIn('"manifest"', result.stdout)
        self.assertNotIn('"enabled": true', result.stdout)
        self.assertLess(len(result.stdout.splitlines()), 60)

    # ---- 双击脚本 install.command ---------------------------------------
    def test_install_command_is_executable(self):
        self.assertTrue(COMMAND_SH.is_file(), f"缺少 {COMMAND_SH}")
        self.assertTrue(os.access(COMMAND_SH, os.X_OK), "install.command 不可执行")
        text = COMMAND_SH.read_text()
        self.assertIn("install.sh", text)
        self.assertIn("open https://pmskill.ztocc.work", text)

    def test_install_command_opens_site_on_success(self):
        result = self.run_command()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("装好了。回到 OpenCode，说一句：用 uier 检查这个页面", result.stdout)
        self.assertIn("https://pmskill.ztocc.work/", (self.tmp / "open.log").read_text())
        self.assertEqual(self.installed_version(), LATEST["cher"])

    def test_install_command_holds_on_failure(self):
        result = self.run_command(OCR_AGENT="bogus")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("安装没完成，把上面的输出发给技术同事", result.stdout)
        self.assertFalse((self.tmp / "open.log").exists(), "失败时不该打开浏览器")


if __name__ == "__main__":
    unittest.main()
