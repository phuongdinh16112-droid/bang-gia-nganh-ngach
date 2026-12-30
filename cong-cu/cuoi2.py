exec(open('cuoi.py').read().split("if __name__")[0].replace("print(len(O_),inf)","").replace("json.dump([dict(p,sig","0 and json.dump([dict(p,sig"))
P=json.load(open('bn1/lq/cqn_b.json')); b0={(p['b'],p['s']) for p in json.load(open('bn1/lq/xx_capold.json'))}
LN=[p for p in P if (p['b'],p['s']) in b0 and d30(p) and not bad(p['s'],p['b'])]; CQ=[p for p in P if (p['b'],p['s']) not in b0 and not bad(p['s'],p['b'])]
def cst(O):
    q=[]
    for p in O:
        x=dict(p['x']); d=sorted(x); x[d[0]]=(1+x[d[0]])/(1.0065)-1; x[d[-1]]=(1+x[d[-1]])*(1-.0085)-1; q.append(dict(p,x=x,k='S'))
    return q
f=lambda r:' '.join(f'{float(a):5.1f}/{float(b):6.1f}' for a,b in r)
print('không sập        ',f(run('QFnopre',LN+CQ,1,'them')))
print('chuẩn            ',f(run('QFnopre',LN+CQ+cst(O_),1,'them')))
print('bỏ 11/2022       ',f(run('QFnopre',LN+CQ+cst([p for p in O_ if p['b'][:7]!='2022-11']),1,'them')))
print('bỏ 11/22+03/20   ',f(run('QFnopre',LN+CQ+cst([p for p in O_ if p['b'][:7] not in('2022-11','2020-03')]),1,'them')))
for lb,args in {'rơi 10%':(10,-.10,.015,10,15,5,.2),'rơi 14%':(10,-.14,.015,10,15,5,.2),'bật 1%':(10,-.12,.01,10,15,5,.2),'bật 2%':(10,-.12,.02,10,15,5,.2),'giữ 10':(10,-.12,.015,10,10,5,.2),'giữ 20':(10,-.12,.015,10,20,5,.2),'5 mã':(10,-.12,.015,5,15,5,.2),'20 mã':(10,-.12,.015,20,15,5,.2),'GTGD 10 tỷ':(10,-.12,.015,10,15,10,.2),'vốn 10%':(10,-.12,.015,10,15,5,.1),'vốn 30%':(10,-.12,.015,10,15,5,.3)}.items():
    Ox,_=bd(*args,bad); print(f"{lb:17s}",f(run("QFnopre",LN+CQ+cst(Ox),1,"them")),len(Ox))
