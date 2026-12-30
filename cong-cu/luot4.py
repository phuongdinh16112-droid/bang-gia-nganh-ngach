_s=open('luot.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
# luot co dieu kien: chi nhom lai dot bien, hang da ve, gia trong phien thung -k so voi hom truoc -> mua them, ban lai so cu gia dong cua
below=lambda s,i,x: C[sy[s],i-1]<np.mean(C[sy[s],i-20:i])
losing=lambda s,i,x: C[sy[s],i-1]<C[sy[s],x]
CO={'moi luc':lambda *z:True,'duoi TB20':below,'dang lo':losing}
def simc(P,cap,LNC,k,cond,cs,part=1.0,liqcap=True):
    LI={};n=0
    for p in LN:
        ds=sorted(p['x']);x=IX[ds[0]]-1;e=IX[ds[-1]]
        for i in range(x+3,e-1):
            if p['s'] in sy and CO[cond](p['s'],i,x):
                fee,tax,sl,eps=cs;v=inc(p['s'],i,(fee,tax,sl,eps,(k,),()))[0]
                if v: LI[(id(p),Dl[i])]=v;n+=1
    wl=ws_=0;eq=1.0;out=[(P[0][0],1.0)];tot=0
    for q in range(1,len(P)):
        d0,v0,_,e0=P[q-1];d1,v1,_,_=P[q];r=v1/v0-1;idle=max(0,1-e0);a=[];b=[]
        for p,x in Bx.get(d1,[]):
            if p.get('k')=='S': b.append([min(idle*p['w'],.1*p['liq']/eq),x])
            else: a.append([min(idle*p['w'],.1*p['liq']/eq),x,cap if isLN(p) else .125,LI.get((id(p),d1),0)])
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
        s=sum(z[0]*z[3] for z in a)*f;tot+=s;r+=s
        wl,ws_=tl,t2;eq*=1+r;out.append((d1,eq))
    return FMT(out),round(tot*100/11,2),n
P0=json.load(open('bn1/o16_QFnopre.full'))
def job(a):
    k,cond,nm,cs=a;return nm,cond,k,simc(P0,.125,.5,k,cond,cs),simc(BASE,.15,.7,k,cond,cs)
if __name__=='__main__':
    print('khong luot: CU',FMT(simx(P0,Bx)),'| MOI',FMT(simx(BASE,Bx,1,.15,.7)))
    G=[(k,c,nm,cs) for nm,cs in(('phi.15 truot.1',(.0015,.001,.001,.003)),('phi.15 truot.3',(.0015,.001,.003,.003))) for c in CO for k in(.03,.04,.05,.06)]
    with Pool(4) as p:
        for r in p.map(job,G,1): print(*r[:3],'CU',*r[3],'| MOI',*r[4])
