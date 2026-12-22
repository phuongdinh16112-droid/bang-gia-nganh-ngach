# Dòng tiền khối ngoại: tín hiệu tính sau phiên d, mua/bán ATC phiên d+1
import json,os,bisect
E=os.environ.get
FROM=E('FROM','2018-12-01'); N=int(E('N','5')); RB=int(E('RB','5')); LB=int(E('LB','20'))
FB,FS=float(E('FB','0')),float(E('FS','0.001')); VF=E('VF','0'); MODE=E('MODE','ratio'); MA=int(E('MA','50'))
MING=float(E('MING','2e10')); MINR=float(E('MINR','0.2')); MINV=float(E('MINV','2e9')); HOLD=int(E('HOLD','20')); STK=int(E('STK','5'))
P={};F={}
for f in os.listdir('fr'):
    s=f[:-5]
    try: q=sorted(json.load(open('../ohlc/'+f)))
    except Exception: continue
    P[s]={r[0]:r for r in q if r[4]>0}
    F[s]={r[0]:r for r in json.load(open('fr/'+f))}
VN=json.load(open('../vni.json')); VK=[d for d,c in VN]
days=[d for d in VK if d>='2018-09-01']
def vok(i):
    if VF=='0': return True
    w=[VN[VK.index(days[i])-j][1] for j in range(int(VF))]; return w[0]>=sum(w)/len(w)
def score(s,i):
    d=days[i]
    if d not in P[s] or i<max(LB,MA)+1: return None
    ds=days[i-LB+1:i+1]
    fr=[F[s].get(x) for x in ds]
    if any(x is None for x in fr): return None
    net=sum(x[1] or 0 for x in fr); gross=sum((x[2] or 0)+(x[3] or 0) for x in fr)
    if gross<MING: return None
    pv=[P[s][x][4]*P[s][x][5] for x in ds if x in P[s]]
    if not pv or sum(pv)/len(pv)<MINV: return None
    c=P[s][d][4]; mc=[P[s][x][4] for x in days[i-MA+1:i+1] if x in P[s]]
    if MA and c<sum(mc)/len(mc): return None
    if MODE=='ratio':
        r=net/gross
        return r if r>=MINR else None
    if MODE=='streak':
        k=0
        for x in reversed(fr):
            if (x[1] or 0)>0: k+=1
            else: break
        return k+net/gross if k>=STK else None
cash=1.0; pos={}; curve=[]; tr=[]; si=days.index(next(d for d in days if d>=FROM))
want=None
for i in range(si,len(days)):
    d=days[i]
    # thực hiện lệnh đã quyết ở phiên trước (ATC hôm nay)
    if want is not None:
        for s in list(pos):
            if s not in want and d in P[s] and i-pos[s][2]>=2:
                c=P[s][d][4]; cash+=pos[s][0]*c*(1-FS); tr.append(c*(1-FS)/(pos[s][1]*(1+FB))-1); del pos[s]
        val=cash+sum(u*P[s][d][4] if d in P[s] else u*b for s,(u,b,_) in pos.items())
        for s in want:
            if s in pos or d not in P[s]: continue
            amt=min(val/N,cash)
            if amt<=val*0.02: break
            c=P[s][d][4]; pos[s]=[amt*(1-FB)/c,c,i]; cash-=amt
        want=None
    if (i-si)%RB==0:
        if vok(i):
            sc=[(score(s,i),s) for s in P]; sc=[x for x in sc if x[0] is not None]; sc.sort(reverse=True)
            want=[s for _,s in sc[:N]]
        else: want=[]
    val=cash
    for s,(u,b,_) in pos.items():
        if d in P[s]: pos[s][1:2]=[pos[s][1]]; last=P[s][d][4]; pos[s].append if False else None
        ks=[k for k in (d,) if k in P[s]]
        val+=u*(P[s][d][4] if d in P[s] else b)
    curve.append((d,val))
def dd(v):
    m=v[0];w=0
    for x in v: m=max(m,x); w=min(w,x/m-1)
    return w*100
yrs=len(curve)/250; t=curve[-1][1]
print(f"Tổng {t*100-100:+.0f}% · {(t**(1/yrs)-1)*100:+.1f}%/năm · sụt {dd([c[1] for c in curve]):.1f}% · {len(tr)} lệnh thắng {sum(x>0 for x in tr)/max(1,len(tr))*100:.0f}% TB {sum(tr)/max(1,len(tr))*100:+.2f}%")
y={}
for d,v in curve: y.setdefault(d[:4],[v,v]); y[d[:4]][1]=v
p=None;o=[]
for k in sorted(y): a=p or y[k][0]; o.append(f"{k} {(y[k][1]/a-1)*100:+.0f}%"); p=y[k][1]
print('  '+' · '.join(o))
