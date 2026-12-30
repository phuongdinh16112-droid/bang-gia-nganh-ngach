exec(open('cuoi2.py').read().split("print('không sập")[0])
def bv(mode,W=10,X=-.12,b=.015,n=10,HD=15,LQ=5,tot=.2,extra=0):
    out=[];info=[]
    for i in ev(W,X,b):
        k=[j for j in np.where(lq[:,i]>=LQ)[0] if C[j,i-20]==C[j,i-20] and not bad(S[j],D[i])]; k.sort(key=lambda j:C[j,i]/C[j,i-20]); k=k[:n+extra]; pk=[]
        for j in k:
            if len(pk)==n: break
            o=O[j,i+1]
            if not o>0 or V[j,i+1]==0: continue
            g=o/C[j,i]-1; lock=H[j,i+1]==L[j,i+1]
            if lock and g>0: continue                         # trần trắng: không mua được
            if mode=='mo_san' and abs(g)>=.065: continue       # mở cửa ở trần/sàn thì bỏ
            if mode=='mo_san_only' and g<=-.065: continue
            pk.append(j)
        rs=[]
        for j in pk:
            x={};p=b0=O[j,i+1];e=min(i+1+HD,N-1)
            for t in range(i+1,e+1): x[D[t]]=C[j,t]/p-1;p=C[j,t]
            t=e
            while t+1<N and (V[j,t]==0 or (H[j,t]==L[j,t] and C[j,t]<C[j,t-1])): t+=1;x[D[t]]=C[j,t]/p-1;p=C[j,t]
            out.append(dict(b=D[i],s=S[j],w=tot/n,liq=float(lq[j,i]),d0=D[i+1],e=D[t],x=x)); rs.append(p/b0-1)
        info.append((D[i][2:7],len(pk),round(float(np.mean(rs))*100-1.5,1)))
    return out,info
print('không sập           ',f(run('QFnopre',LN+CQ,1,'them'))); print('chuẩn cũ            ',f(run('QFnopre',LN+CQ+cst(O_),1,'them')))
for lb,a in {'mua cả sàn trắng':dict(mode='x'),'bỏ mã mở cửa trần/sàn':dict(mode='mo_san'),'như trên + 5 dự phòng':dict(mode='mo_san',extra=5),'chỉ bỏ mở cửa sàn':dict(mode='mo_san_only')}.items():
    q,inf=bv(**a); print(f'{lb:22s}',f(run('QFnopre',LN+CQ+cst(q),1,'them')),inf)
