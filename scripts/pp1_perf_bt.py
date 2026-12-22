# Mô phỏng tài khoản Phương pháp 1 (lướt cổ tức) theo từng phiên so với VN-Index. Chạy tay trong thư mục có rows.pkl và cache/ (div_bt.py):
#   FROM=2016 ASSUME=9 OUT=A.json (ước tính 2016–2021) và FROM=2022 EXACT=1 OUT=B.json (chính xác); ghép A trước 2022 + B -> data/perf.json.
import pickle,json,bisect,collections,os
FROM=os.environ.get('FROM','2022'); ASSUME=int(os.environ.get('ASSUME','0'))
R=pickle.load(open('rows.pkl','rb'))
V=json.load(open('cache/VNINDEX.json')); VD=[d for d,c in V]; VC={d:c for d,c in V}
FB,FS=0.0015,0.0025
ev=[dict(x) for x in R if x['dy']>=5 and x['liq']>=0.5 and x['ex']>=FROM]
if os.environ.get('EXACT'): ev=[x for x in ev if x.get('lag') is not None]
for x in ev:
    if ASSUME or x.get('lag') is None: x['lag']=ASSUME or 9
ev=[x for x in ev if x.get('lag') is not None]
print('sự kiện',len(ev),collections.Counter(x['ex'][:4] for x in ev))
P={}
def px(s):
    if s not in P:
        try: P[s]={r[0]:r[2] for r in json.load(open(f'cache/{s}.json'))}
        except Exception: P[s]={}
    return P[s]
# lịch giao dịch = ngày VNI
cand=collections.defaultdict(list)   # ngày -> list ứng viên
for x in ev:
    if x['ex'] not in VC: continue
    i=bisect.bisect_left(VD,x['ex']); hi,lo=(15,7) if x['dy']>=8 else (10,5)
    if x['lag']<lo: continue
    a=i-min(hi,x['lag']); b=i-lo; sd=VD[i-1]
    for j in range(max(a,0),b+1): cand[VD[j]].append((x,sd))
eq=1.0; cash=1.0; pos={}  # s -> [units(adj), sd]
curve=[]; trades=[]
start=VD.index(next(d for d in VD if d>=FROM+'-01-04'))
for d in VD[start:]:
    # bán ATC phiên sd
    for s in list(pos):
        u,sd,c0=pos[s]; p=px(s).get(d)
        if d>=sd and p:
            v=u*p*(1-FS); cash+=v; trades.append((d,s,v/c0-1)); del pos[s]
    val=cash+sum(u*(px(s).get(d) or 0) for s,(u,sd,c0) in pos.items())
    free=3-len(pos)
    if free>0:
        cs=sorted([c for c in cand.get(d,[]) if c[0]['s'] not in pos and d<c[1]], key=lambda c:-(c[0]['dy']-(5 if c[0]['liq']>10 else 0)))
        seen=set()
        for x,sd in cs:
            if free<=0: break
            if x['s'] in seen or x.get('_done'): continue
            p=px(x['s']).get(d)
            if not p: continue
            amt=min(cash, val/3)
            if amt<val*0.05: break
            pos[x['s']]=[amt*(1-FB)/p,sd,amt]; cash-=amt; free-=1; seen.add(x['s']); x['_done']=1
    val=cash+sum(u*(px(s).get(d) or px(s).get(max([k for k in px(s) if k<=d] or [d]),0) or 0) for s,(u,sd,c0) in pos.items())
    curve.append((d,val,VC[d]/VC[VD[start]]))
import math
y=collections.OrderedDict()
for d,v,i in curve:
    k=d[:4]; y.setdefault(k,[v,i,v,i]); y[k][2]=v; y[k][3]=i
prev=(1,1)
out=[]
for k,(v0,i0,v1,i1) in y.items():
    out.append((k,(v1/prev[0]-1)*100,(i1/prev[1]-1)*100)); prev=(v1,i1)
def dd(a):
    pk=a[0];m=0
    for x in a: pk=max(pk,x);m=min(m,x/pk-1)
    return m*100
yrs=(len(curve))/250
print(f"Tài khoản {(curve[-1][1]-1)*100:+.0f}% ·{(curve[-1][1]**(1/yrs)-1)*100:+.1f}%/năm · sụt {dd([c[1] for c in curve]):.1f}%")
print(f"VN-Index {(curve[-1][2]-1)*100:+.0f}% ·{(curve[-1][2]**(1/yrs)-1)*100:+.1f}%/năm · sụt {dd([c[2] for c in curve]):.1f}%")
w=[t for t in trades if t[2]>0]
print('lệnh',len(trades),'thắng',round(len(w)/len(trades)*100),'TB',round(sum(t[2] for t in trades)/len(trades)*100,2))
for k,a,b in out: print(k,f"{a:+.1f}% · VNI {b:+.1f}%")
json.dump([[d,v,i] for d,v,i in curve],open(os.environ.get('OUT','x')+'.full','w'))
json.dump({'curve':[[d,round(v,4),round(i,4)] for d,v,i in curve[::3]]+[[curve[-1][0],round(curve[-1][1],4),round(curve[-1][2],4)]],'years':out,'dd':round(dd([c[1] for c in curve]),1),'idd':round(dd([c[2] for c in curve]),1),'n':len(trades),'win':round(len(w)/len(trades)*100),'avg':round(sum(t[2] for t in trades)/len(trades)*100,2)},open(os.environ.get('OUT','pp1curve.json'),'w'))
