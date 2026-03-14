"""
api_client.py
-------------
Async HTTP client for all API calls in the Divano UI.

Usage:
    from ui.views.api_client import ApiClient

    self._api = ApiClient()           # lightweight — shares one QNAM
    self._api.get("/clients/", self._on_loaded, self._on_error)
    self._api.post("/clients/", data, self._on_saved, self._on_error)

    # To disable automatic error toasts:
    self._api = ApiClient(use_toast=False)
"""


from __future__ import annotations

import json
from typing import Callable

from PyQt6.QtCore import QUrl, QByteArray
from PyQt6.QtNetwork import (
    QNetworkAccessManager,
    QNetworkReply,
    QNetworkRequest,
)

from ui.widgets.toast import ToastAlert

BASE_URL = "http://localhost:8000/api/v1"


# ── Singleton QNAM ────────────────────────────────────────────────────────────
# One QNetworkAccessManager per application is the Qt recommendation.
# It maintains a connection pool and DNS cache shared across all requests.
_shared_nam: QNetworkAccessManager | None = None


def _get_nam() -> QNetworkAccessManager:
    global _shared_nam
    if _shared_nam is None:
        _shared_nam = QNetworkAccessManager()
    return _shared_nam


# ── Helpers ───────────────────────────────────────────────────────────────────

_JSON_CONTENT_TYPE = "application/json"

OnSuccess = Callable[[dict | list], None]
OnError   = Callable[[str], None]


def _make_request(endpoint: str) -> QNetworkRequest:
    """Build a QNetworkRequest for the given endpoint."""
    return QNetworkRequest(QUrl(f"{BASE_URL}{endpoint}"))


def _json_body(data: dict) -> QByteArray:
    return QByteArray(json.dumps(data).encode("utf-8"))


# ── ApiClient ─────────────────────────────────────────────────────────────────

class ApiClient:
    """
    Thin wrapper around Qt's async HTTP stack.

    Every view can create its own ApiClient() instance — they all share
    a single underlying QNetworkAccessManager for efficient connection
    pooling (no parent needed).

    All network calls are non-blocking. Results are delivered via
    callbacks:
        on_success(data: dict | list)   — called with parsed JSON
        on_error(message: str)          — called on network or HTTP error
    """

    def __init__(self, use_toast: bool = True):
        self._nam = _get_nam()
        self._use_toast = use_toast


    # ── GET ───────────────────────────────────────────────────────────────────

    def get(self, endpoint: str, on_success: OnSuccess, on_error: OnError | None = None):
        req   = _make_request(endpoint)
        reply = self._nam.get(req)
        reply.finished.connect(lambda: self._handle(reply, on_success, on_error))

    # ── POST ──────────────────────────────────────────────────────────────────

    def post(self, endpoint: str, data: dict, on_success: OnSuccess, on_error: OnError | None = None):
        req = _make_request(endpoint)
        req.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, _JSON_CONTENT_TYPE)
        reply = self._nam.post(req, _json_body(data))
        reply.finished.connect(lambda: self._handle(reply, on_success, on_error))

    # ── PUT ───────────────────────────────────────────────────────────────────

    def put(self, endpoint: str, data: dict, on_success: OnSuccess, on_error: OnError | None = None):
        req = _make_request(endpoint)
        req.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, _JSON_CONTENT_TYPE)
        reply = self._nam.put(req, _json_body(data))
        reply.finished.connect(lambda: self._handle(reply, on_success, on_error))

    # ── PATCH ─────────────────────────────────────────────────────────────────

    def patch(self, endpoint: str, data: dict, on_success: OnSuccess, on_error: OnError | None = None):
        req = _make_request(endpoint)
        req.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, _JSON_CONTENT_TYPE)
        reply = self._nam.sendCustomRequest(req, b"PATCH", _json_body(data))
        reply.finished.connect(lambda: self._handle(reply, on_success, on_error))

    # ── DELETE ────────────────────────────────────────────────────────────────

    def delete(self, endpoint: str, on_success: OnSuccess, on_error: OnError | None = None):
        req   = _make_request(endpoint)
        reply = self._nam.deleteResource(req)
        reply.finished.connect(lambda: self._handle(reply, on_success, on_error))

    # ── Response handler ──────────────────────────────────────────────────────

    def _handle(
        self,
        reply: QNetworkReply,
        on_success: OnSuccess,
        on_error: OnError | None,
    ):
        try:
            net_error = reply.error()

            # ── Network-level error (timeout, DNS, connection refused, …) ─────
            if net_error != QNetworkReply.NetworkError.NoError:
                msg = reply.errorString()
                self._dispatch_error(msg, on_error)
                return

            # ── HTTP-level error (4xx / 5xx) ───────────────────────────────────
            status = reply.attribute(
                QNetworkRequest.Attribute.HttpStatusCodeAttribute
            )
            raw = bytes(reply.readAll())

            if status is not None and not (200 <= status < 300):
                # Try to extract a detail message from the JSON body
                try:
                    body = json.loads(raw.decode("utf-8"))
                    msg  = body.get("detail") or body.get("message") or f"HTTP {status}"
                except Exception:
                    msg = f"HTTP {status}"
                self._dispatch_error(msg, on_error)
                return

            # ── Parse JSON ────────────────────────────────────────────────────
            try:
                data = json.loads(raw.decode("utf-8"))
                on_success(data)
            except Exception as exc:
                self._dispatch_error(f"JSON parse error: {exc}", on_error)

        finally:
            # Always release reply resources, even if an exception occurs above
            reply.deleteLater()

    def _dispatch_error(self, message: str, on_error: OnError | None):
        import logging
        logging.getLogger(__name__).warning("[ApiClient] %s", message)

        if self._use_toast:
            ToastAlert.show_message(None, message, "error")

        if on_error:
            on_error(message)