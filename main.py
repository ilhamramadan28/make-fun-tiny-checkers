import json,os,sys,urllib.request as R
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
NB=[]
for s in range(32):
 r=s//4;f=(s%4)*2+r%2;t=[]
 for dr,dc in((1,-1),(1,1),(-1,-1),(-1,1)):
  a=l=-1;r1=r+dr;f1=f+dc
  if 0<=r1<8 and 0<=f1<8 and(r1+f1)%2==0:
   a=r1*4+(f1>>1);r2=r+2*dr;f2=f+2*dc
   if 0<=r2<8 and 0<=f2<8:l=r2*4+(f2>>1)
  t.append((a,l))
 NB.append(t)
AB=[(s//4)*7 for s in range(32)]
AW=[(7-s//4)*7 for s in range(32)]
CE=[10-int(abs((s%4)*2+(s//4)%2-3.5)+abs(s//4-3.5)) for s in range(32)]
def sq(n):return (int(n[1])-1)*4+((ord(n[0])-97)>>1)
def nm(s):return F[(s%4)*2+(s//4)%2]+str(s//4+1)
def ev(b,sd):
 v=0
 for i,p in enumerate(b):
  if p==1:v+=100+AB[i]
  elif p==2:v+=200+CE[i]
  elif p==-1:v-=100+AW[i]
  elif p==-2:v-=200+CE[i]
 return v*sd
def caps(b,sd):
 out=[]
 for s,p in enumerate(b):
  if p*sd<=0:continue
  k=abs(p)==2
  def dfs(c,path):
   f=False
   for d in range(4):
    if not k and(d<2)!=(sd>0):continue
    a,l=NB[c][d]
    if a>=0 and l>=0 and b[a]*sd<0 and b[l]==0:
     f=True;q=b[a];b[a]=0;b[c]=0;b[l]=p
     if abs(p)==1 and(l//4==7 if sd>0 else l//4==0):out.append(path+[l])
     else:dfs(l,path+[l])
     b[l]=0;b[a]=q;b[c]=p
   if not f and len(path)>1:out.append(path)
  dfs(s,[s])
 return out
def quiet(b,sd):
 out=[]
 for s,p in enumerate(b):
  if p*sd<=0:continue
  k=abs(p)==2
  for d in range(4):
   if not k and(d<2)!=(sd>0):continue
   a,l=NB[s][d]
   if a>=0 and b[a]==0:out.append([s,a])
 return out
def moves(b,sd):
 c=caps(b,sd)
 return c if c else quiet(b,sd)
def apply(b,path,sd):
 n=b[:];p=n[path[0]];n[path[0]]=0
 for a,c in zip(path,path[1:]):
  for d in range(4):
   if NB[a][d][1]==c:n[NB[a][d][0]]=0;break
 l=path[-1]
 if abs(p)==1 and(l//4==7 if sd>0 else l//4==0):p*=2
 n[l]=p
 return n
class A(Exception):pass
N=[0];BUD=40000;TT={};KI=[[0,0] for _ in range(64)];HI=[0]*1024
def oky(b,m,pl):
 a,c=m[0],m[1]
 if abs(c-a)>5:
  for d in range(4):
   if NB[a][d][1]==c:return 2000+abs(b[NB[a][d][0]])*10+len(m)
 if KI[pl][0]==m:return 1500
 if KI[pl][1]==m:return 1400
 return HI[a*32+c]
def qs(b,sd,al,be):
 N[0]+=1
 if N[0]>BUD:raise A
 s=ev(b,sd)
 if s>=be:return be
 if s>al:al=s
 cs=caps(b,sd);cs.sort(key=len,reverse=True)
 for m in cs:
  v=-qs(apply(b,m,sd),-sd,-be,-al)
  if v>al:al=v
  if al>=be:break
 return al
def ng(b,sd,d,al,be,pl):
 N[0]+=1
 if N[0]>BUD:raise A
 if d<=0:return qs(b,sd,al,be)
 k=(tuple(b),sd);e=TT.get(k)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>al:al=e[1]
  if e[2]==2 and e[1]<be:be=e[1]
  if al>=be:return e[1]
 ms=moves(b,sd)
 if not ms:return -99999+pl
 ao=al
 ms.sort(key=lambda m:oky(b,m,pl),reverse=True)
 bs=-10**9;bm=ms[0]
 for m in ms:
  v=-ng(apply(b,m,sd),-sd,d-1,-be,-al,pl+1)
  if v>bs:bs=v;bm=m
  if v>al:al=v
  if al>=be:
   KI[pl][1]=KI[pl][0];KI[pl][0]=m;HI[m[0]*32+m[1]]+=d*d
   break
 TT[k]=(d,bs,2 if bs<=ao else 1 if bs>=be else 0,bm)
 return bs
def root(b,sd,ms):
 N[0]=0;TT.clear()
 best=ms[0]
 for d in(2,4,6,8,10,12):
  try:
   al=-10**9;be=10**9;bs=-10**9;bm=best
   for m in sorted(ms,key=lambda m:oky(b,m,0),reverse=True):
    v=-ng(apply(b,m,sd),-sd,d-1,-be,-al,1)
    if v>bs:bs=v;bm=m
    if v>al:al=v
   best=bm
  except A:break
 return best
def post(p,body):
 q=R.Request(E+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with R.urlopen(q) as r:return json.load(r)
 except Exception as e:sys.exit(f"{p}: {e}")
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  t=g["position"].split();sd=1 if t[1]=="b" else -1
  b=[0]*32
  for i,ch in enumerate(t[0]):b[i]={"b":1,"B":2,"w":-1,"W":-2}.get(ch,0)
  lg=g["legal_moves"]
  if len(lg)==1:mv=lg[0]
  else:
   ms=[[sq(x[i:i+2]) for i in range(0,len(x),2)] for x in lg]
   mv="".join(nm(s) for s in root(b,sd,ms))
  g=post("/move",{"game":g["game"],"move":mv})
 print("game",g["game"],g.get("outcome"),g.get("reason"),file=sys.stderr)
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
