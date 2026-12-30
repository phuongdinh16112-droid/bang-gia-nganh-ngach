import json,sys; sys.path.insert(0,'bn1')
src=open('ghep2.py').read(); exec(src[:src.index("for bt,bad in")]); from sys_sap import run
from multiprocessing import Pool
Z2={s:i for i,s in enumerate(S)}; bad=lambda s,d:R.co(s,d,1) or R.lo2(s,d)
def d30(p):
    j=Z2.get(p['s']); 
    if j is None: return True
    i=max(k for k,d in enumerate(D) if d<p['b']); return C[j,i]/np.nanmax(C[j,max(0,i-250):i+1])-1>=-.30
SET=[('phí 1 tỷ','cqn_b','xx_capold','QFnopre',1,(.0065,.0085)),('phí 500tr','cqn_b','xx_capold','QFnopre',.5,(.0065,.0085)),('phí 300tr','cqn_b','xx_capold','QFnopre',.3,(.0065,.0085)),('không phí 1 tỷ','cqn_a','cap_a','QNnopre',1,(.005,.006)),('trượt 1%','cqn_c','y_c','QCnopre',1,(.0115,.0135))]
O_,inf=bd(10,-.12,.015,10,15,5,.2,bad); print(len(O_),inf)
json.dump([dict(p,sig=p['b']) for p in O_],open('sap_tr.json','w'))
def one(a):
    n,f,ln,tag,acc,(cb,cs)=a; P=json.load(open(f'bn1/lq/{f}.json')); b0={(p['b'],p['s']) for p in json.load(open(f'bn1/lq/{ln}.json'))}
    LN=[p for p in P if (p['b'],p['s']) in b0]; CQ=[p for p in P if (p['b'],p['s']) not in b0]; LN2=[p for p in LN if d30(p) and not bad(p['s'],p['b'])]; CQ2=[p for p in CQ if not bad(p['s'],p['b'])]
    q=[]
    for p in O_:
        x=dict(p['x']); d=sorted(x); x[d[0]]=(1+x[d[0]])/(1+cb)-1; x[d[-1]]=(1+x[d[-1]])*(1-cs)-1; q.append(dict(p,x=x,k='S'))
    return [(n,'đang chạy',run(tag,LN+CQ,acc,'them')),(n,'+lọc nguy cơ',run(tag,[p for p in LN if not bad(p['s'],p['b'])]+CQ2,acc,'them')),(n,'+lọc đỉnh',run(tag,LN2+CQ2,acc,'them')),(n,'+sập (thêm)',run(tag,LN2+CQ2+q,acc,'them')),(n,'+sập (chung 50%)',run(tag,LN2+CQ2+q,acc,'chung')),(n,'chỉ sập, k lọc đỉnh',run(tag,LN+CQ2+q,acc,'them'))]
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.map(one,SET,1):
            for n,k,(a,b,c) in r: print(f'{n:15s}{k:22s} 16–21 {a} | 22+ {b} | cả kỳ {c}')
