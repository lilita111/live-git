import os, json, re, subprocess, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = Path(os.environ.get("GITSTAGE_REPO", os.getcwd())).resolve()
UI = Path(__file__).with_name("index.html")
REG = ".gitstage.json"
TAG = re.compile(r"\[feature:([\w.-]+)\s+stage:([0-5])\]")
LOCK = threading.RLock()

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], stderr=subprocess.PIPE).decode(errors="replace").strip()

def revision(ref):
    return git("rev-parse", "--verify", "--end-of-options", ref+"^{commit}")

def head():
    return git("symbolic-ref", "--short", "HEAD")

def registry(ref, live=False):
    sha = revision(ref)
    base = git("log", "-1", "--format=%H", sha, "--", REG)
    try:
        data = json.loads(git("show", sha+":"+REG))
    except subprocess.CalledProcessError:
        data = {"version":1,"features":{}}
    commits = git("rev-list","--reverse","--topo-order",sha if not base else base+".."+sha).splitlines()
    if live:
        path = ROOT / REG
        if path.is_symlink():
            raise ValueError("Registry must not be a symlink")
        if path.exists():
            data = json.loads(path.read_text())
        cursor = data.get("processed")
        if cursor:
            if revision(cursor) == sha:
                commits = []
            else:
                commits = git("rev-list","--reverse","--topo-order",cursor+".."+sha).splitlines()
    for commit in commits:
        for name, stage in TAG.findall(git("show","-s","--format=%B",commit)):
            data["features"].setdefault(name, {"name":name})["stage"] = int(stage)
    data["processed"] = sha
    if live:
        save(data)
    return data

def save(data):
    path = ROOT / REG
    if path.is_symlink():
        raise ValueError("Registry must not be a symlink")
    tmp = ROOT / (REG+".tmp")
    if tmp.is_symlink():
        raise ValueError("Unsafe temporary path")
    tmp.write_text(json.dumps(data,indent=2)+"\n")
    tmp.replace(path)

class Handler(BaseHTTPRequestHandler):
    def reply(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        try:
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path == "/":
                self.send_response(200)
                self.send_header("Content-Type","text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(UI.read_bytes())
                return
            with LOCK:
                ref = q.get("ref",["HEAD"])[0]
                if u.path == "/api/repo":
                    data = {"name":ROOT.name,"head":head(),"branches":git("for-each-ref","--format=%(refname:short)","refs/heads","refs/remotes").splitlines()}
                elif u.path == "/api/state":
                    data = registry(ref, ref == head())
                elif u.path == "/api/history":
                    data = git("log","--format=%H%x1f%an%x1f%aI%x1f%s",revision(ref)).splitlines()
                elif u.path == "/api/diff":
                    data = git("show","--format=fuller","--stat","--patch",revision(ref))
                elif u.path == "/api/tree":
                    data = git("ls-tree","-r","--name-only",revision(ref)).splitlines()
                else:
                    return self.reply({"error":"Unknown endpoint"},404)
            self.reply(data)
        except Exception as e:
            self.reply({"error":str(e)},400)
    def do_POST(self):
        try:
            if self.path != "/api/state" or self.headers.get("Content-Type") != "application/json":
                raise ValueError("Invalid request")
            if self.headers.get("Origin") != "http://"+self.headers.get("Host",""):
                raise ValueError("Invalid origin")
            size = int(self.headers.get("Content-Length","0"))
            if not 0 < size <= 65536:
                raise ValueError("Invalid body size")
            body = json.loads(self.rfile.read(size))
            with LOCK:
                if body["ref"] != head():
                    raise ValueError("Only the checked-out branch is editable")
                data = registry(head(), True)
                key = body["key"]
                if not re.fullmatch(r"[\w.-]+",key):
                    raise ValueError("Invalid feature ID")
                if body.get("delete"):
                    data["features"].pop(key,None)
                else:
                    stage = body["stage"]
                    if type(stage) is not int or not 0 <= stage <= 5:
                        raise ValueError("Invalid stage")
                    data["features"][key] = {"name":str(body["name"]), "stage":stage}
                save(data)
            self.reply(data)
        except Exception as e:
            self.reply({"error":str(e)},400)

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
