import argparse,json,statistics,time
from pathlib import Path
from .core import repo_root,db_path,index,Runtime,serve

def main():
 p=argparse.ArgumentParser(prog='mpkb'); p.add_argument('--root',type=Path); s=p.add_subparsers(dest='cmd',required=True)
 s.add_parser('index'); r=s.add_parser('resolve'); r.add_argument('key')
 for name in ['search','retrieve']:
  x=s.add_parser(name); x.add_argument('query'); x.add_argument('--limit',type=int,default=8)
 v=s.add_parser('serve'); v.add_argument('--host',default='127.0.0.1'); v.add_argument('--port',type=int,default=8765); s.add_parser('benchmark')
 a=p.parse_args(); root=repo_root(a.root); db=db_path(root)
 if a.cmd=='index': print(json.dumps(index(root,db),indent=2)); return
 rt=Runtime(root,db)
 if a.cmd=='resolve': print(json.dumps(rt.resolve(a.key),indent=2))
 elif a.cmd=='search': print(json.dumps(rt.search(a.query,a.limit),indent=2))
 elif a.cmd=='retrieve': print(json.dumps(rt.retrieve(a.query,a.limit),indent=2))
 elif a.cmd=='serve': serve(rt,a.host,a.port)
 elif a.cmd=='benchmark':
  samples=[]
  for q in ['knowledge retrieval','API authentication','source provenance','scope authorisation']:
   t=time.perf_counter(); rt.search(q,8); samples.append((time.perf_counter()-t)*1000)
  print(json.dumps({'queries':len(samples),'p50_ms':round(statistics.median(samples),3),'max_ms':round(max(samples),3),'note':'local smoke test; benchmark after indexing'},indent=2))
if __name__=='__main__': main()
