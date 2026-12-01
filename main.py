# Tiny checkers engine, 4 KB, Python 3.13 stdlib only. Alpha-beta negamax,
# iterative deepening 2/4/6/8, fixed node cap 15000 a move (no clock).
import json,os,sys,urllib.request
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
A="abcdefgh"
N=[]
for q in range(32):
 r=q//4;f=q%4*2+r%2;row=[]
 for dr,df in ((-1,-1),(-1,1),(1,-1),(1,1)):
  s=j=-1;nr,nf=r+dr,f+df
  if 0<=nr<8 and 0<=nf<8 and (nr+nf)%2==0:s=nr*4+(nf-nr%2)//2
  nr,nf=r+dr*2,f+df*2
  if 0<=nr<8 and 0<=nf<8 and (nr+nf)%2==0:j=nr*4+(nf-nr%2)//2
  row.append((s,j))
 N.append(row)
def DIRS(p):
 return (0,1,2,3) if p in (2,-2) else (2,3) if p>0 else (0,1)
def CAPS(b,q,path,out):
 p=b[q];n=0
 for k in DIRS(p):
  s,j=N[q][k]
  if s>=0 and j>=0 and b[s] and b[s]*p<0 and not b[j]:
   v=b[s];b[s]=0;b[j]=p;b[q]=0
   if (p==1 and j>=28) or (p==-1 and j<4):out.append(path+[j]);n+=1
   else:
    m=CAPS(b,j,path+[j],out)
    if m:n+=m
    else:out.append(path+[j]);n+=1
   b[q]=p;b[j]=0;b[s]=v
 return n
def MOVES(b,s):
 cs=[]
 for q,p in enumerate(b):
  if p and p*s>0:CAPS(b,q,[q],cs)
 if cs:return cs
 ms=[]
 for q,p in enumerate(b):
  if p and p*s>0:
   for k in DIRS(p):
    t,_=N[q][k]
    if t>=0 and not b[t]:ms.append((q,t))
 return ms
def DO(b,m):
 tk=[];p=b[m[0]];b[m[0]]=0
 for a,c in zip(m,m[1:]):
  if abs(c//4-a//4)==2:
   for x,y in N[a]:
    if y==c:tk.append((x,b[x]));b[x]=0
 b[m[-1]]=2 if p==1 and m[-1]>=28 else -2 if p==-1 and m[-1]<4 else p
 return p,tk
def UNDO(b,m,p,tk):
 b[m[-1]]=0;b[m[0]]=p
 for q,v in tk:b[q]=v
def EVAL(b,s):
 t=0
 for i,p in enumerate(b):
  if not p:continue
  r=i//4;f=i%4*2+r%2;cen=3 if 2<=f<=5 else 0
  if p==1:t+=100+7*r+cen
  elif p==-1:t-=100+7*(7-r)+cen
  elif p==2:t+=180+(4 if 2<=r<=5 else 0)
  else:t-=180+(4 if 2<=r<=5 else 0)
 return t*s
H={};NN=[0];LIM=15000
class Stop(Exception):pass
def SEA(b,s,d,al,be):
 NN[0]+=1
 if NN[0]>LIM:raise Stop
 ms=MOVES(b,s)
 if not ms:return -10000-d
 if d<=0:
  if abs(ms[0][1]//4-ms[0][0]//4)!=2:return EVAL(b,s)
  v=-10**9
  for mv in ms:
   p,tk=DO(b,mv)
   try:v=max(v,-SEA(b,-s,0,-be,-al))
   finally:UNDO(b,mv,p,tk)
   al=max(al,v)
   if al>=be:break
  return v
 k=(tuple(b),s,d);e=H.get(k)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=al:return e[1]
 ms.sort(key=lambda mv:(-len(mv),mv[-1]>=28 or mv[-1]<4))
 best=-10**9;ao=al;cut=False
 for mv in ms:
  p,tk=DO(b,mv)
  try:v=-SEA(b,-s,d-1,-be,-al)
  finally:UNDO(b,mv,p,tk)
  if v>best:best=v
  al=max(al,best)
  if al>=be:cut=True;break
 H[k]=(d,best,1 if cut else 2 if best<=ao else 0)
 return best
def PICK(b,s,legal):
 if len(legal)==1:return legal[0]
 best=legal[0];order=legal
 for D in (2,4,6,8):
  NN[0]=0;H.clear()
  try:
   cur=None;cv=-10**9;al=-10**9;sc=[]
   for mv in order:
    p,tk=DO(b,mv)
    try:v=-SEA(b,-s,D-1,-10**9,-al)
    finally:UNDO(b,mv,p,tk)
    sc.append((v,mv))
    if v>cv:cv=v;cur=mv
    al=max(al,cv)
   best=cur;order=[mv for v,mv in sorted(sc,key=lambda z:-z[0])]
  except Stop:break
 return best
def REQ(p,body):
 q=urllib.request.Request(E+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(q) as r:return json.load(r)
def PARSE(pos):
 return [{'b':1,'B':2,'w':-1,'W':-2}.get(ch,0) for ch in pos.split()[0]]
def NAME(i):
 r=i//4;f=i%4*2+r%2;return A[f]+str(r+1)
def IDX(nm):
 f=A.index(nm[0]);r=int(nm[1]);return (r-1)*4+(f-(r-1)%2)//2
def READ(mv):return tuple(IDX(mv[i:i+2]) for i in range(0,len(mv),2))
while True:
 g=REQ("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  pos=g["position"];s=1 if pos.split()[1]=="b" else -1
  mv=PICK(PARSE(pos),s,[READ(x) for x in g["legal_moves"]])
  g=REQ("/move",{"game":g["game"],"move":"".join(NAME(i) for i in mv)})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
