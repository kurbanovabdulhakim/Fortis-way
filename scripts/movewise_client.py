# -*- coding: utf-8 -*-
"""
Lightweight, fail-fast MoveWise (CargoFlow) CRM REST API client.
Stdlib-only (urllib.request, json, ssl), strict timeouts, structured error handling.
"""

import json
import os
import socket
import ssl
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from scripts.config import load_env

DEFAULT_BASE_URL = "https://app.movewise.ru/api/v1"
DEFAULT_TIMEOUT = 10.0


class MoveWiseClient:
    """HTTP client for CargoFlow / MoveWise CRM API v1."""

    def __init__(
        self,
        token: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        login_username: str | None = None,
        login_password: str | None = None,
    ):
        env = load_env()
        if token is None:
            token = os.environ.get("MOVEWISE_TOKEN") or env.get("MOVEWISE_TOKEN") or env.get("CARGOFLOW_TOKEN") or ""
        self.token = token.strip()
        self.login_username = (login_username if login_username is not None else (os.environ.get("MOVEWISE_LOGIN") or env.get("MOVEWISE_LOGIN") or "")).strip()
        self.login_password = (login_password if login_password is not None else (os.environ.get("MOVEWISE_PASSWORD") or env.get("MOVEWISE_PASSWORD") or "")).strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = float(timeout)
        self._ssl_ctx = ssl.create_default_context()

    def _build_headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "FortisWay-Agent/1.0",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(
        self,
        method: str,
        path: str,
        body: dict | None = None,
        params: dict | None = None,
        require_auth: bool = True,
        _retried_auth: bool = False,
    ) -> dict:
        """Executes a single fail-fast HTTP request with strict timeout and auto-relogin on 401."""
        if require_auth and not self.token:
            if self.login_username and self.login_password and not _retried_auth:
                login_res = self.login(self.login_username, self.login_password)
                if not login_res.get("ok"):
                    return login_res
            else:
                return {
                    "ok": False,
                    "status": 0,
                    "error_code": "NO_TOKEN",
                    "error": "Не задан токен авторизации MoveWise (MOVEWISE_TOKEN в .env).",
                }

        url = f"{self.base_url}/{path.lstrip('/')}"
        if params:
            clean_params = {k: v for k, v in params.items() if v is not None and v != ""}
            if clean_params:
                url = f"{url}?{urllib.parse.urlencode(clean_params)}"

        data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, headers=self._build_headers(), method=method.upper())

        try:
            with urllib.request.urlopen(req, context=self._ssl_ctx, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                parsed = json.loads(raw) if raw.strip() else {}
                return {"ok": True, "status": resp.status, "data": parsed}
        except urllib.error.HTTPError as e:
            raw_err = ""
            try:
                raw_err = e.read().decode("utf-8", errors="replace")
                err_json = json.loads(raw_err) if raw_err.strip() else {}
            except Exception:
                err_json = {"error": raw_err or str(e)}

            err_msg = err_json.get("error") or err_json.get("message") or str(e)
            if e.code == 401 and require_auth and not _retried_auth and self.login_username and self.login_password:
                login_res = self.login(self.login_username, self.login_password)
                if login_res.get("ok"):
                    return self._request(method, path, body=body, params=params, require_auth=require_auth, _retried_auth=True)
            code = "UNAUTHORIZED" if e.code == 401 else f"HTTP_{e.code}"
            return {
                "ok": False,
                "status": e.code,
                "error_code": code,
                "error": err_msg,
                "details": err_json,
            }
        except (socket.timeout, TimeoutError) as e:
            return {
                "ok": False,
                "status": 0,
                "error_code": "TIMEOUT",
                "error": f"Таймаут запроса к MoveWise ({self.timeout}с): {e}",
            }
        except urllib.error.URLError as e:
            if isinstance(e.reason, (socket.timeout, TimeoutError)):
                return {
                    "ok": False,
                    "status": 0,
                    "error_code": "TIMEOUT",
                    "error": f"Таймаут соединения с MoveWise ({self.timeout}с): {e.reason}",
                }
            return {
                "ok": False,
                "status": 0,
                "error_code": "NETWORK_ERROR",
                "error": f"Ошибка сети при обращении к MoveWise: {e.reason}",
            }
        except Exception as e:
            return {
                "ok": False,
                "status": 0,
                "error_code": "UNEXPECTED_ERROR",
                "error": f"Непредвиденная ошибка клиента MoveWise: {e}",
            }

    def login(self, login_name: str, password: str) -> dict:
        """Authenticates via /auth/login and stores returned token in memory."""
        res = self._request(
            "POST",
            "/auth/login",
            body={"login": login_name, "password": password},
            require_auth=False,
        )
        if res["ok"] and isinstance(res["data"], dict):
            tok = res["data"].get("token") or res["data"].get("access_token")
            if tok:
                self.token = str(tok).strip()
        return res

    def get_me(self) -> dict:
        return self._request("GET", "/auth/me")

    def test_connection(self) -> dict:
        """Non-destructive connection check."""
        me = self.get_me()
        if not me["ok"]:
            return me
        user = me["data"]
        return {
            "ok": True,
            "user": user.get("name") or user.get("full_name") or user.get("email"),
            "user_id": user.get("id"),
            "role": user.get("role"),
        }

    def list_requests(self, q: str = "", limit: int = 20, offset: int = 0) -> dict:
        return self._request("GET", "/requests", params={"q": q, "limit": limit, "offset": offset})

    def get_request(self, request_id: int | str) -> dict:
        return self._request("GET", f"/requests/{request_id}")

    def create_request(self, title: str = "Новая заявка", **extra_fields) -> dict:
        payload = {"title": title}
        payload.update({k: v for k, v in extra_fields.items() if v is not None})
        return self._request("POST", "/requests", body=payload)

    def update_request(self, request_id: int | str, payload: dict) -> dict:
        clean = {k: v for k, v in payload.items() if v is not None}
        return self._request("PATCH", f"/requests/{request_id}", body=clean)

    def set_route(self, request_id: int | str, points: list[dict]) -> dict:
        """Sets route points: [{'kind': 'loading', 'address': '...'}, {'kind': 'unloading', 'address': '...'}]."""
        return self._request("PUT", f"/requests/{request_id}/route", body={"points": points})

    def move_stage(self, request_id: int | str, stage_id: int | str) -> dict:
        return self._request("POST", f"/requests/{request_id}/move", body={"stage_id": stage_id})

    def search_clients(self, q: str = "") -> dict:
        return self._request("GET", "/directories/clients", params={"q": q})

    def create_client(self, name: str, phone: str = "", inn: str = "", **extra) -> dict:
        payload = {"name": name}
        if phone:
            payload["phone"] = phone
        if inn:
            payload["inn"] = inn
        payload.update({k: v for k, v in extra.items() if v is not None})
        return self._request("POST", "/directories/clients", body=payload)
