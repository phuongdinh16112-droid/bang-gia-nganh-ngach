# Đà tăng toàn thị trường. Tín hiệu ở giá đóng cửa phiên t, khớp giá mở cửa phiên t+1 (ATO). T+2: bán sớm nhất 2 phiên sau ngày mua.
import pickle,numpy as np,os,sys
E=os.environ.get
P=pickle.load(open('P.pkl','rb')); D=P['dates']; C=P['C']; O=P['O']; H=P['H']; L=P['L']; V=P['V']; vc=P['vc']; S=P['syms']
n,T=C.shape
def ffill(a):
    a=a.copy()
    for t in range(1,a.shape[1]):
        m=np.isnan(a[:,t]); a[m,t]=a[m,t-1]
    return a
Cf=ffill(C); Of=np.where(np.isnan(O),Cf,O)
val=np.nan_to_num(C*V)
def roll_mean(a,w):
    cs=np.cumsum(np.nan_to_num(a),axis=-1); r=np.full_like(a,np.nan,dtype=float)
    r[...,w:]=(cs[...,w:]-cs[...,:-w])/w; return r
liq=roll_mean(val,20)
cache={}
def ma(w):
    if ('ma',w) not in cache: cache[('ma',w)]=roll_mean(Cf,w)
    return cache[('ma',w)]
def mx(w):
    if ('mx',w) not in cache:
        from numpy.lib.stride_tricks import sliding_window_view as sw
        r=np.full_like(Cf,np.nan); r[:,w-1:]=np.nanmax(sw(Cf,w,axis=1),axis=2); cache[('mx',w)]=r
    return cache[('mx',w)]
tr=np.fmax(np.nan_to_num(H-L),np.fmax(np.abs(np.nan_to_num(H)-np.roll(Cf,1,1)),np.abs(np.nan_to_num(L)-np.roll(Cf,1,1))))
atr=roll_mean(tr,20)
vma=lambda w: np.convolve(vc,np.ones(w)/w,'full')[:T]
def run(FROM='2017-01-01',TO='2026-12-31',N=8,RB=5,LB=120,LIQ=3e9,NEAR=0.9,HI=250,VF=50,ATRK=3.0,FB=0.0,FS=0.001,SLP=0.001,MODE='rs',VOLX=1.5,MAS=50):
    vm=vma(VF) if VF else None
    lb=np.full_like(Cf,np.nan); lb[:,LB:]=Cf[:,LB:]/Cf[:,:-LB]-1
    rs=lb-(np.r_[np.full(LB,np.nan),vc[LB:]/vc[:-LB]-1])[None,:]
    mh=mx(HI); m50=ma(MAS); vavg=roll_mean(np.nan_to_num(V),20)
    t0=next(i for i,d in enumerate(D) if d>=FROM); t1=max(i for i,d in enumerate(D) if d<=TO)
    cash=1.0; pos={}; curve=[]; trades=[]; pend_buy=[]; pend_sell=set()
    for t in range(t0,t1+1):
        # khớp lệnh ATO hôm nay
        for i in list(pend_sell):
            if i in pos:
                u,bp,bt,hc=pos.pop(i); px=Of[i,t]*(1-SLP); cash+=u*px*(1-FS); trades.append((D[t],S[i],px*(1-FS)/(bp*(1+FB))-1))
        pend_sell=set()
        if pend_buy:
            eq=cash+sum(u*Cf[i,t-1] for i,(u,*_) in pos.items())
            for i in pend_buy:
                if len(pos)>=N or i in pos: continue
                amt=min(eq/N,cash)
                if amt<=eq/N*0.3: break
                px=Of[i,t]*(1+SLP)
                if not np.isfinite(px) or px<=0: continue
                pos[i]=[amt*(1-FB)/px,px,t,px]; cash-=amt
            pend_buy=[]
        # tín hiệu cuối phiên
        reg = True if not VF else vc[t]>vm[t]
        for i,p in pos.items():
            c=Cf[i,t]; p[3]=max(p[3],c)
            if t-p[2]<2: continue
            if (not reg) or c<p[3]-ATRK*atr[i,t] or (MODE=='rs' and t%RB==0 and i not in keep):
                pend_sell.add(i)
        if t%RB==0 or MODE=='bo':
            ok=(liq[:,t]>=LIQ)&(Cf[:,t]>m50[:,t])&(Cf[:,t]>=NEAR*mh[:,t])&np.isfinite(rs[:,t])&~np.isnan(C[:,t])
            if MODE=='bo': ok&=(Cf[:,t]>=mh[:,t]*0.9999)&(np.nan_to_num(V[:,t])>=VOLX*vavg[:,t])
            idx=np.where(ok)[0]; idx=idx[np.argsort(-rs[idx,t])]
            if MODE=='rs': keep=set(idx[:int(N*1.5)].tolist())
            if reg:
                free=N-len(pos)+len(pend_sell)
                pend_buy=[i for i in idx if i not in pos][:max(0,free)]
        elif MODE=='rs': pass
        if MODE=='bo': keep=set(pos)
        if t==t0 and MODE=='rs' and 'keep' not in dir(): keep=set()
        eqv=cash+sum(u*Cf[i,t] for i,(u,*_) in pos.items()); curve.append((D[t],eqv,vc[t]))
    return curve,trades
def stats(curve,trades,show=True):
    v=np.array([c[1] for c in curve]); vi=np.array([c[2] for c in curve])
    yrs=len(v)/250; cg=(v[-1]/v[0])**(1/yrs)-1
    dd=(v/np.maximum.accumulate(v)-1).min(); idd=(vi/np.maximum.accumulate(vi)-1).min()
    w=np.mean([x[2]>0 for x in trades]) if trades else 0; avg=np.mean([x[2] for x in trades]) if trades else 0
    y={}
    for d,a,b in curve: y.setdefault(d[:4],[a,a,b,b]); y[d[:4]][1]=a; y[d[:4]][3]=b
    ks=sorted(y); out=[]; pa=pb=None
    for k in ks:
        a0=pa or y[k][0]; b0=pb or y[k][2]; out.append((k,(y[k][1]/a0-1)*100,(y[k][3]/b0-1)*100)); pa=y[k][1]; pb=y[k][3]
    r=dict(cagr=cg*100,dd=dd*100,vcagr=((vi[-1]/vi[0])**(1/yrs)-1)*100,vdd=idd*100,n=len(trades),win=w*100,avg=avg*100,yrs=out)
    if show: print(f"{cg*100:+.1f}%/năm sụt {dd*100:.1f}% | VNI {r['vcagr']:+.1f}% sụt {idd*100:.1f}% | {len(trades)} lệnh thắng {w*100:.0f}% TB {avg*100:+.2f}%")
    return r
