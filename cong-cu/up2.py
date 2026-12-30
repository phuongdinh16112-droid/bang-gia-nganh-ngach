_s=open('up.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
CF=[(.125,.5),(.15,.5),(.15,.6),(.15,.7),(.15,.8),(.175,.7),(.2,.7)]
def fee3(a):
    n,fl,ln,tag,acc,(cb,cs_)=a
    X0=json.load(open(f'bn1/lq/{fl}.json')); b0={(p['b'],p['s']) for p in json.load(open(f'bn1/lq/{ln}.json'))}
    X=[p for p in X0 if (p['b'],p['s']) in b0 and d30(p) and not bad(p['s'],p['b'])]+[p for p in X0 if (p['b'],p['s']) not in b0 and not bad(p['s'],p['b'])]+cs2(Q0,cb,cs_)
    P=reb2(tag,50,.5)[0];B=Bk(X);return n,[FMT(simx(P,B,acc,c,l)) for c,l in CF]
def yr(c):
    o={};p=1.0
    for y in map(str,range(2016,2027)): e=[v for d,v in c if d[:4]==y][-1];o[y]=round(float(e/p-1)*100,1);p=e
    return o
def boot(sd):   # rut ngau nhien 80% so lenh LN
    import random
    r=random.Random(sd);K=set(r.sample(range(len(LN)),100));B=Bk([p for i,p in enumerate(LN) if i in K]+CQ+OLD)
    return [sum(map(list,three(simx(BASE,B,1,c,l))),[]) for c,l in((.125,.5),(.15,.7))]
if __name__=='__main__':
    top=sorted(LN,key=prod,reverse=True);print('5 lenh thang lon nhat',[(p['s'],p['b'],round(float(prod(p)))) for p in top[:5]],'5 lo nhat',[(p['s'],p['b'],round(float(prod(p)))) for p in top[-5:]])
    print(CF)
    for k in(0,5,10):
        ids={id(p) for p in top[:k]};B=Bk([p for p in LN if id(p) not in ids]+CQ+OLD);print('bo',k,'lenh thang lon nhat:',*['| '+FMT(simx(BASE,B,1,c,l)) for c,l in CF])
    with Pool(4) as p:
        for n,r in p.map(fee3,SET,1): print(n,*['| '+x for x in r])
        Z_=np.array(p.map(boot,range(80),5),float)
    d=Z_[:,1]-Z_[:,0];print('rut 80% lenh: moi hon cu, ti le lai cao hon (16-21,22+,ca ky)',(d[:,[0,2,4]]>0).mean(0),'sut tb cu/moi',Z_[:,0,5].mean().round(1),Z_[:,1,5].mean().round(1),'lai tb',Z_[:,0,4].mean().round(1),Z_[:,1,4].mean().round(1))
    print('cu ',yr(simx(BASE,Bx)));print('moi',yr(simx(BASE,Bx,1,.15,.7)))
    t=[];simx(BASE,Bx,1,.15,.7,track=t);t=np.array(t);print('von tb',t.mean(0).round(3),'LN cao nhat',t[:,1].max().round(2),'tong von cao nhat',t.sum(1).max().round(2))
