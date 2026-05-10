from __future__ import annotations

import argparse
import json
from typing import Any

from mcp_threads.client import DEFAULT_SCOPES, ThreadsAPIError, ThreadsClient, ThreadsConfig
from mcp_threads.mcp_server import main as run_mcp_server


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Threads API CLI wrapper")
    subparsers = parser.add_subparsers(dest="command", required=True)

    auth_url = subparsers.add_parser("auth-url", help="產生 Threads OAuth 授權網址")
    auth_url.add_argument("--state", default=None, help="OAuth state")
    auth_url.add_argument(
        "--scope",
        nargs="+",
        default=list(DEFAULT_SCOPES),
        help="授權 scope，預設為 threads_basic threads_content_publish",
    )

    exchange_code = subparsers.add_parser("exchange-code", help="用 code 換短期 token")
    exchange_code.add_argument("code", help="OAuth redirect 回來的 code")
    exchange_code.add_argument(
        "--long-lived",
        action="store_true",
        help="交換完短期 token 後，再繼續換成長期 token",
    )

    refresh_token = subparsers.add_parser("refresh-token", help="更新長期 token")
    refresh_token.add_argument("--access-token", default=None, help="長期 token；未提供時讀取環境變數")

    me = subparsers.add_parser("me", help="讀取自己的 Threads profile")
    me.add_argument(
        "--fields",
        nargs="+",
        default=["id", "username", "name", "threads_profile_picture_url", "threads_biography", "is_verified"],
        help="要查詢的欄位",
    )

    mentions = subparsers.add_parser("mentions", help="讀取被提及的 Threads 貼文")
    mentions.add_argument("--fields", nargs="+", default=None, help="要查詢的欄位")
    mentions.add_argument("--since", type=int, default=None, help="起始 Unix timestamp")
    mentions.add_argument("--until", type=int, default=None, help="結束 Unix timestamp")
    mentions.add_argument("--limit", type=int, default=None, help="筆數上限")

    posts = subparsers.add_parser("posts", help="讀取自己的 Threads 貼文")
    posts.add_argument("--fields", nargs="+", default=None, help="要查詢的欄位")
    posts.add_argument("--since", default=None, help="起始時間，可用日期或 timestamp")
    posts.add_argument("--until", default=None, help="結束時間，可用日期或 timestamp")
    posts.add_argument("--limit", type=int, default=None, help="筆數上限")

    publishing_limit = subparsers.add_parser("publishing-limit", help="讀取 Threads 發文額度")
    publishing_limit.add_argument(
        "--fields",
        nargs="+",
        default=["quota_usage", "config"],
        help="要查詢的欄位，預設為 quota_usage config",
    )

    replies = subparsers.add_parser("replies", help="讀取自己的 Threads 回覆")
    replies.add_argument("--fields", nargs="+", default=None, help="要查詢的欄位")
    replies.add_argument("--since", type=int, default=None, help="起始 Unix timestamp")
    replies.add_argument("--until", type=int, default=None, help="結束 Unix timestamp")
    replies.add_argument("--limit", type=int, default=None, help="筆數上限")

    post_text = subparsers.add_parser("post-text", help="建立並發佈文字貼文")
    post_text.add_argument("text", help="貼文文字內容")
    post_text.add_argument("--topic-tag", default=None, help="主題標籤，不需包含 #")
    post_text.add_argument("--link-attachment", default=None, help="要附加預覽卡的連結")
    post_text.add_argument("--reply-to-id", default=None, help="若是回覆貼文，填入目標貼文 ID")
    post_text.add_argument(
        "--publish-wait-seconds",
        type=float,
        default=0.0,
        help="建立 container 後等待幾秒再 publish，文字貼文預設 0 秒",
    )

    subparsers.add_parser("serve", help="啟動 MCP stdio server")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "serve":
        run_mcp_server()
        return

    config = ThreadsConfig.from_env()
    client = ThreadsClient(config)

    try:
        if args.command == "auth-url":
            result: dict[str, Any] | str = client.authorization_url(
                scopes=tuple(args.scope),
                state=args.state,
            )
        elif args.command == "exchange-code":
            result = client.exchange_code(args.code)
            if args.long_lived:
                result = {
                    "short_lived": result,
                    "long_lived": client.exchange_long_lived_token(result["access_token"]),
                }
        elif args.command == "refresh-token":
            result = client.refresh_long_lived_token(args.access_token)
        elif args.command == "me":
            result = client.get_me(tuple(args.fields))
        elif args.command == "mentions":
            result = client.get_mentions(
                fields=tuple(args.fields) if args.fields else None,
                since=args.since,
                until=args.until,
                limit=args.limit,
            )
        elif args.command == "posts":
            result = client.get_threads(
                fields=tuple(args.fields) if args.fields else None,
                since=args.since,
                until=args.until,
                limit=args.limit,
            )
        elif args.command == "publishing-limit":
            result = client.get_publishing_limit(tuple(args.fields) if args.fields else None)
        elif args.command == "replies":
            result = client.get_user_replies(
                fields=tuple(args.fields) if args.fields else None,
                since=args.since,
                until=args.until,
                limit=args.limit,
            )
        elif args.command == "post-text":
            result = client.create_and_publish_text_post(
                text=args.text,
                topic_tag=args.topic_tag,
                link_attachment=args.link_attachment,
                reply_to_id=args.reply_to_id,
                publish_wait_seconds=args.publish_wait_seconds,
            )
        else:
            parser.error(f"不支援的 command: {args.command}")
            return
    except ThreadsAPIError as exc:
        raise SystemExit(str(exc)) from exc

    if isinstance(result, str):
        print(result)
        return

    print(json.dumps(result, indent=2, ensure_ascii=False))