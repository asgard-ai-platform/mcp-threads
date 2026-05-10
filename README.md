# mcp-threads

這個專案目前先完成 Threads API 的第一版介接，並採用 `uv` + `src` layout，範圍包含：

- 讀取自己的 Threads profile
- 讀取自己的 Threads 貼文
- 讀取 publishing limit
- 讀取 mentions
- 讀取自己的 replies
- 建立並發佈文字貼文
- 透過 MCP tools 暴露上述能力

## 必要環境變數

```bash
export THREADS_TOKEN="account token"
export THREADS_USER_ID="Threads user id"
export THREADS_API_VERSION="v1.0"
```

目前先假設 token 會直接由外部提供，CLI 會優先讀取 `THREADS_TOKEN`。
如果同時存在舊的 `THREADS_ACCESS_TOKEN`，會把它當成備援。

## 用 uv 執行

安裝或同步環境：

```bash
uv sync
```

執行 CLI：

```bash
uv run mcp-threads --help
```

如果你只是想保留根目錄入口，也可以：

```bash
uv run python main.py --help
```

執行 MCP server：

```bash
uv run mcp-threads serve
```

相容別名仍可使用：

```bash
uv run mcp-threads-server
```

最少需求如下：

- `me` 需要 `THREADS_TOKEN`
- `posts` 需要 `THREADS_TOKEN`
- `publishing-limit` 需要 `THREADS_TOKEN`
- `mentions` 需要 `THREADS_TOKEN`
- `replies` 需要 `THREADS_TOKEN`
- `post-text` 需要 `THREADS_TOKEN`

如果沒有設定 `THREADS_USER_ID`，程式會先呼叫 `/me` 自動取得 id，再繼續發文。

## 權限

- `me` 需要 `threads_basic`
- `posts` 需要 `threads_basic`
- `publishing-limit` 需要 `threads_basic`，查貼文額度時常用 `quota_usage,config`
- `mentions` 需要 `threads_basic`、`threads_manage_mentions`
- `replies` 需要 `threads_basic`、`threads_read_replies`
- `post-text --reply-to-id` 需要 `threads_manage_replies`

## 使用方式

讀取自己的 Threads profile：

```bash
uv run mcp-threads me
```

讀取自己的貼文：

```bash
uv run mcp-threads posts --limit 10
```

讀取發文額度：

```bash
uv run mcp-threads publishing-limit
```

讀取 mentions：

```bash
uv run mcp-threads mentions --limit 10
```

讀取自己的 replies：

```bash
uv run mcp-threads replies --limit 10
```

建立並發佈文字貼文：

```bash
uv run mcp-threads post-text "Hello from Threads API"
```

附上主題標籤與連結預覽卡：

```bash
uv run mcp-threads post-text "這是測試貼文" --topic-tag MCP --link-attachment https://example.com
```

發一篇回覆：

```bash
uv run mcp-threads post-text "收到" --reply-to-id <THREADS_MEDIA_ID>
```

## 注意事項

- Threads 文字貼文上限為 500 字元。
- Threads 發文是兩段式流程：先建立 container，再 publish。
- `posts` 支援 `--since`、`--until`、`--limit`。
- `mentions` 與 `replies` 都支援 `--since`、`--until`、`--limit`。
- `serve` 會啟動 MCP stdio server；`mcp-threads-server` 目前保留作為相容別名。
- MCP server 目前使用 stdio transport，tool 名稱如下：`threads_profile_me`、`threads_posts_list`、`threads_publishing_limit`、`threads_mentions_list`、`threads_replies_list`、`threads_post_text`。

## MCP 整合

如果要把這個 server 掛到支援 MCP 的 client，可直接執行：

```bash
uv run mcp-threads serve
```

如果是需要 command/args 設定的 MCP host，可使用：

```json
{
	"mcpServers": {
		"threads": {
			"command": "uv",
			"args": [
				"--directory",
				"/Users/poyu/Codes/mcp-threads",
				"run",
				"mcp-threads",
				"serve"
			]
		}
	}
}
```
