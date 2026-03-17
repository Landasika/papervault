#!/usr/bin/env python3
import http.server
import socketserver
import urllib.request
import urllib.error
from pathlib import Path

PORT = 18900
API_BASE = 'http://127.0.0.1:8000'
WEB_ROOT = Path(__file__).resolve().parent

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_ROOT), **kwargs)

    def _proxy(self):
        target = API_BASE + self.path
        length = int(self.headers.get('Content-Length', '0') or 0)
        body = self.rfile.read(length) if length > 0 else None

        req = urllib.request.Request(target, data=body, method=self.command)

        for k, v in self.headers.items():
            lk = k.lower()
            if lk in ('host', 'connection', 'content-length', 'accept-encoding'):
                continue
            req.add_header(k, v)

        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
                self.send_response(resp.getcode())
                for k, v in resp.getheaders():
                    lk = k.lower()
                    if lk in ('transfer-encoding', 'content-encoding', 'connection'):
                        continue
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            for k, v in e.headers.items():
                lk = k.lower()
                if lk in ('transfer-encoding', 'content-encoding', 'connection'):
                    continue
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            msg = ('proxy error: %s' % e).encode('utf-8')
            self.send_response(502)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.send_header('Content-Length', str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)

    def do_OPTIONS(self):
        if self.path.startswith('/api/'):
            self.send_response(204)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Headers', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET,POST,PUT,PATCH,DELETE,OPTIONS')
            self.end_headers()
        else:
            super().do_OPTIONS()

    def do_GET(self):
        if self.path.startswith('/api/'):
            return self._proxy()
        return super().do_GET()

    def do_POST(self):
        if self.path.startswith('/api/'):
            return self._proxy()
        self.send_error(405, 'Method Not Allowed')

    def do_PUT(self):
        if self.path.startswith('/api/'):
            return self._proxy()
        self.send_error(405, 'Method Not Allowed')

    def do_PATCH(self):
        if self.path.startswith('/api/'):
            return self._proxy()
        self.send_error(405, 'Method Not Allowed')

    def do_DELETE(self):
        if self.path.startswith('/api/'):
            return self._proxy()
        self.send_error(405, 'Method Not Allowed')


if __name__ == '__main__':
    with socketserver.ThreadingTCPServer(('0.0.0.0', PORT), Handler) as httpd:
        print(f'PaperVault frontend+proxy on http://0.0.0.0:{PORT}')
        httpd.serve_forever()
