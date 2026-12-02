import json,os,urllib.request as U
H=os.environ.get("MAKEFUN_ENV_URL","http://localhost:8080")
def req(p,d=None):
 b=json.dumps(d or {}).encode()
 for _ in range(3):
  try:
   with U.urlopen(U.Request(f"{H}{p}",data=b,headers={'Content-Type':'application/json'} if b else {}),timeout=120) as f:
    return json.loads(f.read().decode())
  except: pass
SQS=[(r,2*j+(r%2)) for r in range(8) for j in range(4)]
SQM={(r,c):i for i,(r,c) in enumerate(SQS)}
J=[[] for _ in range(32)]
for s,(r,c) in enumerate(SQS):
 for dr,dc in [(-1,-1),(-1,1),(1,-1),(1,1)]:
  js=SQM.get((r+2*dr,c+2*dc)); ns=SQM.get((r+dr,c+dc))
  if ns is not None and js is not None: J[s].append((ns,js,dr,dc))
def s2s(s): r,c=SQS[s]; return chr(97+c)+str(r+1)
def m2s(p): return "".join(s2s(x) for x in p)
def get_moves(b,col):
 my={col,col.upper()}; opp={'b' if col=='w' else 'w', 'B' if col=='W' else 'B'}
 def jmp(s,bd,k,path):
  res=[]; dirs=[(-1,-1),(-1,1),(1,-1),(1,1)] if k else ([(1,-1),(1,1)] if col=='b' else [(-1,-1),(-1,1)])
  for ms,js,dr,dc in J[s]:
   if (dr,dc) in dirs and bd[ms] in opp and bd[js]=='.':
    nb=list(bd); nb[s]='.'; nb[ms]='.'
    ik=k or (col=='b' and SQS[js][0]==7) or (col=='w' and SQS[js][0]==0)
    nb[js]=col.upper() if ik else col
    if ik: res.append((path+[js],True))
    else:
     sub=jmp(js,nb,ik,path+[js])
     if sub: res.extend(sub)
     else: res.append((path+[js],True))
  return res
 aj,ast=[],[]
 for s,p in enumerate(b):
  if p in my:
   k=p.isupper()
   aj.extend(jmp(s,b,k,[s]))
   r,c=SQS[s]
   for dr,dc in ([(-1,-1),(-1,1),(1,-1),(1,1)] if k else ([(1,-1),(1,1)] if col=='b' else [(-1,-1),(-1,1)])):
    ms=SQM.get((r+dr,c+dc))
    if ms is not None and b[ms]=='.': ast.append(([s,ms],False))
 return [m[0] for m in aj] if aj else [m[0] for m in ast]
def apply_move(b,p,col):
 ch=[]; s=p[0]; pc=b[s]; ch.append((s,pc)); b[s]='.'; l=p[-1]
 ik=pc.isupper() or (col=='b' and SQS[l][0]==7) or (col=='w' and SQS[l][0]==0)
 if len(p)>2 or (len(p)==2 and abs(SQS[p[0]][0]-SQS[p[1]][0])==2):
  for i in range(len(p)-1):
   ms=SQM.get(((SQS[p[i]][0]+SQS[p[i+1]][0])//2,(SQS[p[i]][1]+SQS[p[i+1]][1])//2))
   if ms: ch.append((ms,b[ms])); b[ms]='.'
 ch.append((l,b[l])); b[l]=col.upper() if ik else col
 return ch
def undo_move(b,ch):
 for sq,val in reversed(ch): b[sq]=val
def eval_board(b,c):
 v=m=o=0
 for s,p in enumerate(b):
  if p!='.':
   r,x=SQS[s]; me=p.lower()==c; ma=300 if p.isupper() else 100
   sc=ma+(r*10 if p.lower()=='b' else 70-r*10)+15-abs(x-3.5)*4
   v+=sc if me else -sc; m+=ma if me else 0; o+=ma if not me else 0
 return v+(m-o)//5 if m>o else v
def order_moves(b,col,ms):
 scs=[]
 for m in ms:
  j=len(m)>2 or (len(m)==2 and abs(SQS[m[0]][0]-SQS[m[1]][0])==2)
  ln=len(m)-1 if j else 0
  cr=b[m[0]].islower() and ((col=='b' and SQS[m[-1]][0]==7) or (col=='w' and SQS[m[-1]][0]==0))
  scs.append((0 if j else (1 if cr else 2),-ln,m))
 scs.sort()
 return [x[2] for x in scs]
nodes=0
def search(b,col,d,a,bta):
 global nodes; nodes+=1
 if nodes>1600: return eval_board(b,col),None
 ms=get_moves(b,col)
 if not ms: return -30000,None
 if d==0:
  if any(len(m)>2 or abs(SQS[m[0]][0]-SQS[m[1]][0])==2 for m in ms): d=1
  else: return eval_board(b,col),None
 om=order_moves(b,col,ms); bm=om[0]; opp='w' if col=='b' else 'b'
 for m in om:
  ch=apply_move(b,m,col)
  sc,_=search(b,opp,d-1,-bta,-a)
  undo_move(b,ch); sc=-sc
  if sc>=bta: return bta,m
  if sc>a: a=sc; bm=m
  if nodes>1600: break
 return a,bm
def find_best_move(b,col):
 global nodes; nodes=0; ms=get_moves(b,col)
 if not ms: return None
 om=order_moves(b,col,ms); best=om[0]
 for d in range(1,10):
  pn=nodes; _,m=search(b,col,d,-99999,99999)
  if nodes>1600 or nodes==pn: break
  if m is not None: best=m
 return best
def main():
 while 1:
  s=req("/game")
  if not s or s.get("status")=="done": break
  while s and s.get("status")=="your_move":
   q=s["position"].split(); b,c=q[0],q[1]
   m=find_best_move(list(b),c)
   s=req("/move",{"game":s["game"],"move":m2s(m or s["legal_moves"][0])})
   if not s or s.get("status")!="your_move": break
if __name__=="__main__": main()
