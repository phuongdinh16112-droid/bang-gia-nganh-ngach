import json,os,bisect,sys,numpy as np,collections
from multiprocessing import Pool
FLR=json.load(open('floor.json'));VQ=json.load(open('vni.json'));VD=[a[0] for a in VQ];VC=np.array([a[1] for a in VQ],float);VI={d:i for i,d in enumerate(VD)}
VM=np.array([VC[max(0,i-49):i+1].mean() for i in range(len(VC))])
X=collections.defaultdict(list)
for x in json.load(open('ms1.json')): X[x['s']].append(x)
CB,CS=.0065,.0085
def ma(c,n): z=np.cumsum(np.r_[0,c]);r=np.full(len(c),np.nan);r[n-1:]=(z[n:]-z[:-n])/n;return r
# (ten: N dinh, he so tien, tang toi thieu, muc co ban, cach ra, toi da phien)
VAR={}
for en in('A','B','C','D','E','G'):
    for fb in((2,) if en=='A' else (0,2)):
        for ex in('t','tr15'): VAR[f'{en} F{fb} {ex}']=(en,0,0,fb,ex,35 if ex=='t' else 120)
def run(s):
    out=[]
    try: q=sorted(json.load(open(f'ohlc/{s}.json')))
    except Exception: return out
    if len(q)<320 or s not in FLR and s not in X: return out
    D=[a[0] for a in q];o,h,l,c,v=[np.array([a[k] for a in q],float) for k in(1,2,3,4,5)];n=len(c);k=1e9 if c[-1]>500 else 1e6;val=c*v/k
    lim={'HOSE':.07,'HNX':.10,'UPCOM':.15}[FLR.get(s,'HOSE')]-.008;m20,m50=ma(c,20),ma(c,50);v20=ma(v,20)
    from numpy.lib.stride_tricks import sliding_window_view as sw
    hh={N:np.r_[np.full(N,np.inf),sw(c,N).max(1)[:-1]] for N in(20,50,250)}
    E=sorted(X.get(s,[]),key=lambda x:x['b']);eb=[bisect.bisect_left(D,e['b']) for e in E]
    r1=np.r_[0,c[1:]/c[:-1]-1]
    for nm,(N,vk,up,fb,ex,mx) in VAR.items():
        P=lambda z,k=1:np.r_[np.full(k,np.nan),z[:-k]]
        r20=c/P(c,20)-1;h250=np.r_[np.full(249,np.nan),sw(c,250).max(1)];hi=c/h250-1
        if N=='A': m=(hi>-.3)&(P(hi)<=-.3)
        elif N=='B': m=(c>m50)&(m20>m50)&(np.abs(c/m20-1)<.02)&(v<v20)&(np.r_[np.full(30,np.nan),sw(r20,11).max(1)[20:]]>=.10 if len(c)>40 else False)
        elif N=='C': m=(c>m50)&(P(c)<=P(m50))&(hi>-.3)
        elif N=='D': m=(r20>=.15)&(P(r20)<.15)&(hi>-.3)
        elif N=='E': m=(c>hh[50])&(c/m20<1.05)&(v>=v20)
        else: m=(c>hh[250])&(c/m20<1.08)&(P(c)<=P(hh[250]))
        cand=np.where(m)[0];last=-1
        for i in cand:
            if i<=last or i<250 or i+2>=n or D[i]<'2016' or D[i] not in VI: continue
            lq=np.median(val[i-19:i+1])
            if lq<2: continue
            if fb:
                j=bisect.bisect_right(eb,i)-1
                if j<0 or i-eb[j]>70: continue
                e=E[j];cn=e['core']-e['fcv']
                if not(e['ni']>5e9 and (e['nib']<=0 or e['ni']>=1.5*e['nib']) and e['core']-e['coreb']>=.5*max(e['dp'],1) and e['core']>=.7*e['pbt'] and e['dp']>0): continue
                if fb==2:
                    mc=e['pec']*e['core']*3.2*c[i]/c[max(0,eb[j]-1)] if e['pec']<900 else 1e18
                    if cn<=0 or mc/(cn*3.2)>=20 or e['dil']>=.2 or e['adv']>=.1: continue
            a=i+1
            if o[a]/c[i]-1>=lim or v[a]==0: continue
            x={D[a]:c[a]/o[a]-1-CB};pk=c[a];t=a;sell=False
            while True:
                pk=max(pk,c[t]);age=t-a
                sell=sell or age>=2 and (age>=mx or ex=='ma20' and c[t]<m20[t] or ex=='ma50' and c[t]<m50[t] or ex=='tr15' and c[t]<.85*pk )
                t+=1
                if t>=n: break
                if sell and v[t]>0 and h[t]>c[t-1]*(1-lim): x[D[t]]=o[t]/c[t-1]-1-CS;break
                x[D[t]]=c[t]/c[t-1]-1
            last=t;z=min(t,n-1);R=float(np.prod([1+y for y in x.values()])-1);b=VI[D[i]];ve=VC[VI.get(D[z],len(VC)-1)]/VC[b]-1
            out.append((nm,dict(s=s,b=D[i],liq=float(lq),x=x,ret=R,ex=R-float(ve),vr=float(v[i]/v20[i-1]),kh=bool(VC[b]>=VM[b]),n=len(x))))
    return out
if __name__=='__main__':
    S=sorted(f[:-5] for f in os.listdir('ohlc') if len(f)==8 and f!='VNI.json')
    with Pool(4) as p: A=[z for a in p.map(run,S,16) for z in a]
    G=collections.defaultdict(list)
    for nm,p in A: G[nm].append(p)
    json.dump(G,open('sg3.json','w'))
    f=lambda z:'n%-5d ret%+5.1f ex%+5.1f mid%+5.1f ngay%3d'%(len(z),100*np.mean([p['ret'] for p in z]),100*np.mean([p['ex'] for p in z]),100*np.median([p['ret'] for p in z]),np.mean([p['n'] for p in z])) if z else 'n0'
    for nm in VAR: print(f'{nm:16s}',' | '.join(f([p for p in G[nm] if H(p)]) for H in(lambda p:p['b']<'2022',lambda p:p['b']>='2022',lambda p:p['b']>='2022' and p['kh'],lambda p:p['b']>='2022' and not p['kh'])))
    for nm in('A F2 t','C F2 t','D F2 t','B F2 t'): print(nm,'MSR',[(p['b'],round(p['ret']*100),p['kh']) for p in G[nm] if p['s']=='MSR'])
