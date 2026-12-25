from __future__ import annotations

import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from orchestrator.audit import AuditLog
from orchestrator.human_queue import HumanQueueStore, extract_bearer, token_authorized
from orchestrator.paths import LOGS_DIR


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="人类门禁 Web/IM 队列适配层")
    parser.add_argument("command", choices=["serve", "list", "decide"], help="serve 启动本地接口；list/decide 为 CLI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--queue-dir", default=str(LOGS_DIR / "human_queue"))
    parser.add_argument("--audit", default=str(LOGS_DIR / "audit.jsonl"))
    parser.add_argument("--decision-id", default=None)
    parser.add_argument("--decision", default=None)
    parser.add_argument("--notes", default="")
    parser.add_argument("--answers", default=None, help="澄清回答，JSON 数组")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    store = HumanQueueStore(Path(args.queue_dir), audit=AuditLog(Path(args.audit)))
    if args.command == "list":
        if not token_authorized(os.environ.get("MAS_HUMAN_TOKEN")):
            store.audit.write("human_auth_failed", reason="unauthorized_list")
            print("unauthorized", file=sys.stderr)
            sys.exit(3)
        print(json.dumps({"tasks": store.list_pending()}, ensure_ascii=False, indent=2))
        return
    if args.command == "decide":
        if not args.decision_id or not args.decision:
            print("decide 需要 --decision-id 和 --decision", file=sys.stderr)
            sys.exit(2)
        payload: dict[str, Any] = {"decision": args.decision, "notes": args.notes}
        if args.answers:
            payload["answers"] = json.loads(args.answers)
        try:
            result = store.submit(
                args.decision_id,
                payload,
                authorized=token_authorized(os.environ.get("MAS_HUMAN_TOKEN")),
            )
        except PermissionError:
            print("unauthorized", file=sys.stderr)
            sys.exit(3)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    serve(store, args.host, args.port)


def serve(store: HumanQueueStore, host: str, port: int) -> None:
    if not (os.environ.get("MAS_HUMAN_TOKEN") or "").strip():
        print("缺少 MAS_HUMAN_TOKEN，拒绝启动无鉴权接口", file=sys.stderr)
        sys.exit(2)

    Handler = make_handler(store)
    server = ThreadingHTTPServer((host, port), Handler)
    print(json.dumps({"serve": f"http://{host}:{port}", "queue_dir": str(store.root)}, ensure_ascii=False))
    server.serve_forever()


def make_handler(store: HumanQueueStore):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if not token_authorized(extract_bearer(self.headers.get("Authorization"))):
                store.audit.write("human_auth_failed", reason="unauthorized_query")
                self._send(401, {"error": "unauthorized"})
                return
            if parsed.path == "/human/tasks":
                query = parse_qs(parsed.query)
                status = (query.get("status") or ["pending"])[0]
                if status != "pending":
                    self._send(400, {"error": "only status=pending is supported"})
                    return
                self._send(200, {"tasks": store.list_pending()})
                return
            if parsed.path.startswith("/human/tasks/"):
                decision_id = parsed.path.rsplit("/", 1)[-1]
                task = store.get_task(decision_id)
                if not task:
                    self._send(404, {"error": "task not found"})
                    return
                self._send(200, task)
                return
            self._send(404, {"error": "not found"})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            prefix = "/human/tasks/"
            suffix = "/decision"
            if not (parsed.path.startswith(prefix) and parsed.path.endswith(suffix)):
                self._send(404, {"error": "not found"})
                return
            decision_id = parsed.path[len(prefix) : -len(suffix)]
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8") or "{}")
            except json.JSONDecodeError:
                self._send(400, {"error": "invalid json"})
                return
            authorized = token_authorized(extract_bearer(self.headers.get("Authorization")))
            try:
                result = store.submit(decision_id, payload, authorized=authorized)
            except PermissionError:
                self._send(401, {"error": "unauthorized"})
                return
            except KeyError:
                self._send(404, {"error": "task not found"})
                return
            except Exception as exc:
                store.audit.write(
                    "human_decision_rejected",
                    decision_id=decision_id,
                    reason=str(exc),
                )
                self._send(400, {"error": str(exc)})
                return
            self._send(200, result)

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send(self, status: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return Handler


if __name__ == "__main__":
    main()
