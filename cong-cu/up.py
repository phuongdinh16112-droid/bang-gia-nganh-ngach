_s=open('yk2.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
BASE=reb2('QFnopre',50,.5)[0]
isLN=lambda p:p.get('k')!='S' and (p['b'],p['s']) in FF
VR=np.zeros(len(vc));VR[1:]=vc[1:]/vc[:-1]-1
def simx(P,B,acc=1,cap=.125,LNC=.5,weakcap=None,q=0,n=50,ec=.003,er=None,lnw=1,track=None):
    er=VR if er is None else er
    wl=ws_=we=0;eq=1.0;out=[(P[0][0],1.0)]
    for k in range(1,len(P)):
        d0,v0,_,e0=P[k-1];d1,v1,_,_=P[k];r=v1/v0-1;idle=max(0,1-e0);a=[];b=[];i=IX[d1]
        for p,x in B.get(d1,[]):
            if p.get('k')=='S': b.append([min(idle*p['w'],.1*p['liq']/(acc*eq)),x])
            else:
                c=cap if isLN(p) else .125
                if weakcap is not None and isLN(p) and p.get('wk'): c=weakcap
                # LN: phan ca ro chia theo so ma, tran moi ma c
                a.append([min(idle*p['w']*(cap/.125 if isLN(p) else 1) if False else idle*p['w'],.1*p['liq']/(acc*eq)),x,c])
        tl=sum(z[0] for z in a)
        if tl>LNC:
            for z in a: z[0]*=LNC/tl
            tl=LNC
        if tl>idle and tl>0:
            for z in a: z[0]*=idle/tl
        for z in a: z[0]=min(z[0],z[2])
        tl=sum(z[0] for z in a);cp=max(0,idle-tl);t2=sum(z[0] for z in b)
        if t2>cp:
            for z in b: z[0]*=cp/t2
            t2=cp
        fr=max(0,idle-tl-t2);w=q*fr if q and i>200 and vc[i-1]>vma[n][i-1] else 0
        # doi ty trong ETF chi khi lech >5 diem hoac vao/ra
        if w and we and abs(w-we)<.05 and we<=fr: w=we
        r+=sum(z[0]*z[1] for z in a+b)-abs(tl-wl)*.002-abs(t2-ws_)*.002+w*er[i]-abs(w-we)*ec
        wl,ws_,we=tl,t2,w;eq*=1+r;out.append((d1,eq))
        if track is not None: track.append((e0,tl,t2,w))
    return out
def Bk(L_):
    B=collections.defaultdict(list)
    for p in L_:
        for d,x in p['x'].items(): B[d].append((p,x))
    return B
FMT=lambda c:' '.join('%.1f/%.1f'%tuple(map(float,z)) for z in three(c))
if __name__=='__main__':
    print('goc',FMT(simx(BASE,Bx)));print('phan bo LN: so ma moi dot',collections.Counter(collections.Counter(p['b'] for p in LN).values()))
    print('w LN mau',[p['w'] for p in LN][:6])
    for cap in(.15,.175,.2,.25,.3):
        for L in(.5,.6,.7,.8,1): print('LN tran',cap,'ro',L,FMT(simx(BASE,Bx,cap=cap,LNC=L)))
    for n in(20,50,100,200):
        for q in(.3,.5,1): print('ETF n',n,'q',q,FMT(simx(BASE,Bx,q=q,n=n)))
    t=[];simx(BASE,Bx,track=t);print('von tb',np.mean(np.array(t),0).round(3))
