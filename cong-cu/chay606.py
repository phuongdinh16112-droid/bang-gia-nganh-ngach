import json,os,statistics as st,bisect,datetime as dt
V=[z[0] for z in json.load(open('gtk533/VNM.json'))];IV={d:i for i,d in enumerate(V)}
S=sorted({f[:-7] for f in os.listdir('gop605')});A={};K={}
for s in S:
    try:g=json.load(open(f'gop605/{s}-2.json'));c=json.load(open(f'gop605/{s}-4.json')) if os.path.exists(f'gop605/{s}-4.json') else {}
    except Exception:continue
    P=json.load(open(f'gtk533/{s}.json'))
    if len(P)>150:A[s]=P
    if g.get('5') and g.get('3') and s in A:K[s]=(g['3'],g['5'],g.get('21') or g.get('19') or {},c.get('104') or {})
print(len(A),'mã có giá,',len(K),'mã có biên gộp')
D={s:[z[0] for z in P] for s,P in A.items()}
lui=lambda y,k,n:(lambda z:f'{z//4}-{z%4+1}')(y*4+k-1-n)
E=[];R=[]
for y in range(2015,2027):
    for k in(1,2,3,4):
        if (y,k)>(2026,3):continue
        q=dt.date(y,3*k,31 if k in(1,4) else 30);ngay=(q+dt.timedelta(46)).isoformat();ro=[];kv=[]
        for s,P in A.items():
            i=bisect.bisect_left(D[s],ngay)
            if i<21 or i>=len(P):continue
            tk=st.median((z[2] or 0)*(z[3] or 0)/1e9 for z in P[i-20:i])
            if tk<1 or not P[i][1]:continue
            x=(P[i+60][1]/P[i][1]-1)*100-.5 if i+60<len(P) and P[i+60][1] else None
            if x is not None:ro.append(x)
            if s not in K:continue
            dt_,gp,ni,cf=K[s];b=lambda n:(gp[lui(y,k,n)]/dt_[lui(y,k,n)]*100) if gp.get(lui(y,k,n)) is not None and (dt_.get(lui(y,k,n)) or 0)>0 else None
            if (dt_.get(lui(y,k,0)) or 0)<50e9:continue
            B=[b(n) for n in(0,1,2,3,4)];N=(ni.get(lui(y,k,0)),ni.get(lui(y,k,4)))
            if None in B or None in N or N[1]<=0 or N[0]<1.3*N[1]:continue
            dau=B[0]>B[1]>B[2]>B[3] and B[0]>=B[4]+1.5;rise3=B[0]>B[1]>B[2]>B[3]
            nx=b(-1);c4=[cf.get(lui(y,k,n)) for n in range(4)]
            kv.append(dict(s=s,q=(y,k),dau=dau,doi=not rise3,b=B[0],nx=nx,cf=None if None in c4 else sum(c4),x=x,d=ngay))
        if len(ro)>=20:
            m=st.mean(ro)
            for e in kv:e['h']=None if e['x'] is None else e['x']-m
        else:
            for e in kv:e['h']=None
        E+=kv
json.dump(E,open('kq606.json','w'))
GD=(('2016–21',2016,2021),('từ 2022',2022,2026))
def inn(t,Z):
    h=[e['h'] for e in Z if e['h'] is not None]
    print('  ',t,len(h),'lần',f"hơn rổ TB {st.mean(h):+.1f} giữa {st.median(h):+.1f}, thua rổ {100*sum(u<0 for u in h)/len(h):.0f}%" if h else '')
    return h
def ky(X,Y):
    a={};b={}
    for e in X:
        if e['h'] is not None:a.setdefault(tuple(e['q']),[]).append(e['h'])
    for e in Y:
        if e['h'] is not None:b.setdefault(tuple(e['q']),[]).append(e['h'])
    w=[st.mean(a[k])-st.mean(b[k]) for k in a if k in b];return f'{sum(u>0 for u in w)}/{len(w)} kỳ hơn'
for nm,a,b in GD:
    X=[e for e in E if a<=int(e['d'][:4])<=b];print('##',nm,len(X))
    for t,f in(('A có dấu',lambda e:e['dau']),('A đối chứng',lambda e:e['doi'])):
        z=[e for e in X if f(e) and e['nx'] is not None]
        print('  ',t,len(z),f"giữ được {100*sum(e['nx']>=e['b']-.5 for e in z)/len(z):.0f}% | biên quý sau đổi TB {st.mean(e['nx']-e['b'] for e in z):+.1f} giữa {st.median(e['nx']-e['b'] for e in z):+.1f}")
    u=[e for e in X if e['dau']];v=[e for e in X if e['doi']];inn('B có dấu',u);inn('B đối chứng',v);print('  ',ky(u,v))
    u=[e for e in X if e['cf'] is not None and e['cf']>0];v=[e for e in X if e['cf'] is not None and e['cf']<=0];inn('C tiền dương',u);inn('C tiền âm',v);print('  ',ky(u,v))
