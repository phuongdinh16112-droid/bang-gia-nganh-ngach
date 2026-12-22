# Xoay vòng nhóm ngành (bảng ngách) + lướt T+0 trên hàng đang cầm
import json,os
E=os.environ.get
G=json.load(open('/home/user/bang-gia-nganh-ngach/data/base.json'))['groups']; G.pop('Danh mục theo dõi',None)
FROM=E('FROM','2017'); LB=int(E('LB','20')); RB=int(E('RB','5')); N=int(E('N','3')); INV=float(E('INV','1'))
T0=[float(x) for x in E('T0','').split(',') if x]; T0U=[float(x) for x in E('T0U','').split(',') if x]
FB,FS=float(E('FB','0')),float(E('FS','0.001')); VF=E('VF','0'); MODE=E('MODE','group'); MINV=float(E('MINV','1e9')); STOPG=E('STOPG','1')
D={}; GOF={}
for g,ss in G.items():
    for s in ss:
        try: q=sorted(json.load(open(f'ohlc/{s}.json')))
        except Exception: continue
        D[s]={r[0]:r for r in q if r[4]>0}; GOF[s]=g
if E('UNI')=='all':
    for f in os.listdir('ohlc'):
        s=f[:-5]
        if s in D or not s.isalpha() or len(s)!=3: continue
        try: q=sorted(json.load(open('ohlc/'+f)))
        except Exception: continue
        D[s]={r[0]:r for r in q if r and r[4]>0}; GOF[s]='_'+s
MAXV=float(E('MAXV','1e15'))
vq=json.load(open('ohlc/VNINDEX.json')) if os.path.exists('ohlc/VNINDEX.json') else None
import pickle
VD=None
if True:
    VD=sorted({d for s in D for d in D[s] if d>=FROM})
VI=None
ALL=sorted({d for s in D for d in D[s]})
idx={d:i for i,d in enumerate(ALL)}
def cl(s,d): r=D[s].get(d); return r[4] if r else None
def back(s,d,k):
    i=idx[d]; j=max(0,i-k); c0=None
    for t in range(j,i):
        if ALL[t] in D[s]: c0=D[s][ALL[t]][4]; break
    c1=cl(s,d); return c1/c0-1 if c0 and c1 else None
def liq(s,d):
    i=idx[d]; v=[D[s][ALL[t]][4]*D[s][ALL[t]][5] for t in range(max(0,i-20),i) if ALL[t] in D[s]]
    return sum(v)/max(1,len(v))
VN=json.load(open('vni.json')); VC={d:c for d,c in VN}; VK=[d for d,c in VN]
def vni_ok(d):
    if VF=='0': return True
    i=max(j for j,x in enumerate(VK) if x<=d) if d>=VK[0] else 0
    w=[VN[j][1] for j in range(max(0,i-int(VF)+1),i+1)]; return VN[i][1]>=sum(w)/len(w)
def ma_ok(s,d):
    m=int(E('MA','0'))
    if not m: return True
    i=idx[d]; v=[D[s][ALL[t]][4] for t in range(max(0,i-m+1),i+1) if ALL[t] in D[s]]
    return cl(s,d)>=sum(v)/len(v)
