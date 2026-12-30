_s=open('lam.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
from multiprocessing import Pool
vma={n:np.array([np.mean(vc[max(0,i-n+1):i+1]) for i in range(len(vc))]) for n in(20,30,40,50,60,75,100,150,200)}
def reb2(tag,n,lo,rnd=None):
    f_=f'bn1/t16_{tag}.json';T=json.load(open(f_));W=json.load(open(f_+'.w'));F=json.load(open(f'bn1/o16_{tag}.full'))
    TB=collections.defaultdict(list);nh=0
    for k,t in enumerate(T): TB[t[0]].append((k,t))
    cash=1.0;val=1.0;pos=[];cv=[]
    for x in F:
        d=x[0];i=IX[d];keep=[]
        for h in pos:
            if d==h[0][1]: cash+=h[1]*(1+h[0][3])
            else: keep.append(h)
        pos=keep
        for k,t in TB.get(d,[]):
            weak=(k in rnd) if rnd is not None else (n and vc[i-1]<vma[n][i-1])
            g_=lo if weak else 1;nh+=bool(weak);am=min(W[t[2]+'|'+t[0]]*val*g_,max(cash,0));cash-=am;pos.append([t,am,sy.get(t[2])])
        v=cash+sum(am*(C[j,i]/1000/t[7]*(1-.0065) if j is not None and C[j,i]>0 else 1) for t,am,j in pos)
        cv.append([d,v,1,1-cash/v]);val=v
    return cv,nh
def three(c): return st_(c,'2016','2022'),st_(c,'2022','2027'),st_(c,'2016','2027')
def go(a): c,nh=reb2('QFnopre',*a);return a,nh,three(sim2(c,Bx,1,.125,.125,no))
def fee(a):
    n,fl,ln,tag,acc,(cb,cs_)=a
    X0=json.load(open(f'bn1/lq/{fl}.json')); b0={(p['b'],p['s']) for p in json.load(open(f'bn1/lq/{ln}.json'))}
    X=[p for p in X0 if (p['b'],p['s']) in b0 and d30(p) and not bad(p['s'],p['b'])]+[p for p in X0 if (p['b'],p['s']) not in b0 and not bad(p['s'],p['b'])]+cs2(Q0,cb,cs_)
    B=collections.defaultdict(list)
    for p in X:
        for d,x in p['x'].items(): B[d].append((p,x))
    return n,[three(sim2(reb2(tag,*z)[0],B,acc,.125,.125,no)) for z in((None,1),(50,.5),(50,0))]
def pm(sd):
    import random
    T=json.load(open('bn1/t16_QFnopre.json'));r=random.Random(sd);s=set(r.sample(range(len(T)),NH));return three(sim2(reb2('QFnopre',None,.5,s)[0],Bx,1,.125,.125,no))
NH=reb2('QFnopre',50,.5)[1]
if __name__=='__main__':
    with Pool(4) as p:
        for a,nh,r in p.map(go,[(None,1)]+[(n,.5) for n in vma]+[(50,x) for x in(0,.25,.75)]+[(n,0) for n in(30,40,60,100)],1): print('tb',a[0],'he so khi yeu',a[1],'| so lenh giam',nh,'|',*r)
        fr=[x for x in SET if os.path.exists(f'bn1/t16_{x[3]}.json.w')] if 'os' in globals() else SET
        for n,r in p.map(fee,fr,1): print(n,*['| '+' '.join(map(str,z)) for z in r])
        Z_=np.array([sum(map(list,x),[]) for x in p.map(pm,range(60),4)],float)
    me=np.array(sum(map(list,go((50,.5))[2]),[]),float);print('that',me,'| giam ngau nhien cung so lenh tb',Z_.mean(0).round(1),'| kem hon that',[round(float((Z_[:,k]<me[k]).mean()),2) for k in range(6)])
