"""Keeps a Render free Web Service awake. Standard library only (no new packages).

1. Starts a tiny HTTP server on $PORT. Render needs an open port, otherwise the
   deploy fails with "No open ports detected".
2. Pings the service's own public URL every 10 minutes. Render puts a free
   service to sleep after 15 minutes without incoming HTTP traffic.

The public URL comes from RENDER_EXTERNAL_URL (Render sets it automatically).
To override it, set SELF_URL in the Render environment variables.
"""
import logging
import os
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.getenv("PORT", "10000"))
SELF_URL = os.getenv("SELF_URL") or os.getenv("RENDER_EXTERNAL_URL")
PING_EVERY = 10 * 60  # seconds, must stay under Render's 15 minute idle limit


class _Handler(BaseHTTPRequestHandler):
  def _ok(self, body=True):
    self.send_response(200)
    self.send_header("Content-Type", "text/plain; charset=utf-8")
    self.end_headers()
    if body:
      self.wfile.write(b"bot is running")

  def do_GET(self):
    self._ok()

  def do_HEAD(self):
    self._ok(body=False)

  def log_message(self, *args):  # keep the logs clean
    pass


def _serve():
  try:
    ThreadingHTTPServer(("0.0.0.0", PORT), _Handler).serve_forever()
  except OSError as e:
    # e.g. another part of the app already listens on this port
    logging.warning("keepalive: web server not started (%s)", e)


def _ping_loop():
  time.sleep(60)  # give the server time to come up
  while True:
    try:
      req = urllib.request.Request(SELF_URL, headers={"User-Agent": "keepalive"})
      with urllib.request.urlopen(req, timeout=15) as r:
        logging.info("keepalive ping -> %s", r.status)
    except Exception as e:
      logging.warning("keepalive ping failed: %s", e)
    time.sleep(PING_EVERY)


def start_keepalive():
  threading.Thread(target=_serve, daemon=True, name="keepalive-server").start()
  if SELF_URL:
    threading.Thread(target=_ping_loop, daemon=True, name="keepalive-ping").start()
  else:
    logging.info("keepalive: RENDER_EXTERNAL_URL / SELF_URL not set, self-ping disabled")