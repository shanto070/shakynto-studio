"""Connect this tool to your YouTube channel, once. Finds the client file you downloaded, opens Google's own
sign-in page, and saves the permission in settings.json. Then copies the settings, for one GitHub secret."""
import http.server, json, secrets, subprocess, sys, urllib.parse, urllib.request, webbrowser
from pathlib import Path
HERE = Path(__file__).resolve().parent; SET = HERE / 'settings.json'
c = json.loads(SET.read_text('utf8')) if SET.exists() else {}
def copy():
    subprocess.run('clip', input=json.dumps(c), text=True, shell=True)
    print('\nCopied. In GitHub, open the page for the secret SHAKYNTO_SETTINGS and press Ctrl+V.\nDo not paste it anywhere else: it holds your keys.')
if '--copy' in sys.argv: copy(); sys.exit()
files = sorted((Path.home() / 'Downloads').glob('client_secret*.json'), key=lambda p: p.stat().st_mtime) + sorted(HERE.glob('client_secret*.json'))
if not files: sys.exit('No client_secret file in Downloads. In Google Cloud, create the Desktop client and press Download JSON first.')
k = json.loads(files[-1].read_text('utf8'))['installed']; state = secrets.token_urlsafe(24); got = {}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        q = {a: b[0] for a, b in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()}
        if q.get('state') == state: got.update(q)
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers(); self.wfile.write('<h1>হয়ে গেছে। এই পাতা বন্ধ করে কালো জানালায় ফিরে যান।</h1>'.encode())
srv = http.server.HTTPServer(('127.0.0.1', 0), H); back = f'http://127.0.0.1:{srv.server_port}'
webbrowser.open('https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode(dict(client_id=k['client_id'], redirect_uri=back, response_type='code',
    scope='https://www.googleapis.com/auth/youtube.upload', access_type='offline', prompt='consent select_account', state=state)))
print('Sign in with the account of the Shakynto channel and choose Shakynto.')
while not ('code' in got or 'error' in got): srv.handle_request()
if 'error' in got: sys.exit('Google said: ' + got['error'])
r = json.loads(urllib.request.urlopen('https://oauth2.googleapis.com/token', urllib.parse.urlencode(dict(code=got['code'], client_id=k['client_id'], client_secret=k['client_secret'], redirect_uri=back, grant_type='authorization_code')).encode(), timeout=60).read())
if not r.get('refresh_token'): sys.exit('Google sent no lasting permission. Run this again.')
c['yt'] = dict(id=k['client_id'], secret=k['client_secret'], refresh=r['refresh_token']); SET.write_text(json.dumps(c, indent=1), 'utf8'); print('YouTube is connected.'); copy()
