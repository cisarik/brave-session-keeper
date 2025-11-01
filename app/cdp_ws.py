
# -*- coding: utf-8 -*-
# Slovenské komentáre — Minimal CDP client (bez externých knižníc)

import base64, hashlib, json, os, socket, ssl, struct, time
import urllib.request, urllib.parse
from . import config

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

class WSClient:
    """Jednoduchý WebSocket klient pre textové rámce (stačí na CDP)."""
    def __init__(self, host, port, path, use_ssl=False, timeout=3.0):
        self.host, self.port, self.path = host, port, path
        self.use_ssl, self.timeout = use_ssl, timeout
        self.sock = None
        self._connect()

    def _connect(self):
        s = socket.create_connection((self.host, self.port), timeout=self.timeout)
        if self.use_ssl:
            ctx = ssl.create_default_context()
            s = ctx.wrap_socket(s, server_hostname=self.host)
        self.sock = s
        self.sock.settimeout(self.timeout)

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {self.path} HTTP/1.1\r\n"
            f"Host: {self.host}:{self.port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            f"Origin: http://{self.host}\r\n"
            "\r\n"
        ).encode("ascii")
        self.sock.sendall(req)
        resp = self._read_http_response()
        if " 101 " not in resp.split("\r\n",1)[0]:
            raise RuntimeError("WebSocket handshake failed: " + resp.splitlines()[0])
        expected = base64.b64encode(hashlib.sha1((key + GUID).encode("ascii")).digest()).decode("ascii")
        if expected.lower() not in resp.lower():
            raise RuntimeError("Invalid Sec-WebSocket-Accept")

    def _read_http_response(self) -> str:
        data = b""
        while b"\r\n\r\n" not in data:
            chunk = self.sock.recv(4096)
            if not chunk: break
            data += chunk
        return data.decode("iso-8859-1", errors="ignore")

    def _read_exact(self, n: int) -> bytes:
        out = b""
        while len(out) < n:
            chunk = self.sock.recv(n - len(out))
            if not chunk:
                raise RuntimeError("Socket closed")
            out += chunk
        return out

    def send_text(self, text: str):
        payload = text.encode("utf-8")
        header = bytearray([0x81])  # FIN + text
        L = len(payload); mask_bit = 0x80
        if L < 126:
            header.append(mask_bit | L)
        elif L < (1<<16):
            header.append(mask_bit | 126); header += struct.pack("!H", L)
        else:
            header.append(mask_bit | 127); header += struct.pack("!Q", L)
        mask = os.urandom(4); header += mask
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(header + masked)

    def recv_text(self) -> str:
        b1 = self._read_exact(1)[0]; b2 = self._read_exact(1)[0]
        opcode = b1 & 0x0F; masked = (b2 & 0x80)!=0; L = (b2 & 0x7F)
        if L == 126: L = struct.unpack("!H", self._read_exact(2))[0]
        elif L == 127: L = struct.unpack("!Q", self._read_exact(8))[0]
        mkey = self._read_exact(4) if masked else b""
        payload = self._read_exact(L) if L else b""
        if opcode == 0x9:  # ping
            self._send_pong(payload); return self.recv_text()
        if opcode == 0xA:  # pong
            return self.recv_text()
        if opcode == 0x8:  # close
            raise RuntimeError("WebSocket closed by server")
        if masked:
            payload = bytes(b ^ mkey[i % 4] for i, b in enumerate(payload))
        return payload.decode("utf-8", errors="ignore")

    def _send_pong(self, payload: bytes):
        header = bytearray([0x8A])  # FIN + pong
        L = len(payload)
        if L < 126: header.append(L)
        elif L < (1<<16): header.append(126); header += struct.pack("!H", L)
        else: header.append(127); header += struct.pack("!Q", L)
        self.sock.sendall(header + payload)

    def close(self):
        try: self.sock.close()
        except: pass

class CDP:
    """Jednoduchý CDP JSON-RPC klient nad WebSocketom."""
    def __init__(self, ws: WSClient):
        self.ws = ws; self._id = 1

    def call(self, method: str, params=None, sessionId=None, timeout=None):
        if timeout is None: timeout = config.CDP_RPC_TIMEOUT
        rid = self._id; self._id += 1
        msg = {"id": rid, "method": method}
        if params is not None: msg["params"] = params
        if sessionId: msg["sessionId"] = sessionId
        self.ws.send_text(json.dumps(msg))
        end = time.time() + timeout
        while time.time() < end:
            raw = self.ws.recv_text()
            try: obj = json.loads(raw)
            except: continue
            if isinstance(obj, dict) and obj.get("id") == rid:
                if "error" in obj:
                    raise RuntimeError(f"{method} error: {obj['error']}")
                return obj.get("result", {})
        raise TimeoutError(f"Timeout waiting for {method}")

    # Browser domain
    def browser_get_window_for_target(self, targetId, timeout=None):
        return self.call("Browser.getWindowForTarget", {"targetId": targetId}, timeout=timeout)

    def browser_get_window_bounds(self, windowId, timeout=None):
        return self.call("Browser.getWindowBounds", {"windowId": windowId}, timeout=timeout)

    def browser_set_window_bounds(self, windowId, bounds, timeout=None):
        return self.call("Browser.setWindowBounds", {"windowId": windowId, "bounds": bounds}, timeout=timeout)

    # Target domain
    def target_get_targets(self, timeout=None):                 return self.call("Target.getTargets", timeout=timeout)
    def target_create_target(self, timeout=None, **kwargs):     return self.call("Target.createTarget", kwargs, timeout=timeout)
    def target_attach(self, targetId, flatten=True, timeout=None): return self.call("Target.attachToTarget", {"targetId": targetId, "flatten": flatten}, timeout=timeout)
    def target_detach(self, sessionId, timeout=None):           return self.call("Target.detachFromTarget", {"sessionId": sessionId}, timeout=timeout)
    def target_activate(self, targetId, timeout=None):          return self.call("Target.activateTarget", {"targetId": targetId}, timeout=timeout)

    # Page domain (session-scoped)
    def page_bring_to_front(self, sessionId, timeout=None):     return self.call("Page.bringToFront", {}, sessionId=sessionId, timeout=timeout)
    def runtime_evaluate(self, sessionId, expr, timeout=None):  return self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True}, sessionId=sessionId, timeout=timeout)

def get_ws_url(host, port):
    """Získa URL na browser WebSocket z /json/version."""
    with urllib.request.urlopen(f"http://{host}:{port}/json/version", timeout=1.5) as resp:
        data = json.load(resp)
    wsurl = data.get("webSocketDebuggerUrl")
    if not wsurl:
        raise RuntimeError("webSocketDebuggerUrl not found (spustený Brave s --remote-debugging-port=?)")
    u = urllib.parse.urlparse(wsurl)
    secure = (u.scheme == "wss")
    hostname = u.hostname or host
    port = u.port or (443 if secure else 80)
    path = u.path + (("?" + u.query) if u.query else "")
    return hostname, port, path, secure
