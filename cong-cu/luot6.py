_s=open('luot4.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
FE,TX,SL,EP=.0015,.001,.001,.003
LL=[(p['s'],IX[sorted(p['x'])[0]]-1,IX[sorted(p['x'])[-1]]) for p in LN if p['s'] in sy]
PP=[(t[2],IX[t[0]],IX[t[1]]) for t in json.load(open('bn1/t16_QFnopre.json')) if t[2] in sy]
Q={'LN':LL,'PP1':PP}
def ma(j,i,n): return float(np.mean(C[j,i-n:i]))
def rsi(j,i,n=14):
    d=np.diff(C[j,i-n-1:i]);u=d[d>0].sum();w=-d[d<0].sum();return 100*u/(u+w) if u+w else 50
COND={'moi luc':lambda j,i,x:True,'manh:tren TB20':lambda j,i,x:C[j,i-1]>ma(j,i,20),'yeu:duoi TB20':lambda j,i,x:C[j,i-1]<ma(j,i,20),
 'yeu:duoi TB10':lambda j,i,x:C[j,i-1]<ma(j,i,10),'nong:cao hon TB20 10%':lambda j,i,x:C[j,i-1]>ma(j,i,20)*1.10,'nong:cao hon TB20 20%':lambda j,i,x:C[j,i-1]>ma(j,i,20)*1.20,
 'RSI>75':lambda j,i,x:rsi(j,i)>75,'dang lo':lambda j,i,x:C[j,i-1]<C[j,x],'dang lai>15%':lambda j,i,x:C[j,i-1]>C[j,x]*1.15}
def ok(j,i): return V[j,i]>0 and H[j,i]>0 and L[j,i]>0 and O[j,i]>0
def sellback(qs,cond,k,y,m):   # ban +k% so hom truoc, mua lai thap hon gia ban y% trong m phien, khong duoc thi mua lai dong cua phien m
    f=COND[cond];r=[]
    for s,x,e in Q[qs]:
        j=sy[s];b=BD(s)-.008;i=x+3
        while i<e-1:
            pc=C[j,i-1];up=pc*(1+k)
            if not(ok(j,i) and k<b+.008 and f(j,i,x) and H[j,i]>=up*(1+EP)): i+=1;continue
            g=max(up,O[j,i])*(1-TX-FE);t=g*(1-y);z=None;q=i
            for q in range(i+1,min(i+m,e-1)+1):
                if ok(j,q) and L[j,q]<=t*(1-EP): z=min(t,O[j,q]);break
            if z is None:
                q=min(i+m,e-1);z=C[j,q]*(1+SL)
                if C[j,q]/C[j,q-1]-1>=b: z=max(z,O[j,q+1])
            r.append((Dl[i],g/(z*(1+FE))-1));i=q+3
    return r
def buyadd(qs,cond,k,z,m):   # mua them -k% , ban lai so do +z% trong m phien (co cu ban duoc ngay phien sau), khong duoc thi ban dong cua phien m
    f=COND[cond];r=[]
    for s,x,e in Q[qs]:
        j=sy[s];b=BD(s)-.008;i=x+3
        while i<e-1:
            pc=C[j,i-1];lo=pc*(1-k)
            if not(ok(j,i) and f(j,i,x) and L[j,i]<=lo*(1-EP)): i+=1;continue
            g=min(lo,O[j,i])*(1+FE);t=g*(1+z);w=None;q=i
            for q in range(i+1,min(i+m,e-1)+1):
                if ok(j,q) and H[j,q]>=t*(1+EP): w=max(t,O[j,q]);break
            if w is None:
                q=min(i+m,e-1);w=C[j,q]*(1-SL)
                if m==0: q=i;w=C[j,i]*(1-SL)
                if C[j,q]/C[j,q-1]-1<=-b: w=min(w,O[j,q+1])
            r.append((Dl[i],w*(1-TX-FE)/g-1));i=q+3
    return r
def S(r):
    o=[]
    for a,b,n in(('2016','2022',6),('2022','2027',5)):
        v=[y for d,y in r if a<=d<b];o.append((len(v),round(100*float(np.mean(v)),2) if v else 0,round(12.5*float(sum(v))/n,2)))
    return o
def job(a):
    fn,q,c,p=a;return a,S((sellback if fn=='BAN' else buyadd)(q,c,*p))
if __name__=='__main__':
    G=[('BAN',q,c,(k,y,m)) for q in Q for c in COND for k in(.03,.05) for y in(.03,.05,.08) for m in(3,5,10)]+[('MUA',q,c,(k,z,m)) for q in Q for c in COND for k in(.03,.05) for z in(.03,.05,.08) for m in(0,3,5,10)]
    with Pool(4) as p: R=p.map(job,G,8)
    json.dump([[list(a),b] for a,b in R],open('luot6.json','w'))
    for fn in('BAN','MUA'):
        for q in Q:
            X=[(a,b) for a,b in R if a[0]==fn and a[1]==q];pos=[(a,b) for a,b in X if b[0][1]>0 and b[1][1]>0 and b[0][0]>=15 and b[1][0]>=15]
            print('==',fn,q,'dat ca 2 giai doan',len(pos),'/',len(X))
            for c in COND:
                Y=[b for a,b in X if a[2]==c];print('  ',c,'tb diem/nam %.2f | %.2f'%(np.mean([b[0][2] for b in Y]),np.mean([b[1][2] for b in Y])),'dat',sum(1 for a,b in pos if a[2]==c),'/',len(Y))
            for a,b in sorted(pos,key=lambda t:-min(t[1][0][2],t[1][1][2]))[:5]: print('     ',a[2:],b)
