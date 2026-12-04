# cher/ocr-reviewer

只读代码审查 agent，给 [oh-my-opencode-slim](https://github.com/alvinunreal/oh-my-opencode-slim) 用。审一段改动，出一份中文分级缺陷报告：严重 / 高 / 中 / 低，外加「规格缺口」单列。不改代码。

## 装

一行：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/ocr-reviewer/main/install.sh | bash
```

或者 clone 下来跑：

```bash
git clone https://github.com/houpe/ocr-reviewer.git && cd ocr-reviewer && ./install.sh
```

或者手动三步：

```bash
curl -fsSL https://raw.githubusercontent.com/houpe/ocr-reviewer/main/packages/ocr-reviewer/1.0.0.json -o /tmp/ocr-reviewer.json
bunx oh-my-opencode-slim marketplace import /tmp/ocr-reviewer.json
bunx oh-my-opencode-slim marketplace enable cher/ocr-reviewer --user
```

需要 [bun](https://bun.sh)。装完重启 opencode，agent 列表里出现 `ocr-reviewer`。

卸载：

```bash
bunx oh-my-opencode-slim marketplace uninstall cher/ocr-reviewer --global
```

真正审一次：

```
用 ocr-reviewer 审 feature/x 分支相对 main 的改动
```

## 它会做什么

1. 先定范围（工作区 / 分支对比 / 单次提交），环境自检 ocr、git、python3 是否齐，缺了就降级并在报告开头写明走的是哪条降级路径
2. 先找规格（README、docs、PR 描述、docstring），再看代码
3. 范围自检：`mode`、`merge_base`、文件守恒，参数没生效会在报告里暴露
4. 逐文件过 9 项通用缺陷 + 42 条业务不变式 + 影响面
5. 严重/高必须给可达路径或反例，给不出就降级
6. 判不了的进「规格缺口」，不硬判

## 格式说明

`packages/ocr-reviewer/1.0.0.json` 是 marketplace 的 v3 bundle（`{"manifest": {...}}`），字段按官方 `alvin/debugger` 的结构对齐：

- `id` / `agentName` / `version` / `author` / `license`
- `compatibility.plugin`: `>=3.0.0-beta.11 <4.0.0`
- `model: {"source": "session"}` —— 用当前会话的模型
- `tools: ["read","glob","grep","bash"]` —— 审查要能读文件、跑 git 和 ocr
- `routing`: `lane` / `delegateWhen` / `avoid` / `stats` 四段，缺 `stats` 会被拒
- `prompt`: 完整审查流程，42 条不变式已内联，不依赖外部文件

## 升级

改 `prompt` 或字段后把 `version` 提到 `1.0.1`，文件名同步改成 `1.0.1.json`，重跑 `install.sh`。同版本号内容变了会被 digest 锁挡住（报 `already locked with a different identity or digest`），必须先 uninstall。
