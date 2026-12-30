_s=open('up.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
FBK=json.load(open('floor.json'));BD=lambda s:{'HOSE':.07,'HNX':.10,'UPCOM':.15}.get(FBK.get(s,'HOSE'),.07)
def inc(s,i,cs):   # lai luot 1 phien tren 1 don vi vi the: (phan mua thap ban dong cua, phan ban cao mua lai dong cua)
    fee,tax,sl,eps,ks,ku=cs;j=sy.get(s)
    if j is None: return 0,0
    pc,o,h,l,c=C[j,i-1],O[j,i],H[j,i],L[j,i],C[j,i]
    if not(pc>0 and o>0 and h>0 and l>0 and V[j,i]>0): return 0,0
    b=BD(s)-.008;nx=O[j,i+1] if i+1<N and O[j,i+1]>0 else c
    cs_=min(c,nx) if (c/pc-1<=-b and c<=l*1.0001) else c   # dong cua san: khong ban duoc, tinh gia mo cua phien sau
    cb_=max(c,nx) if (c/pc-1>=b and c>=h*.9999) else c
    B=S_=0
    for k in ks:
        lim=pc*(1-k)
        if l<=lim*(1-eps): g=min(lim,o);B+=(1/len(ks))*(g/pc)*(cs_*(1-sl)*(1-tax-fee)/(g*(1+fee))-1)
    for k in ku:
        up=pc*(1+k)
        if h>=up*(1+eps): g=max(up,o);S_+=(1/len(ku))*(g/pc)*(g*(1-tax-fee)/(cb_*(1+sl)*(1+fee))-1)
    return B,S_
def pp1inc(lo,cs,ks_ku=None):   # luot tren PP1: [ngay]->(mua truoc, ban truoc) theo ty trong tai khoan
    T=json.load(open('bn1/t16_QFnopre.json'));W=json.load(open('bn1/t16_QFnopre.json.w'));R=collections.defaultdict(lambda:[0,0])
    for t in T:
        a,e=IX[t[0]],IX[t[1]];w=W[t[2]+'|'+t[0]]*(lo if vc[a-1]<vma[50][a-1] else 1)
        for i in range(a+3,e-1):
            x=inc(t[2],i,cs);R[Dl[i]][0]+=w*x[0];R[Dl[i]][1]+=w*x[1]
    return R
def lninc(cs):
    R={}
    for p in LN+CQ:
        ds=sorted(p['x']);a=IX[ds[0]]-1;e=IX[ds[-1]]
        for i in range(a+3,e-1): R[(id(p),Dl[i])]=inc(p['s'],i,cs)
    return R
def sim(P,cap,LNC,lo,cs):
    PI=pp1inc(lo,cs) if cs else {};LI=lninc(cs) if cs else {};wl=ws_=0;eq=1.0;out=[(P[0][0],1.0)];tot=[0,0]
    for k in range(1,len(P)):
        d0,v0,_,e0=P[k-1];d1,v1,_,_=P[k];r=v1/v0-1;idle=max(0,1-e0);a=[];b=[]
        for p,x in Bx.get(d1,[]):
            if p.get('k')=='S': b.append([min(idle*p['w'],.1*p['liq']/eq),x])
            else: a.append([min(idle*p['w'],.1*p['liq']/eq),x,cap if isLN(p) else .125,LI.get((id(p),d1),(0,0))])
        tl=sum(z[0] for z in a);m=min(LNC,idle)
        if tl>m and tl>0:
            for z in a: z[0]*=m/tl
        for z in a: z[0]=min(z[0],z[2])
        tl=sum(z[0] for z in a);cp=max(0,idle-tl);t2=sum(z[0] for z in b)
        if t2>cp:
            for z in b: z[0]*=cp/t2
            t2=cp
        r+=sum(z[0]*z[1] for z in a+b)-abs(tl-wl)*.002-abs(t2-ws_)*.002
        wp=e0+tl+t2;fb=min(1,max(0,1-wp)/wp) if wp>0 else 0;q=PI.get(d1,(0,0))
        sb=(q[0]+sum(z[0]*z[3][0] for z in a))*fb;ss=q[1]+sum(z[0]*z[3][1] for z in a);tot[0]+=sb;tot[1]+=ss;r+=sb+ss
        wl,ws_=tl,t2;eq*=1+r;out.append((d1,eq))
    return out,tot
K3=(.01,.02,.03);U3=(.01,.015,.02)
CS=[('khong luot',None),('ban cu: chi thue, khop de',(0,.001,0,0,K3,U3)),('chi thue, khop chac 0,3%',(0,.001,0,.003,K3,U3)),('chi thue, khop chac, truot 0,2%',(0,.001,.002,.003,K3,U3)),('chi thue, khop chac, truot 0,5%',(0,.001,.005,.003,K3,U3)),('phi 0,15%+thue, khop chac',(.0015,.001,0,.003,K3,U3)),('phi 0,15%+thue, khop chac, truot 0,2%',(.0015,.001,.002,.003,K3,U3)),('phi 0,15%+thue, truot 0,5%',(.0015,.001,.005,.003,K3,U3)),
 ('chi MUA THAP: phi+thue, truot 0,2',(.0015,.001,.002,.003,K3,())),('chi BAN CAO: phi+thue, truot 0,2',(.0015,.001,.002,.003,(),U3)),('chi MUA THAP: chi thue, truot 0,2',(0,.001,.002,.003,K3,())),('chi BAN CAO: chi thue, truot 0,2',(0,.001,.002,.003,(),U3)),
 ('mua -3/-4/-5 : phi+thue, truot 0,2',(.0015,.001,.002,.003,(.03,.04,.05),())),('ban +3/4/5: phi+thue, truot 0,2',(.0015,.001,.002,.003,(),(.03,.04,.05)))]
P0=json.load(open('bn1/o16_QFnopre.full'))
def job(a):
    n,cs=a;o=[]
    for P,cap,LNC,lo in((P0,.125,.5,1),(BASE,.15,.7,.5)):
        c,t=sim(P,cap,LNC,lo,cs);o.append(FMT(c)+' (mua thap %.1f, ban cao %.1f diem/nam)'%(t[0]*100/11,t[1]*100/11))
    return n,o
if __name__=='__main__':
    with Pool(4) as p:
        for n,o in p.map(job,CS,1): print(f'{n:40s} CU {o[0]} | MOI {o[1]}')
