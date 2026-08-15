#!/usr/bin/env python3
"""Receive GitHub push webhooks and deploy spurringventures.com."""
import hashlib
import hmac
import json
import logging
import os
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = os.environ.get("WEBHOOK_SECRET", "")
DEPLOY_SCRIPT = os.environ.get("DEPLOY_SCRIPT", "/opt/spurring/deploy.sh")
LISTEN_HOST = os.environ.get("WEBHOOK_HOST", "127.0.0.1")
LISTEN_PORT = int(os.environ.get("WEBHOOK_PORT", "9000"))
BRANCH_REF = os.environ.get("DEPLOY_REF", "refs/heads/main")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("spurring-webhook")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        log.info("%s - " + fmt, self.address_string(), *args)

    def _send(self, code, body=b"ok"):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send(200, b"spurring webhook")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        signature = self.headers.get("X-Hub-Signature-256", "")
        expected = "sha256=" + hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
        if not SECRET or not hmac.compare_digest(signature, expected):
            self._send(401, b"invalid signature")
            return

        event = self.headers.get("X-GitHub-Event", "")
        if event == "ping":
            self._send(200, b"pong")
            return
        if event != "push":
            self._send(200, b"ignored")
            return

        payload = json.loads(body.decode("utf-8"))
        ref = payload.get("ref", "")
        if ref != BRANCH_REF:
            self._send(200, b"ignored branch")
            return

        log.info("Deploying %s %s", ref, payload.get("after", ""))
        subprocess.Popen(
            ["bash", DEPLOY_SCRIPT],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        self._send(200, b"deploy started")


if __name__ == "__main__":
    if not SECRET:
        raise SystemExit("WEBHOOK_SECRET is required")
    server = HTTPServer((LISTEN_HOST, LISTEN_PORT), Handler)
    log.info("Listening on %s:%s", LISTEN_HOST, LISTEN_PORT)
    server.serve_forever()
