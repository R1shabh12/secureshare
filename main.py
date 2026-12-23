import argparse,secrets,time,hmac,re
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
from cryptography.fernet import Fernet,InvalidToken


def write_new(path,data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f: f.write(data)


def keygen(path): write_new(path,Fernet.generate_key())


def encrypt(source,target,key):
    write_new(target,Fernet(Path(key).read_bytes()).encrypt(Path(source).read_bytes()))


def decrypt(source,key): return Fernet(Path(key).read_bytes()).decrypt(Path(source).read_bytes())


class Share:
    def __init__(self,data,name,seconds,now=None):
        self.data=data; self.name=re.sub(r'[^A-Za-z0-9._-]','_',name) or 'download.bin'
        self.token=secrets.token_urlsafe(24); self.expires=(time.monotonic() if now is None else now)+seconds
    def valid(self,token,now=None):
        now=time.monotonic() if now is None else now
        return now<self.expires and hmac.compare_digest(self.token.encode(),token.encode())


def serve(share,port):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass  # Do not log the download token.
        def do_GET(self):
            if not share.valid(self.path.removeprefix('/download/')) or not self.path.startswith('/download/'):
                self.send_error(404); return
            self.send_response(200); self.send_header('Content-Type','application/octet-stream'); self.send_header('Content-Disposition',f'attachment; filename="{share.name}"'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(share.data))); self.end_headers(); self.wfile.write(share.data)
    with HTTPServer(('127.0.0.1',port),Handler) as server:
        server.timeout=.5; print(f'http://127.0.0.1:{server.server_port}/download/{share.token}',flush=True)
        try:
            while time.monotonic()<share.expires: server.handle_request()
        except KeyboardInterrupt: pass


if __name__=='__main__':
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest='action',required=True)
    s.add_parser('key').add_argument('path')
    for action in ('encrypt','decrypt'):
        sub=s.add_parser(action); sub.add_argument('source'); sub.add_argument('target'); sub.add_argument('--key',required=True)
    sub=s.add_parser('share'); sub.add_argument('source'); sub.add_argument('--key',required=True); sub.add_argument('--name',default='download.bin'); sub.add_argument('--minutes',type=float,default=5); sub.add_argument('--port',type=int,default=8765); args=p.parse_args()
    try:
        if args.action=='key': keygen(args.path)
        elif args.action=='encrypt': encrypt(args.source,args.target,args.key)
        elif args.action=='decrypt': write_new(args.target,decrypt(args.source,args.key))
        else:
            if not 0<args.minutes<=60: p.error('Minutes must be between 0 and 60')
            serve(Share(decrypt(args.source,args.key),args.name,args.minutes*60),args.port)
    except (OSError,ValueError,InvalidToken) as e: p.exit(1,f'Could not complete operation: {type(e).__name__}: {e}\n')
