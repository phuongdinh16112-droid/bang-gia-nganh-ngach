_t=open('vni3.py').read(); exec(_t[:_t.index("\nif __name__")])
import lnf,collections; FF=lnf.F
def sim2(P,B,ACC,good,bad_,isb,rate=0,LNC=.5,CAPF=.1,COSTL=.002,track=None):
    wl=ws_=0;eq=1.0;out=[]
    for k in range(1,len(P)):
        d0,v0,_,e0=P[k-1];d1,v1,_,_=P[k];r=v1/v0-1;idle=max(0,1-e0);ws=[];w2=[]
        for p,x in B.get(d1,[]):
            w=min(idle*p['w'],CAPF*p['liq']/(ACC*eq)); (w2 if p.get('k')=='S' else ws).append([w,x,bad_ if isb(p) else good])
        tl=sum(a[0] for a in ws)
        if tl>LNC: ws=[[a[0]*LNC/tl,a[1],a[2]] for a in ws];tl=LNC
        if tl>idle and tl>0: ws=[[a[0]*idle/tl,a[1],a[2]] for a in ws]
        ws=[[min(a[0],a[2]),a[1]] for a in ws];tl=sum(a[0] for a in ws)
        cap=max(0,idle-tl);t2=sum(a[0] for a in w2)
        if t2>cap: w2=[[a[0]*cap/t2,a[1]] for a in w2];t2=cap
        ca=max(0,idle-tl-t2)
        r+=sum(a[0]*a[1] for a in ws+w2)-abs(tl-wl)*COSTL-abs(t2-ws_)*COSTL+ca*rate/250
        wl,ws_=tl,t2;eq*=1+r;out.append((d1,eq))
        if track is not None: track.append((d1,e0,tl,t2,ca))
    return out
Bx=collections.defaultdict(list)
for p in LN+CQ+OLD:
    for d,x in p['x'].items(): Bx[d].append((p,x))
P1=json.load(open('bn1/o16_QFnopre.full'));P2=json.load(open('bn1/o22_QFnopre.full'))
import inspect
stt=st if 'st' in globals() else None
def st_(c,a,b):
    v=[x[1] for x in c if a<=x[0]<b];pk=v[0];dd=0
    for z in v: pk=max(pk,z);dd=min(dd,z/pk-1)
    return round(((v[-1]/v[0])**(250/len(v))-1)*100,1),round(dd*100,1)
def R2(good,bd,isb,rate=0,tr=None):
    a=sim2(P1,Bx,1,good,bd,isb,rate,track=tr);c=sim2(P2,Bx,1,good,bd,isb,rate)
    return st_(a,'2016','2022'),st_(c,'2022','2027'),st_(a,'2016','2027')
dil=lambda th:(lambda p:p.get('k')!='S' and (p['b'],p['s']) in FF and (FF[(p['b'],p['s'])]['cp'] or 0)>th)
one=lambda th:(lambda p:p.get('k')!='S' and (p['b'],p['s']) in FF and (FF[(p['b'],p['s'])]['mot'] or 0)>=th)
no=lambda p:False
if __name__=='__main__':
    tr=[];print('goc',*R2(.125,.125,no,0,tr))
    for a,b in(('2016','2022'),('2022','2027')):
        x=np.array([t[1:] for t in tr if a<=t[0]<b]).mean(0);print(a,'PP1 %.0f%% LN/CQ %.0f%% SAP %.0f%% tien ranh %.0f%%'%tuple(x*100))
    for q in(.01,.02,.03,.04): print('tien ranh lai',q,*R2(.125,.125,no,q))
    for g_ in(.14,.15,.17): print('tran chung',g_,*R2(g_,g_,no))
    for th in(5,10,20,30):
        for g_,b_ in((.125,.0625),(.15,.0625),(.15,.075),(.17,.0625)): print('pha loang>',th,g_,b_,*R2(g_,b_,dil(th)))
    for th in(30,40,50):
        for g_,b_ in((.125,.0625),(.15,.075)): print('1 lan>=',th,g_,b_,*R2(g_,b_,one(th)))