cash=1.0; pos={}  # s -> [units, ngày mua]
curve=[]; T0N=[]; days=[d for d in ALL if d>=FROM]
for k,d in enumerate(days):
    # T+0 trong phiên
    for s,(u,bd,*_) in pos.items():
        r=D[s].get(d)
        if not r or idx[d]-idx[bd]<2: continue
        i=idx[d]; pc=None
        for t in range(i-1,max(0,i-5),-1):
            if ALL[t] in D[s]: pc=D[s][ALL[t]][4]; break
        if not pc: continue
        o,h,l,c=r[1],r[2],r[3],r[4]
        pv=u*pc
        for kk in T0:
            lim=pc*(1-kk)
            if l<=lim:
                got=min(lim,o); use=min(pv/len(T0)*got/pc,cash)
                if use>0: g=use*(c/got*(1-FB)*(1-FS)-1); cash+=g; T0N.append(g/use)
        for kk in T0U:
            up=pc*(1+kk)
            if h>=up:
                sold=max(up,o); amt=pv/len(T0U)*sold/pc
                g=amt*(sold*(1-FS)/(c*(1+FB))-1); cash+=g; T0N.append(g/amt)
    if E('VFD') and pos and not vni_ok(d):
        for s in list(pos):
            c=cl(s,d)
            if c: cash+=pos[s][0]*c*(1-FS); del pos[s]
    SL=float(E('SL','0'))
    if SL:
        for s in list(pos):
            c=cl(s,d)
            if c and c<pos[s][2]*(1-SL): cash+=pos[s][0]*c*(1-FS); del pos[s]
    # cân lại danh mục mỗi RB phiên, giá đóng cửa
    if k%RB==0:
        sc={}
        for g,ss in G.items():
            m=[back(s,d,LB) for s in ss if s in D and d in D[s] and liq(s,d)>=MINV]
            m=[x for x in m if x is not None]
            if len(m)>=2: sc[g]=sum(m)/len(m)
        want=[]
        if not vni_ok(d): sc={}
        if MODE=='group' and sc:
            gb=max(sc,key=sc.get)
            if STOPG=='0' or sc[gb]>0:
                cs=[s for s in G[gb] if s in D and d in D[s] and liq(s,d)>=MINV]
                cs=[s for s in cs if ma_ok(s,d)]; cs.sort(key=lambda s:-(back(s,d,LB) or -9)); want=cs[:N]
        elif MODE=='top2g' and sc:
            for gb in sorted(sc,key=sc.get,reverse=True)[:2]:
                if sc[gb]<=0: continue
                cs=[s for s in G[gb] if s in D and d in D[s] and liq(s,d)>=MINV]
                cs.sort(key=lambda s:-(back(s,d,LB) or -9)); want+=cs[:max(1,N//2)]
        elif MODE=='stock':
            cs=[s for s in D if d in D[s] and MINV<=liq(s,d)<=MAXV and (back(s,d,LB) or 0)>0 and ma_ok(s,d)] if vni_ok(d) else []
            RKM=E('RKM','r')
            def key(s):
                r=back(s,d,LB)
                if RKM=='rv':   # đà tăng / biến động
                    i=idx[d]; c=[D[s][ALL[t]][4] for t in range(max(0,i-LB),i+1) if ALL[t] in D[s]]
                    rr=[c[j]/c[j-1]-1 for j in range(1,len(c))]; sd=(sum(x*x for x in rr)/max(1,len(rr)))**0.5 or 1
                    return -r/sd
                if RKM=='r2': return -(back(s,d,LB)+back(s,d,int(E('LB2','60'))) or 0)
                return -r
            cs.sort(key=key); want=[]; gc={}
            GCAP=int(E('GCAP','9'))
            for s in cs:
                g=GOF.get(s)
                if gc.get(g,0)>=GCAP: continue
                want.append(s); gc[g]=gc.get(g,0)+1
                if len(want)>=N: break
        for s in list(pos):
            if s not in want:
                c=cl(s,d)
                if c: cash+=pos[s][0]*c*(1-FS); del pos[s]
        val=cash+sum(u*(cl(s,d) or 0) for s,(u,bd,*_) in pos.items())
        tgt=val*INV/max(1,len(want)) if want else 0
        for s in want:
            if s not in pos:
                c=cl(s,d); amt=min(tgt,cash)
                if c and amt>0: pos[s]=[amt*(1-FB)/c,d,c]; cash-=amt
    val=cash
    for s,(u,bd,*_) in pos.items():
        c=cl(s,d)
        if c is None:
            i=idx[d]
            for t in range(i-1,0,-1):
                if ALL[t] in D[s]: c=D[s][ALL[t]][4]; break
        val+=u*(c or 0)
    curve.append((d,val))
def dd(v):
    m=v[0]; w=0
    for x in v: m=max(m,x); w=min(w,x/m-1)
    return w*100
yrs=len(curve)/250; tot=curve[-1][1]
print(f"Tổng {tot*100-100:+.0f}% · {(tot**(1/yrs)-1)*100:+.1f}%/năm · sụt {dd([c[1] for c in curve]):.1f}% · T+0 {len(T0N)} lần TB {sum(T0N)/max(1,len(T0N))*100:.2f}%")
y={}
for d,v in curve: y.setdefault(d[:4],[v,v]); y[d[:4]][1]=v
p=None; out=[]
for k in sorted(y):
    a=p if p else y[k][0]; out.append(f"{k} {(y[k][1]/a-1)*100:+.0f}%"); p=y[k][1]
print('  '+' · '.join(out))
if E('OUT'): json.dump(curve,open(E('OUT'),'w'))
