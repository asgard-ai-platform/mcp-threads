from __future__ import annotations

import json
import mimetypes
import os
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any


DEFAULT_API_VERSION = "v1.0"
DEFAULT_SCOPES = ("threads_basic", "threads_content_publish")
AUTHORIZE_BASE_URL = "https://threads.net/oauth/authorize"
GRAPH_BASE_URL = "https://graph.threads.net"


class ThreadsAPIError(RuntimeError):
    pass


@dataclass(slots=True)
class ThreadsConfig:
    app_id: str
    app_secret: str
    redirect_uri: str
    access_token: str | None = None
    user_id: str | None = None
    api_version: str = DEFAULT_API_VERSION

    @classmethod
    def from_env(cls) -> "ThreadsConfig":
        access_token = os.getenv("THREADS_TOKEN") or os.getenv("THREADS_ACCESS_TOKEN")
        return cls(
            app_id=os.getenv("THREADS_APP_ID", ""),
            app_secret=os.getenv("THREADS_APP_SECRET", ""),
            redirect_uri=os.getenv("THREADS_REDIRECT_URI", ""),
            access_token=access_token,
            user_id=os.getenv("THREADS_USER_ID"),
            api_version=os.getenv("THREADS_API_VERSION", DEFAULT_API_VERSION),
        )


def _encode_multipart_form_data(fields: dict[str, Any]) -> tuple[bytes, str]:
    boundary = f"----ThreadsBoundary{secrets.token_hex(16)}"
    parts: list[bytes] = []

    for key, value in fields.items():
        if value is None:
            continue

        filename = None
        content_type = "text/plain; charset=utf-8"
        content = value

        if isinstance(value, tuple):
            filename, content = value
            content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"

        if not isinstance(content, bytes):
            content = str(content).encode("utf-8")

        disposition = f'Content-Disposition: form-data; name="{key}"'
        if filename:
            disposition += f'; filename="{filename}"'

        parts.extend(
            [
                f"--{boundary}\r\n".encode("utf-8"),
                f"{disposition}\r\n".encode("utf-8"),
                f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"),
                content,
                b"\r\n",
            ]
        )

    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


