exec(open('cuoi3.py').read().split("print('không sập ")[0])
Q0,inf=bv('x'); idx={s:i for i,s in enumerate(S)}; dx={d:i for i,d in enumerate(D)}
json.dump([dict(p,p0=float(O[idx[p['s']],dx[p['d0']]]),p1=float(C[idx[p['s']],dx[p['e']]]),f=float(C[idx[p['s']],dx[p['b']]]/C[idx[p['s']],dx[p['b']]-20]-1)) for p in Q0],open('sap_tr.json','w'))
def cs2(O,cb,cs_):
    q=[]
    for p in O:
        x=dict(p['x']); d=sorted(x); x[d[0]]=(1+x[d[0]])/(1+cb)-1; x[d[-1]]=(1+x[d[-1]])*(1-cs_)-1; q.append(dict(p,x=x,k='S'))
    return q
keep=[]
for n,fl,ln,tag,acc,(cb,cs_) in SET:
    P=json.load(open(f'bn1/lq/{fl}.json')); b0={(p['b'],p['s']) for p in json.load(open(f'bn1/lq/{ln}.json'))}; L1=[p for p in P if (p['b'],p['s']) in b0]
    LN2=[p for p in L1 if d30(p) and not bad(p['s'],p['b'])]; CQ1=[p for p in P if (p['b'],p['s']) not in b0]; CQ2=[p for p in CQ1 if not bad(p['s'],p['b'])]
    print(f'{n:16s} đang chạy',f(run(tag,L1+CQ1,acc,'them')),' | thêm cả hai',f(run(tag,LN2+CQ2+cs2(Q0,cb,cs_),acc,'them')))
    if ln=='xx_capold': keep=[[p['b'],p['s']] for p in LN2]
json.dump(keep,open('ln_keep.json','w')); print(len(keep),keep[:2])
print('biến thể (phí, 1 tỷ)')
for lb,a in {'rơi 10%':dict(X=-.10),'rơi 14%':dict(X=-.14),'bật 1%':dict(b=.01),'bật 2%':dict(b=.02),'giữ 10':dict(HD=10),'giữ 20':dict(HD=20),'5 mã':dict(n=5),'20 mã':dict(n=20),'vốn 10%':dict(tot=.1),'vốn 30%':dict(tot=.3)}.items():
    q,_=bv('x',**a); print(f'{lb:10s}',f(run('QFnopre',LN+CQ+cst(q),1,'them')))
print('bỏ 11/2022',f(run('QFnopre',LN+CQ+cst([p for p in Q0 if p['b'][:7]!='2022-11']),1,'them')))
