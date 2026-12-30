import json,os,statistics as st,bisect,datetime as dt
V=[z[0] for z in json.load(open('gtk533/VNM.json'))];IV={d:i for i,d in enumerate(V)}
A={};S=[f[:-5] for f in os.listdir('gtk533') if os.path.exists('fin/'+f)]
for s in S:
    P=json.load(open(f'gtk533/{s}.json'))
    if len(P)>150:A[s]=P
ro={}   # rổ: lãi 60 phiên trung bình theo ngày mua, mã khớp từ 2 tỷ
for s,P in A.items():
    v=[z[2]*z[3]/1e9 for z in P]
    for i in range(20,len(P)-60,1):
        if v[i]>=2 and IV.get(P[i][0],1)%3==0 and P[i][1]:ro.setdefault(IV[P[i][0]],[]).append(P[i+60][1]/P[i][1]-1)
M={k:st.mean(x) for k,x in ro.items() if len(x)>=20}
def nen(d):
    k=IV.get(d);return None if k is None else M.get(k-k%3)
lui=lambda y,k,n:(lambda z:f'Q{z%4+1} {z//4}')(y*4+k-1-n);E=[]
for s,P in A.items():
    n=json.load(open(f'fin/{s}.json'))['ni'];D=[z[0] for z in P];v=[z[2]*z[3]/1e9 for z in P]
    for y in range(2015,2027):
        for k in(1,2,3,4):
            a,c=n.get(lui(y,k,0)),n.get(lui(y,k,4))
            if a is None or c is None or c<=0 or a/c<=1.5:continue
            q=dt.date(y,3*k,31 if k in(1,4) else 30);i0=bisect.bisect_left(D,(q+dt.timedelta(32)).isoformat());i1=bisect.bisect_left(D,(q+dt.timedelta(122)).isoformat())
            for i in range(max(i0,61),min(i1,len(P)-101)):
                if P[i-60][1] and P[i][1]/P[i-60][1]>=1.5 and st.median(v[i-19:i+1])>=2:
                    o=dict(s=s,d=D[i]);f=lambda j:((P[j+60][1]/P[j][1]-1)*100-.5,None if nen(D[j]) is None else (P[j+60][1]/P[j][1]-1-nen(D[j]))*100-.5)
                    o['A']=f(i+1)
                    for t in(10,18):
                        j=next((j for j in range(i+1,i+41) if P[j][1]<=P[i][1]*(1-t/100)),None);o[f'B{t}']=f(j) if j and j+60<len(P) else None
                    E.append(o);break
print(len(E))
for nm,a,b in(('2016–21','2016','2022'),('từ 2022','2022','2027')):
    X=[e for e in E if a<=e['d']<b]
    for k in('A','B10','B18'):
        z=[e[k] for e in X if e[k]];r=[u[0] for u in z];h=[u[1] for u in z if u[1] is not None]
        print(nm,k,f"{len(z)}/{len(X)} lần ({100*len(z)/len(X):.0f}%) | TB {st.mean(r):+.1f} giữa {st.median(r):+.1f} lỗ≥10: {100*sum(u<=-10 for u in r)/len(r):.0f}% | hơn rổ {st.mean(h):+.1f} giữa {st.median(h):+.1f}")
    z=[(e['A'][0]) for e in X if e['B18']];w=[e['A'][0] for e in X if not e['B10']];print('   mua đuổi khi sau đó CÓ hồi 18%:',round(st.mean(z),1),'| khi KHÔNG hồi 10%:',round(st.mean(w),1),len(w))
