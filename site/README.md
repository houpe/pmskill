# pmskill.ztocc.work 部署

主页与字体都在本目录；C 服务器上是 `/opt/pmskill-site`。

## 字体

`fonts/newsreader-var.woff2`、`fonts/inter-var.woff2` 来自 Fontsource（开源）：

- Newsreader — SIL Open Font License 1.1，近似 Claude 的 Copernicus（衬线标题）
- Inter — SIL Open Font License 1.1，近似 Claude 的 Styrene B（无衬线正文）

Claude 的 Copernicus / Styrene B 是 Anthropic 私有字体，不可分发，所以用上面两个自托管替代。

## 部署

```bash
scp index.html root@43.142.62.70:/opt/pmskill-site/
scp -r fonts root@43.142.62.70:/opt/pmskill-site/
```

站点由 `pmskill-site` nginx 容器（shared_edge 网络）提供，Caddy 站点块在 `/opt/caddy/Caddyfile` 末尾。
改完 Caddyfile 执行 `docker exec caddy caddy reload --config /etc/caddy/Caddyfile`。
