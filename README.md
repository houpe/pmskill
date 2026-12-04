# cher

只读代码审查 agent，给 [oh-my-opencode-slim](https://github.com/alvinunreal/oh-my-opencode-slim) 用。审一段改动，出一份中文分级缺陷报告：严重 / 高 / 中 / 低，外加「规格缺口」单列。不改代码。

装完在 agent 面板里就叫 `cher`。

## 装

一行（国内走 jsdelivr 镜像）：

```bash
curl -fsSL https://cdn.jsdelivr.net/gh/houpe/ocr-reviewer@v1.0.1/install.sh | bash
```

直连 GitHub：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/ocr-reviewer/main/install.sh | bash
```

clone 下来跑：

```bash
git clone https://github.com/houpe/ocr-reviewer.git && cd ocr-reviewer && ./install.sh
```

手动三步：

```bash
curl -fsSL https://cdn.jsdelivr.net/gh/houpe/ocr-reviewer@v1.0.1/packages/cher/1.0.1.json -o /tmp/cher.json
bunx oh-my-opencode-slim marketplace import /tmp/cher.json
bunx oh-my-opencode-slim marketplace enable cher/cher --user
```

需要 [bun](https://bun.sh)。装完**重启 opencode**，agent 面板里出现 `cher`。

install.sh 会自动按 `jsdelivr → github → gitmirror → ghfast` 顺序试下载源，npm 源默认 `registry.npmmirror.com`。想强制某个源：`MIRROR=github ./install.sh`。

卸载：

```bash
bunx oh-my-opencode-slim marketplace uninstall cher/cher --global
```

真正审一次：

```
用 cher 审 feature/x 分支相对 main 的改动
```

## 它会做什么

1. 先定范围（工作区 / 分支对比 / 单次提交），环境自检 ocr、git、python3 是否齐，缺了就降级并在报告开头写明走的是哪条降级路径
2. 先找规格（README、docs、PR 描述、docstring），再看代码
3. 范围自检：`mode`、`merge_base`、文件守恒，参数没生效会在报告里暴露
4. 逐文件过 9 项通用缺陷 + 42 条业务不变式 + 影响面
5. 严重/高必须给可达路径或反例，给不出就降级
6. 判不了的进「规格缺口」，不硬判

## 格式说明

`packages/cher/1.0.1.json` 是 marketplace 的 v3 bundle（`{"manifest": {...}}`），字段按官方 `alvin/debugger` 的结构对齐：

- `id`: `cher/cher`，`agentName`: `cher`，`displayName`: `Cher`
- `compatibility.plugin`: `>=3.0.0-beta.11 <4.0.0`
- `model: {"source": "session"}` —— 用当前会话的模型
- `tools: ["read","glob","grep","bash"]` —— 审查要能读文件、跑 git 和 ocr
- `routing`: `lane` / `delegateWhen` / `avoid` / `stats` 四段，缺 `stats` 会被拒
- `prompt`: 完整审查流程，42 条不变式已内联，不依赖外部文件

## 升级

改 `prompt` 或字段后把 `version` 提到 `1.0.2`，文件名同步改成 `1.0.2.json`，`install.sh` 里的默认 `VERSION` 一起改，重跑安装。同版本号内容变了会被 digest 锁挡住（报 `already locked with a different identity or digest`），脚本里已先 uninstall 规避。
