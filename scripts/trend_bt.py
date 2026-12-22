# Mô phỏng tài khoản xu hướng: node quy tắc qua tham số JSON. python3 pp2x.py '{"entry":"brk20",...}'
import json,glob,os,sys,collections,pickle
CFG=dict(entry='brk20',trend='none',mkt='ma50',exit='fixed3R',hold=120,slots=5,rank='mom120',vol=0,liq=1,start='2016-01-04',qual=0)
CFG.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {})
FB,FS=0.0015,0.0025
if os.path.exists('px.pkl'): D=pickle.load(open('px.pkl','rb'))
else:
    V=json.load(open('cache/VNINDEX.json')); VD=[d for d,c in V]; VC=[c for d,c in V]; I={d:i for i,d in enumerate(VD)}
    ST={}
    for f in glob.glob('cache/*.json'):
        s=os.path.basename(f)[:-5]
        if len(s)!=3: continue
        try: d=json.load(open(f))
        except Exception: continue
        if not isinstance(d,list) or len(d)<300: continue
        c=[None]*len(VD); v=[0]*len(VD)
        for x in d:
            if x[0] in I and x[2]: c[I[x[0]]]=x[2]; v[I[x[0]]]=x[3] or 0
        for i in range(1,len(VD)):
            if c[i] is None: c[i]=c[i-1]
        ST[s]=(c,v)
    D=(VD,VC,ST); pickle.dump(D,open('px.pkl','wb'))
VD,VC,ST=D; N=len(VD)
SYMS=set(open('niche.txt').read().strip().split(','))
def ma(a,i,n): return sum(a[i-n+1:i+1])/n
vma50=[None]*N; vma200=[None]*N
for i in range(200,N): vma50[i]=VC[i]>ma(VC,i,50); vma200[i]=VC[i]>ma(VC,i,200)
Q=None
if CFG['qual']:
    exec(open('pp2.py').read().split('T=[]')[0].split("FB,FS")[0])  # no-op guard
s0=VD.index(next(d for d in VD if d>=CFG['start']))
cash=1.0; pos={}; curve=[]; trades=[]
for i in range(s0,N):
    # thoát lệnh
    for s in list(pos):
        c,v=ST[s]; p=pos[s]; px=c[i]
        if px is None: continue
        p['hi']=max(p['hi'],px); held=i-p['i']
        if held<3: continue
        ex=False; e=CFG['exit']
        if px<=p['sl']: ex=True
        elif e=='fixed3R' and px>=p['tp']: ex=True
        elif e.startswith('trail'):
            k=float(e[5:]); atr=sum(abs(c[j]-c[j-1]) for j in range(i-13,i+1))/14*1.3
            if px<p['hi']-k*atr: ex=True
        elif e=='ma20' and px<ma(c,i,20): ex=True
        elif e=='low20' and px<min(c[i-20:i]): ex=True
        elif e=='ma50' and px<ma(c,i,50): ex=True
        if held>=CFG['hold']: ex=True
        if CFG.get('mktexit') and not vma50[i]: ex=True
        if ex: cash+=p['u']*px*(1-FS); trades.append((VD[p['i']],VD[i],px/p['b']*(1-FB)*(1-FS)-1)); del pos[s]
    val=cash+sum(p['u']*ST[s][0][i] for s,p in pos.items())
    m=CFG['mkt']; mok=True if m=='none' else (vma50[i] if m=='ma50' else vma200[i])
    if mok and len(pos)<CFG['slots']:
        cand=[]
        for s,(c,v) in ST.items():
            if CFG.get('syms') and s not in SYMS: continue
            if s in pos or c[i] is None or c[i-200] is None: continue
            liq=sum(v[i-20:i])/20/1e9
            if liq<CFG['liq']: continue
            px=c[i]; e=CFG['entry']
            if e=='brk20': ok=max(c[i-20:i])<px<=max(c[i-20:i])*1.03 and not (ma(c,i,20)>ma(c,i,50) and px>ma(c,i,50))
            elif e=='brk20any': ok=max(c[i-20:i])<px<=max(c[i-20:i])*1.03
            elif e=='brk55': ok=max(c[i-55:i])<px<=max(c[i-55:i])*1.05
            elif e.startswith('brkN'): n_=int(e[4:]); ok=max(c[i-n_:i])<px<=max(c[i-n_:i])*1.05
            elif e=='brk120': ok=max(c[i-120:i])<px<=max(c[i-120:i])*1.05
            else: ok=False
            if not ok: continue
            t=CFG['trend']
            if t=='ma200' and not (px>ma(c,i,200) and ma(c,i,50)>ma(c,i,200)): continue
            if CFG['vol'] and v[i] < CFG['vol']*liq*1e9: continue
            mom=px/c[i-120]-1
            cand.append((mom,s,px))
        cand.sort(reverse=True)
        for mom,s,px in cand:
            if len(pos)>=CFG['slots']: break
            c=ST[s][0]; atr=sum(abs(c[j]-c[j-1]) for j in range(i-13,i+1))/14*1.3
            sl=max(px-2*atr,px*0.92); amt=min(cash,val/CFG['slots'])
            if amt<val*0.05: break
            pos[s]={'i':i,'b':px,'u':amt*(1-FB)/px,'sl':sl,'tp':px+3*(px-sl),'hi':px}; cash-=amt
    curve.append((VD[i],cash+sum(p['u']*ST[s][0][i] for s,p in pos.items()),VC[i]/VC[s0]))
def dd(k,a=curve):
    pk=0;m=0
    for x in a: pk=max(pk,x[k]); m=min(m,x[k]/pk-1)
    return m*100
n=len(curve)/250; yr=collections.OrderedDict()
for d,v,ix in curve: yr[d[:4]]=(v,ix)
p=(1,1); ys=[]
for y,(v,ix) in yr.items(): ys.append(f"{y[2:]}:{(v/p[0]-1)*100:+.0f}/{(ix/p[1]-1)*100:+.0f}"); p=(v,ix)
w=sum(t[2]>0 for t in trades)
print(f"{json.dumps({k:v for k,v in CFG.items() if k not in ('start',)},ensure_ascii=False)[:150]}\n  {(curve[-1][1]**(1/n)-1)*100:+.1f}%/năm sụt {dd(1):.0f}% | VNI {(curve[-1][2]**(1/n)-1)*100:+.1f}%/năm | lệnh {len(trades)} thắng {w/max(1,len(trades))*100:.0f}% | {' '.join(ys)}")
json.dump({'cfg':CFG,'curve':curve,'trades':trades},open(os.environ.get('OUT','pp2x_out.json'),'w'))
