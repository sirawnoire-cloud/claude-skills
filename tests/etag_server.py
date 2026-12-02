#!/usr/bin/env python3
"""Tiny static server with ETag / If-None-Match support, for testing the updater.
usage: etag_server.py <root> <port> <request-log>"""
import hashlib, http.server, os, sys
root, port, logf = sys.argv[1], int(sys.argv[2]), sys.argv[3]

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = os.path.normpath(os.path.join(root, self.path.lstrip('/').split('?')[0]))
        if not p.startswith(os.path.abspath(root)) or not os.path.isfile(p):
            self.send_response(404); self.end_headers(); return
        data = open(p, 'rb').read()
        etag = '"%s"' % hashlib.sha256(data).hexdigest()[:16]
        inm = self.headers.get('If-None-Match')
        code = 304 if inm == etag else 200
        open(logf, 'a').write('%s %s %s\n' % (code, self.path, 'INM' if inm else '-'))
        self.send_response(code)
        self.send_header('ETag', etag)
        if code == 200:
            self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        if code == 200:
            self.wfile.write(data)

http.server.ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
