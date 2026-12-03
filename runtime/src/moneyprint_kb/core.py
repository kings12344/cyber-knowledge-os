from __future__ import annotations
import hashlib, json, os, re, sqlite3, time
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import yaml

SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS documents(path TEXT PRIMARY KEY, hash TEXT NOT NULL, title TEXT NOT NULL, mtime_ns INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS chunks(id TEXT PRIMARY KEY, path TEXT NOT NULL, title TEXT NOT NULL, heading TEXT NOT NULL, body TEXT NOT NULL, hash TEXT NOT NULL);
CREATE VIRTUAL TABLE IF NOT EXISTS fts USING fts5(id UNINDEXED,title,heading,body,path UNINDEXED,tokenize='unicode61 remove_diacritics 2');
CREATE TABLE IF NOT EXISTS resources(id TEXT PRIMARY KEY, kind TEXT, name TEXT, path TEXT, version TEXT, status TEXT, trust TEXT, aliases TEXT, dependencies TEXT);
"""

def repo_root(root=None):
    p=Path(root or Path.cwd()).resolve()
    for x in (p,*p.parents):
        if (x/'REGISTRY/SKILL-REGISTRY.yaml').is_file() and (x/'FOLDER-ROUTES.yaml').is_file(): return x
    raise FileNotFoundError('Run from cyber-knowledge-os root or pass --root')

def db_path(root):
    return Path(os.environ['MPKB_DB']).expanduser().resolve() if os.getenv('MPKB_DB') else root/'.mpkb/index.sqlite3'

def load_registry(root):
    data=yaml.safe_load((root/'REGISTRY/SKILL-REGISTRY.yaml').read_text(encoding='utf-8')) or {}
    rows=[]
    for section,kind in [('skills','skill'),('libraries','library'),('tools','tool'),('models','model'),('datasets','dataset'),('collections','collection')]:
        for x in data.get(section,[]) or []:
            rid=str(x.get('id','')).strip(); rel=str(x.get('path','')).strip()
            if not rid or not rel: continue
            target=(root/rel).resolve()
            if not target.is_relative_to(root): raise ValueError(f'Resource path escapes repository: {rel}')
            if not target.is_file(): raise FileNotFoundError(f'Registered path does not exist: {rel}')
            rows.append((rid,kind,str(x.get('name') or rid),rel,str(x.get('version','1.0.0')),str(x.get('status','registered')),str(x.get('trust','unreviewed')),'|'.join(map(str,x.get('aliases',[]) or [])),'|'.join(map(str,x.get('dependencies',[]) or []))))
    return rows

def chunks_for(rel,text):
    title=Path(rel).stem.replace('-',' ').replace('_',' ').title(); heading=title; buf=[]; out=[]
    def flush():
        body='\\n'.join(buf).strip()
        if body:
            key=hashlib.sha256((rel+'\\0'+heading+'\\0'+body).encode()).hexdigest()[:20]
            out.append((f'doc:{rel}#{key}',title,heading,body))
        buf.clear()
    for line in text.splitlines():
        m=re.match(r'^#{1,6}\\s+(.+?)\\s*#*\\s*$',line)
        if m: flush(); heading=m.group(1).strip()
        else: buf.append(line)
    flush()
    if not out and text.strip(): out=[(f'doc:{rel}#{hashlib.sha256((rel+text).encode()).hexdigest()[:20]}',title,title,text[:12000])]
    return out

def connect(db):
    db.parent.mkdir(parents=True,exist_ok=True); con=sqlite3.connect(db)
    try: con.execute('CREATE VIRTUAL TABLE IF NOT EXISTS _probe USING fts5(x)'); con.execute('DROP TABLE _probe')
    except sqlite3.OperationalError as e: con.close(); raise RuntimeError('This Python SQLite build lacks FTS5') from e
    con.executescript(SCHEMA); return con

def index(root,db):
    root=root.resolve(); con=connect(db); counts={'scanned':0,'indexed_or_updated':0,'unchanged':0,'removed':0}
    try:
      with con:
        resources=load_registry(root)
        con.executemany('INSERT INTO resources VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET kind=excluded.kind,name=excluded.name,path=excluded.path,version=excluded.version,status=excluded.status,trust=excluded.trust,aliases=excluded.aliases,dependencies=excluded.dependencies',resources)
        live=set()
        for p in root.rglob('*'):
          if not p.is_file() or p.suffix.lower() not in {'.md','.yaml','.yml'} or any(s in {'.git','.mpkb','.venv','__pycache__'} for s in p.parts): continue
          rel=p.relative_to(root).as_posix(); live.add(rel); counts['scanned']+=1; raw=p.read_bytes(); h=hashlib.sha256(raw).hexdigest(); st=p.stat()
          old=con.execute('SELECT hash FROM documents WHERE path=?',(rel,)).fetchone()
          if old and old[0]==h: counts['unchanged']+=1; continue
          text=raw.decode('utf-8',errors='replace'); title=next((z.lstrip('# ').strip() for z in text.splitlines() if z.startswith('#') and z.lstrip('# ').strip()),p.stem)
          con.execute('DELETE FROM fts WHERE id IN (SELECT id FROM chunks WHERE path=?)',(rel,)); con.execute('DELETE FROM chunks WHERE path=?',(rel,))
          con.execute('INSERT INTO documents VALUES(?,?,?,?) ON CONFLICT(path) DO UPDATE SET hash=excluded.hash,title=excluded.title,mtime_ns=excluded.mtime_ns',(rel,h,title,st.st_mtime_ns))
          for cid,t,heading,body in chunks_for(rel,text):
            con.execute('INSERT INTO chunks VALUES(?,?,?,?,?,?)',(cid,rel,t,heading,body,h)); con.execute('INSERT INTO fts VALUES(?,?,?,?,?)',(cid,t,heading,body,rel))
          counts['indexed_or_updated']+=1
        oldpaths={r[0] for r in con.execute('SELECT path FROM documents')}
        for rel in oldpaths-live:
          con.execute('DELETE FROM fts WHERE id IN (SELECT id FROM chunks WHERE path=?)',(rel,)); con.execute('DELETE FROM chunks WHERE path=?',(rel,)); con.execute('DELETE FROM documents WHERE path=?',(rel,)); counts['removed']+=1
        ids={r[0] for r in con.execute('SELECT id FROM resources')}; valid={r[0] for r in resources}
        con.executemany('DELETE FROM resources WHERE id=?',[(i,) for i in ids-valid])
        counts['registered_resources']=len(resources)
    finally: con.close()
    return counts

def resolve(root,key):
    rows=load_registry(root)
    for r in rows:
      if r[0]==key or key.casefold().strip() in [a.casefold().strip() for a in r[7].split('|') if a]:
        return dict(zip(['resource_id','resource_type','name','canonical_path','version','status','trust','aliases','dependencies'],[r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7].split('|') if r[7] else [],r[8].split('|') if r[8] else []]))
    return None

def search(db,query,limit=8):
    terms=re.findall(r'[\\w.-]+',query,flags=re.UNICODE); expr=' AND '.join('"'+t.replace('"','""')+'"' for t in terms)
    if not expr: return []
    con=sqlite3.connect(db); con.row_factory=sqlite3.Row
    try:
      rows=con.execute('SELECT c.id,c.path,c.title,c.heading,c.body,c.hash,bm25(fts,0,2,1.5,1,0) rank FROM fts JOIN chunks c ON c.id=fts.id WHERE fts MATCH ? ORDER BY rank LIMIT ?', (expr,max(1,min(int(limit),100)))).fetchall()
      return [dict(item_id=r['id'],path=r['path'],title=r['title'],heading=r['heading'],excerpt=' '.join(r['body'].split())[:700],content_hash=r['hash'],score=-r['rank']) for r in rows]
    finally: con.close()

class Runtime:
  def __init__(self,root,db): self.root=root; self.db=db; self.cache={}
  def resolve(self,key): return resolve(self.root,key)
  def search(self,q,n=8):
    k=(' '.join(q.casefold().split()),n)
    if k not in self.cache:
      self.cache[k]=search(self.db,q,n)
      if len(self.cache)>256: self.cache.pop(next(iter(self.cache)))
    return self.cache[k]
  def health(self):
    c=sqlite3.connect(self.db)
    try: return {'status':'ok','documents':c.execute('select count(*) from documents').fetchone()[0],'chunks':c.execute('select count(*) from chunks').fetchone()[0],'resources':c.execute('select count(*) from resources').fetchone()[0],'external_ai_used':False}
    finally: c.close()
  def retrieve(self,q,n=5): return {'query':q,'results':self.search(q,n),'result_count':len(self.search(q,n)),'external_ai_used':False}

def serve(rt,host='127.0.0.1',port=8765):
  class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,obj,status=200):
      b=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
      u=urlparse(self.path); q=parse_qs(u.query)
      if u.path=='/health': return self.send(rt.health())
      if u.path=='/resolve':
        x=rt.resolve(q.get('id',[''])[0]); return self.send({'resource':x},200 if x else 404)
      if u.path in ['/search','/retrieve']:
        term=q.get('q',[''])[0]
        if not term.strip(): return self.send({'error':'q is required'},400)
        try: n=int(q.get('limit',['8'])[0])
        except ValueError: return self.send({'error':'limit must be integer'},400)
        return self.send({'query':term,'results':rt.search(term,n),'external_ai_used':False} if u.path=='/search' else rt.retrieve(term,n))
      return self.send({'error':'not found'},404)
  print(f'Knowledge API listening on http://{host}:{port}'); server=ThreadingHTTPServer((host,port),H)
  try: server.serve_forever()
  except KeyboardInterrupt: pass
  finally: server.server_close()
