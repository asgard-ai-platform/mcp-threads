# mcp-threads

這個專案目前先完成 Threads API 的第一版介接，並採用 `uv` + `src` layout，範圍包含：

- 產生 OAuth 授權網址
- 用 authorization code 換 short-lived token
- 把 short-lived token 換成 long-lived token
- 重新整理 long-lived token
- 讀取自己的 Threads profile
- 建立並發佈文字貼文

## 必要環境變數

```bash
export THREADS_APP_ID="你的 Threads App ID"
export THREADS_APP_SECRET="你的 Threads App Secret"
export THREADS_REDIRECT_URI="你在 Meta App 設定的 redirect URI"
export THREADS_ACCESS_TOKEN="使用者 access token"
export THREADS_USER_ID="Threads user id"
export THREADS_API_VERSION="v1.0"
```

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

最少需求如下：

- `auth-url` 需要 `THREADS_APP_ID`、`THREADS_REDIRECT_URI`
- `exchange-code` 需要 `THREADS_APP_ID`、`THREADS_APP_SECRET`、`THREADS_REDIRECT_URI`
- `me` 需要 `THREADS_ACCESS_TOKEN`
- `post-text` 需要 `THREADS_ACCESS_TOKEN`、`THREADS_USER_ID`

## 權限

第一版預設用到：

- `threads_basic`
- `threads_content_publish`

如果目前還在測試階段，Meta App 至少要把你的 Threads 帳號加入測試人員。

## 使用方式

產生授權網址：

```bash
uv run mcp-threads auth-url --state demo-state
```

用 code 換 token，並順便換成 long-lived token：

```bash
uv run mcp-threads exchange-code "<OAUTH_CODE>" --long-lived
```

讀取自己的 Threads profile：

```bash
uv run mcp-threads me
```

建立並發佈文字貼文：

```bash
uv run mcp-threads post-text "Hello from Threads API"
```

附上主題標籤與連結預覽卡：

```bash
uv run mcp-threads post-text "這是測試貼文" --topic-tag MCP --link-attachment https://example.com
```

## OAuth 流程摘要

1. 開啟 `auth-url` 產生的網址。
2. 使用者授權後，Meta 會 redirect 到 `THREADS_REDIRECT_URI?code=...`。
3. 把 `code` 拿去執行 `exchange-code`。
4. 如果要伺服器端長期使用，建議立刻換成 long-lived token。
5. 後續用 `THREADS_ACCESS_TOKEN` 和 `THREADS_USER_ID` 呼叫 API。

## 注意事項

- Threads 文字貼文上限為 500 字元。
- Threads 發文是兩段式流程：先建立 container，再 publish。
- 長期 token 的換取必須在伺服器端進行，不能把 app secret 暴露到前端。
- 如果之後要做 MCP server，建議把目前 CLI 的幾個能力包成 MCP tools：`threads_auth_url`、`threads_profile_me`、`threads_post_text`。
