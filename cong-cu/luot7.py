_s=open('luot6.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
import random
P0=json.load(open('bn1/o16_QFnopre.full'))
def adds(k,z,m,fe=FE,sl=SL,rnd=None):   # {(id,ngay):(lai trong ngay cua phan mua them, dang cam cuoi ngay)} ; phan mua them = 1 lan vi the
    A={};tr=[]
    for p in LN:
        s=p['s']
        if s not in sy: continue
        ds=sorted(p['x']);x=IX[ds[0]]-1;e=IX[ds[-1]];j=sy[s];b=BD(s)-.008;i=x+3
        picks=None
        if rnd is not None:
            n=rnd[1].get(id(p),0);c=list(range(x+3,e-1));picks=set(rnd[0].sample(c,min(n,len(c))))
        while i<e-1:
            pc=C[j,i-1];lo=pc*(1-k)
            hit=(i in picks) if picks is not None else (ok(j,i) and L[j,i]<=lo*(1-EP))
            if not hit or not ok(j,i): i+=1;continue
            g=(C[j,i]*(1+sl) if picks is not None else min(lo,O[j,i]))*(1+fe);t=g*(1+z);pv=g;lim=min(i+m,e-1)
            for q in range(i,lim+1):
                c=C[j,q] if C[j,q]>0 else pv;w=None
                if q>i and ok(j,q) and H[j,q]>=t*(1+EP): w=max(t,O[j,q])
                elif q==lim:
                    w=c*(1-sl)
                    if c/C[j,q-1]-1<=-b: w=min(w,O[j,q+1])
                v=(w*(1-TX-fe) if w is not None else c)
                A[(id(p),Dl[q])]=((v-pv)/g,);pv=v
                if w is not None: break
            tr.append((id(p),pv/g-1,q-i));i=q+3
    return A,tr
def simd(P,cap,LNC,A,part=1.0,tot=None):
    wl=ws_=0;eq=1.0;out=[(P[0][0],1.0)];mx=0;ex=0
    for q in range(1,len(P)):
        d0,v0,_,e0=P[q-1];d1,v1,_,_=P[q];r=v1/v0-1;idle=max(0,1-e0);a=[];b=[]
        for p,x in Bx.get(d1,[]):
            if p.get('k')=='S': b.append([min(idle*p['w'],.1*p['liq']/eq),x])
            else: a.append([min(idle*p['w'],.1*p['liq']/eq),x,cap if isLN(p) else .125,A.get((id(p),d1))])
        tl=sum(z[0] for z in a);m=min(LNC,idle)
        if tl>m and tl>0:
            for z in a: z[0]*=m/tl
        for z in a: z[0]=min(z[0],z[2])
        tl=sum(z[0] for z in a);cp=max(0,idle-tl);t2=sum(z[0] for z in b)
        if t2>cp:
            for z in b: z[0]*=cp/t2
            t2=cp
        r+=sum(z[0]*z[1] for z in a+b)-abs(tl-wl)*.002-abs(t2-ws_)*.002
        need=sum(z[0] for z in a if z[3])*part;free=max(0,1-e0-tl-t2);f=part*min(1,free/need) if need>0 else 0
        r+=sum(z[0]*z[3][0] for z in a if z[3])*f;ex+=need/part*f if need else 0;mx=max(mx,e0+tl+t2+(need/part*f if need else 0))
        wl,ws_=tl,t2;eq*=1+r;out.append((d1,eq))
    return FMT(out)+' | von mua them tb %.1f%%, tong von max %.0f%%'%(ex/len(P)*100,mx*100)
CF2=((P0,.125,.5),(BASE,.15,.7))
def job(a):
    if a[0]=='R':
        _,k,z,m,sd=a;_,tr=adds(k,z,m);n=collections.Counter(t[0] for t in tr);A,t2=adds(k,z,m,rnd=(random.Random(sd),n));return a,[simd(*c,A) for c in CF2],len(t2),round(100*float(np.mean([t[1] for t in t2])),2)
    k,z,m,fe,sl,pt=a;A,tr=adds(k,z,m,fe,sl);return a,[simd(*c,A,pt) for c in CF2],len(tr),round(100*float(np.mean([t[1] for t in tr])),2)
if __name__=='__main__':
    print('goc',FMT(simx(P0,Bx)),'||',FMT(simx(BASE,Bx,1,.15,.7)))
    G=[(k,z,m,.0015,.001,1.) for k in(.03,.04,.05,.06) for z,m in((.05,5),(.05,10),(.08,5),(.08,10),(.1,10),(.12,15))]+[(.03,.08,10,.0015,.005,1.),(.05,.08,10,.0015,.005,1.),(.03,.08,10,.0015,.001,.5),(.05,.08,10,.0015,.001,.5),(.04,.08,10,.0015,.001,.5)]+[('R',.03,.08,10,s) for s in range(16)]+[('R',.05,.08,10,s) for s in range(16)]
    with Pool(4) as p:
        for r in p.map(job,G,2): print(*r)
