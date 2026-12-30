_s=open('up2.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
_t=open('luot7.py').read(); _f=_t[_t.index("def adds"):_t.index("CF2=")]
_u=open('luot6.py').read(); _i=_u[_u.index("FE,TX"):_u.index("LL=")]; _o="def ok(j,i): return V[j,i]>0 and H[j,i]>0 and L[j,i]>0 and O[j,i]>0\n"
exec(_i+_o); FBK=json.load(open('floor.json')); BD=lambda s:{'HOSE':.07,'HNX':.10,'UPCOM':.15}.get(FBK.get(s,'HOSE'),.07)
exec(_f.replace("for p in LN:","for p in LNX:").replace("Bx.get","BX.get").replace("/eq)","/(ACC*eq))"))
def job(a):
    global LNX,BX,ACC
    n,fl,ln,tag,acc,(cb,cs_)=a
    X0=json.load(open(f'bn1/lq/{fl}.json')); b0={(p['b'],p['s']) for p in json.load(open(f'bn1/lq/{ln}.json'))}
    LNX=[p for p in X0 if (p['b'],p['s']) in b0 and d30(p) and not bad(p['s'],p['b'])]
    X=LNX+[p for p in X0 if (p['b'],p['s']) not in b0 and not bad(p['s'],p['b'])]+cs2(Q0,cb,cs_)
    BX=Bk(X);ACC=acc;P=json.load(open(f'bn1/o16_{tag}.full'));o=[simd(P,.125,.5,{}).split(' |')[0]]
    fe=0 if 'không phí' in n else .0015;sl=.01 if '1%' in n else .001
    for k in(.05,.06): o.append(simd(P,.125,.5,adds(k,.08,10,fe,sl)[0]).split(' |')[0])
    return n,o
if __name__=='__main__':
    with Pool(4) as p:
        for n,o in p.map(job,SET,1): print(f'{n:18s} khong luot {o[0]} | -5/+8 {o[1]} | -6/+8 {o[2]}')
    LNX=LN;BX=Bx;ACC=1
    P0=json.load(open('bn1/o16_QFnopre.full'))
    def yy(c): return yr(c)
    A=adds(.06,.08,10)[0]
    def curve(A):
        global FMT;sv=FMT;h={};FMT=lambda c:h.setdefault('c',c) and '';simd(P0,.125,.5,A);FMT=sv;return h['c']
    print('khong',yr(curve({})));print('luot ',yr(curve(A)))
    tr=adds(.06,.08,10)[1];v=sorted((t[1] for t in tr),reverse=True);print('so lan',len(v),'tb',np.mean(v).round(4),'bo 5 lan lai nhat tb',np.mean(v[5:]).round(4),'te nhat',[round(x,3) for x in v[-4:]])
