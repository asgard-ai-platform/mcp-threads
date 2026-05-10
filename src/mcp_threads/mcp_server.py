from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from mcp_threads.client import ThreadsClient, ThreadsConfig


mcp = FastMCP("threads", json_response=True)


def _client() -> ThreadsClient:
    return ThreadsClient(ThreadsConfig.from_env())


@mcp.tool()
def threads_profile_me(fields: list[str] | None = None) -> dict[str, Any]:
    """Read the authenticated Threads profile.

    Args:
        fields: Optional list of Threads profile fields to request.
    """
    return _client().get_me(tuple(fields) if fields else None)


@mcp.tool()
def threads_posts_list(
    fields: list[str] | None = None,
    since: str | None = None,
    until: str | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    """List posts created by the authenticated Threads user.

    Args:
        fields: Optional list of post fields to request.
        since: Optional start time accepted by the Threads API.
        until: Optional end time accepted by the Threads API.
        limit: Optional page size.
    """
    return _client().get_threads(
        fields=tuple(fields) if fields else None,
        since=since,
        until=until,
        limit=limit,
    )


@mcp.tool()
def threads_publishing_limit(fields: list[str] | None = None) -> dict[str, Any]:
    """Read current publishing quota usage for the authenticated Threads user.

    Args:
        fields: Optional list of quota fields such as quota_usage/config or reply_quota_usage/reply_config.
    """
    return _client().get_publishing_limit(tuple(fields) if fields else None)


@mcp.tool()
def threads_mentions_list(
    fields: list[str] | None = None,
    since: int | None = None,
    until: int | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    """List public Threads posts that mention the authenticated user.

    Args:
        fields: Optional list of media fields to request.
        since: Optional start Unix timestamp.
        until: Optional end Unix timestamp.
        limit: Optional page size.
    """
    return _client().get_mentions(
        fields=tuple(fields) if fields else None,
        since=since,
        until=until,
        limit=limit,
    )


@mcp.tool()
def threads_replies_list(
    fields: list[str] | None = None,
    since: int | None = None,
    until: int | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    """List replies created by the authenticated Threads user.

    Args:
        fields: Optional list of reply fields to request.
        since: Optional start Unix timestamp.
        until: Optional end Unix timestamp.
        limit: Optional page size.
    """
    return _client().get_user_replies(
        fields=tuple(fields) if fields else None,
        since=since,
        until=until,
        limit=limit,
    )


@mcp.tool()
def threads_post_text(
    text: str,
    topic_tag: str | None = None,
    link_attachment: str | None = None,
    reply_to_id: str | None = None,
    publish_wait_seconds: float = 0.0,
) -> dict[str, Any]:
    """Create and publish a text Threads post or reply.

    Args:
        text: Post body text, up to 500 characters.
        topic_tag: Optional topic tag without a leading #.
        link_attachment: Optional preview link attachment.
        reply_to_id: Optional target media ID to publish as a reply.
        publish_wait_seconds: Optional wait time before publish.
    """
    return _client().create_and_publish_text_post(
        text=text,
        topic_tag=topic_tag,
        link_attachment=link_attachment,
        reply_to_id=reply_to_id,
        publish_wait_seconds=publish_wait_seconds,
    )


def main() -> None:
    mcp.run(transport="stdio")