class ThreadsClient:
    def __init__(self, config: ThreadsConfig) -> None:
        self.config = config
        self._cached_user_id: str | None = config.user_id

    def authorization_url(
        self,
        scopes: tuple[str, ...] = DEFAULT_SCOPES,
        state: str | None = None,
    ) -> str:
        self._require("app_id", self.config.app_id)
        self._require("redirect_uri", self.config.redirect_uri)

        query = {
            "client_id": self.config.app_id,
            "redirect_uri": self.config.redirect_uri,
            "scope": ",".join(scopes),
            "response_type": "code",
        }
        if state:
            query["state"] = state

        return f"{AUTHORIZE_BASE_URL}?{urllib.parse.urlencode(query)}"

    def exchange_code(self, code: str) -> dict[str, Any]:
        self._require("app_id", self.config.app_id)
        self._require("app_secret", self.config.app_secret)
        self._require("redirect_uri", self.config.redirect_uri)
        self._require("code", code)

        payload = {
            "client_id": self.config.app_id,
            "client_secret": self.config.app_secret,
            "grant_type": "authorization_code",
            "redirect_uri": self.config.redirect_uri,
            "code": code,
        }
        return self._request(
            "POST",
            "/oauth/access_token",
            data=payload,
            include_access_token=False,
            use_version_prefix=False,
            multipart=True,
        )

    def exchange_long_lived_token(self, short_lived_token: str) -> dict[str, Any]:
        self._require("app_secret", self.config.app_secret)
        self._require("short_lived_token", short_lived_token)

        return self._request(
            "GET",
            "/access_token",
            params={
                "grant_type": "th_exchange_token",
                "client_secret": self.config.app_secret,
                "access_token": short_lived_token,
            },
            include_access_token=False,
            use_version_prefix=False,
        )

    def refresh_long_lived_token(self, long_lived_token: str | None = None) -> dict[str, Any]:
        token = long_lived_token or self.config.access_token
        self._require("access_token", token)

        return self._request(
            "GET",
            "/refresh_access_token",
            params={
                "grant_type": "th_refresh_token",
                "access_token": token,
            },
            include_access_token=False,
            use_version_prefix=False,
        )

    def get_me(self, fields: tuple[str, ...] | None = None) -> dict[str, Any]:
        requested_fields = fields or (
            "id",
            "username",
            "name",
            "threads_profile_picture_url",
            "threads_biography",
            "is_verified",
        )
        return self._request(
            "GET",
            "/me",
            params={"fields": ",".join(requested_fields)},
        )

    def get_mentions(
        self,
        fields: tuple[str, ...] | None = None,
        since: int | None = None,
        until: int | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        user_id = self._get_user_id()
        params: dict[str, Any] = {}
        if fields:
            params["fields"] = ",".join(fields)
        if since is not None:
            params["since"] = since
        if until is not None:
            params["until"] = until
        if limit is not None:
            params["limit"] = limit

        return self._request("GET", f"/{user_id}/mentions", params=params)

    def get_threads(
        self,
        fields: tuple[str, ...] | None = None,
        since: str | None = None,
        until: str | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        user_id = self._get_user_id()
        params: dict[str, Any] = {}
        if fields:
            params["fields"] = ",".join(fields)
        if since is not None:
            params["since"] = since
        if until is not None:
            params["until"] = until
        if limit is not None:
            params["limit"] = limit

        return self._request("GET", f"/{user_id}/threads", params=params)

    def get_publishing_limit(self, fields: tuple[str, ...] | None = None) -> dict[str, Any]:
        user_id = self._get_user_id()
        params: dict[str, Any] = {}
        if fields:
            params["fields"] = ",".join(fields)

        return self._request("GET", f"/{user_id}/threads_publishing_limit", params=params)

    def get_user_replies(
        self,
        fields: tuple[str, ...] | None = None,
        since: int | None = None,
        until: int | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        user_id = self._get_user_id()
        params: dict[str, Any] = {}
        if fields:
            params["fields"] = ",".join(fields)
        if since is not None:
            params["since"] = since
        if until is not None:
            params["until"] = until
        if limit is not None:
            params["limit"] = limit

        return self._request("GET", f"/{user_id}/replies", params=params)

    def create_text_post(
        self,
        text: str,
        topic_tag: str | None = None,
        link_attachment: str | None = None,
        reply_to_id: str | None = None,
    ) -> dict[str, Any]:
        user_id = self._get_user_id()
        self._require("text", text)

        if len(text) > 500:
            raise ThreadsAPIError("文字貼文上限為 500 個字元")

        payload = {
            "media_type": "TEXT",
            "text": text,
            "topic_tag": topic_tag,
            "link_attachment": link_attachment,
            "reply_to_id": reply_to_id,
        }

        return self._request("POST", f"/{user_id}/threads", data=payload)

    def publish_post(self, creation_id: str) -> dict[str, Any]:
        user_id = self._get_user_id()
        self._require("creation_id", creation_id)
        return self._request(
            "POST",
            f"/{user_id}/threads_publish",
            data={"creation_id": creation_id},
        )

    def create_and_publish_text_post(
        self,
        text: str,
        topic_tag: str | None = None,
        link_attachment: str | None = None,
        reply_to_id: str | None = None,
        publish_wait_seconds: float = 0.0,
    ) -> dict[str, Any]:
        container = self.create_text_post(
            text=text,
            topic_tag=topic_tag,
            link_attachment=link_attachment,
            reply_to_id=reply_to_id,
        )
        creation_id = container.get("id")
        self._require("creation_id", creation_id)

        if publish_wait_seconds > 0:
            time.sleep(publish_wait_seconds)

        published = self.publish_post(str(creation_id))
        return {
            "container": container,
            "published": published,
        }

    def _get_user_id(self) -> str:
        if self._cached_user_id:
            return self._cached_user_id

        profile = self.get_me(("id",))
        user_id = profile.get("id")
        self._require("user_id", user_id)
        self._cached_user_id = str(user_id)
        self.config.user_id = self._cached_user_id
        return self._cached_user_id

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        include_access_token: bool = True,
        use_version_prefix: bool = True,
        multipart: bool = False,
    ) -> dict[str, Any]:
        query = dict(params or {})
        body = None
        headers: dict[str, str] = {"Accept": "application/json"}

        if include_access_token:
            self._require("access_token", self.config.access_token)
            if method.upper() == "GET":
                query["access_token"] = self.config.access_token
            else:
                data = dict(data or {})
                data["access_token"] = self.config.access_token

        prefix = f"/{self.config.api_version}" if use_version_prefix else ""
        url = f"{GRAPH_BASE_URL}{prefix}{path}"
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"

        if data is not None:
            cleaned = {key: value for key, value in data.items() if value is not None}
            if multipart:
                body, content_type = _encode_multipart_form_data(cleaned)
            else:
                body = urllib.parse.urlencode(cleaned).encode("utf-8")
                content_type = "application/x-www-form-urlencoded"
            headers["Content-Type"] = content_type

        request = urllib.request.Request(url, data=body, method=method.upper(), headers=headers)

        try:
            with urllib.request.urlopen(request) as response:
                payload = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            payload = exc.read().decode("utf-8", errors="replace")
            raise ThreadsAPIError(self._build_error_message(exc.code, payload)) from exc
        except urllib.error.URLError as exc:
            raise ThreadsAPIError(f"無法連線到 Threads API: {exc.reason}") from exc

        try:
            return json.loads(payload)
        except json.JSONDecodeError as exc:
            raise ThreadsAPIError(f"Threads API 回傳非 JSON 內容: {payload}") from exc

    @staticmethod
    def _build_error_message(status_code: int, payload: str) -> str:
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            return f"Threads API HTTP {status_code}: {payload}"

        if isinstance(data, dict):
            error = data.get("error") or data
            if isinstance(error, dict):
                message = error.get("message") or error.get("error_message") or payload
                error_type = error.get("type") or error.get("error_type")
                error_code = error.get("code")
                detail = f"Threads API HTTP {status_code}"
                if error_type:
                    detail += f" {error_type}"
                if error_code is not None:
                    detail += f" ({error_code})"
                return f"{detail}: {message}"

        return f"Threads API HTTP {status_code}: {payload}"

    @staticmethod
    def _require(name: str, value: Any) -> None:
        if value in (None, ""):
            raise ThreadsAPIError(f"缺少必要設定: {name}")