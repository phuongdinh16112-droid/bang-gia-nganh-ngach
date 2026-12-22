import pickle,json,bisect,collections,os
FROM=os.environ.get('FROM','2022'); SLOTS=int(os.environ.get('SLOTS','3')); MINDY=float(os.environ.get('MINDY','5')); MAXR=float(os.environ.get('MAXR','99')); ASSUME=int(os.environ.get('ASSUME','0'))
R=pickle.load(open('rows.pkl','rb'))
V=json.load(open('cache/VNINDEX.json')); VD=[d for d,c in V]; VC={d:c for d,c in V}
FB,FS=0.0015,0.0025
import pickle as _pk
FLR=json.load(open('floor.json')); _PX=_pk.load(open('px.pkl','rb')); _I={d:k for k,d in enumerate(_PX[0])}
UPC=os.environ.get('UPC'); UMIN=float(os.environ.get('UMIN','0.05'))
def _upc_ok(x):
    if not UPC or FLR.get(x['s'])!='UPCOM' or x['liq']<UMIN or x['s'] not in _PX[2] or x['ex'] not in _I: return False
    k=_I[x['ex']]-15; v=_PX[2][x['s']][1]
    return k>20 and all(v[t]>0 for t in range(k-20,k))
ev=[dict(x) for x in R if x['dy']>=MINDY and (x['liq']>=(float(os.environ.get('LIQ8','0.5')) if x['dy']>=8 else float(os.environ.get('LIQ','0.5'))) or _upc_ok(x)) and x['ex']>=FROM]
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
    i=bisect.bisect_left(VD,x['ex']); hi,lo=(int(os.environ.get('H8','15')),int(os.environ.get('L8','7'))) if x['dy']>=8 else (int(os.environ.get('H5','10')),int(os.environ.get('L5','5')))
    if x['lag']<lo: continue
    a=i-min(hi,x['lag']); b=i-lo; sd=VD[i-int(os.environ.get('SOFF','1'))]
    for j in range(max(a,0),b+1): cand[VD[j]].append((x,sd))
EXPO=[]; eq=1.0; cash=1.0; pos={}  # s -> [units(adj), sd]
curve=[]; trades=[]
start=VD.index(next(d for d in VD if d>=FROM+'-01-04'))
for d in VD[start:]:
    # bán ATC phiên sd
    for s in list(pos):
        u,sd,c0=pos[s]; p=px(s).get(d)
        if p and (d>=sd or p*u*(1-FS)/c0-1>=MAXR/100 or p*u*(1-FS)/c0-1<=-float(os.environ.get('STOP','99'))/100):
            v=u*p*(1-FS); cash+=v; trades.append((d,s,v/c0-1)); del pos[s]
    val=cash+sum(u*(px(s).get(d) or 0) for s,(u,sd,c0) in pos.items())
    free=SLOTS-len(pos)
    if free>0:
        VF=os.environ.get('VF'); vi=VD.index(d); vup=VC[d]>sum(VC[x] for x in VD[vi-49:vi+1])/50
        RK=os.environ.get('RK','dy')
        def _run(x):
            P_=px(x['s']); ds=[k for k in VD[vi-20:vi+1] if k in P_]
            return P_[ds[-1]]/P_[ds[0]]-1 if len(ds)>5 else 0
        cs=[c for c in cand.get(d,[]) if c[0]['s'] not in pos and d<c[1]]
        if VF and not vup: cs=[]
        RM=float(os.environ.get('RUNMAX','99'))/100
        if RM<0.99: cs=[c_ for c_ in cs if _run(c_[0])<RM]
        RMN=float(os.environ.get('RUNMIN','-99'))/100
        if RMN>-0.99: cs=[c_ for c_ in cs if _run(c_[0])>=RMN]
        if RK=='dy': cs.sort(key=lambda c:-(c[0]['dy']-(5 if c[0]['liq']>10 else 0)))
        elif RK=='lowrun': cs.sort(key=lambda c:_run(c[0]))
        elif RK=='hirun': cs.sort(key=lambda c:-_run(c[0]))
        seen=set()
        for x,sd in cs:
            if free<=0: break
            if x['s'] in seen or x.get('_done'): continue
            p=px(x['s']).get(d)
            if not p: continue
            amt=min(cash, val/SLOTS*(float(os.environ.get('UPCSZ','1')) if x['liq']<0.5 else 1))
            if amt<val*0.05: break
            _sl=float(os.environ.get('SLIP','0'))/100 if x['liq']<0.5 else 0
            pos[x['s']]=[amt*(1-FB-2*_sl)/p,sd,amt]; cash-=amt; free-=1; seen.add(x['s']); x['_done']=1
    val=cash+sum(u*(px(s).get(d) or px(s).get(max([k for k in px(s) if k<=d] or [d]),0) or 0) for s,(u,sd,c0) in pos.items())
    curve.append((d,val,VC[d]/VC[VD[start]])); EXPO.append(1-cash/val if val else 0)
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
print('vốn dùng TB',round(sum(EXPO)/len(EXPO)*100),'%'); print('lệnh',len(trades),'thắng',round(len(w)/len(trades)*100),'TB',round(sum(t[2] for t in trades)/len(trades)*100,2))
for k,a,b in out: print(k,f"{a:+.1f}% · VNI {b:+.1f}%")
json.dump([[d,v,i,e] for (d,v,i),e in zip(curve,EXPO)],open(os.environ.get('OUT','x')+'.full','w'))
json.dump({'curve':[[d,round(v,4),round(i,4)] for d,v,i in curve[::3]]+[[curve[-1][0],round(curve[-1][1],4),round(curve[-1][2],4)]],'years':out,'dd':round(dd([c[1] for c in curve]),1),'idd':round(dd([c[2] for c in curve]),1),'n':len(trades),'win':round(len(w)/len(trades)*100),'avg':round(sum(t[2] for t in trades)/len(trades)*100,2)},open(os.environ.get('OUT','pp1curve.json'),'w'))
