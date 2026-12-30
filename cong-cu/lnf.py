import json,os,numpy as np
from lnq import P,q
def ld(s,k,y,t):
    try: return json.load(open(f'lnq/{s}_{y}{k}_{t}.json')) or []
    except Exception: return []
def row(R,*ks):
    for r in R:
        if all(k.lower() in r['Name'].lower() for k in ks):
            v=[(x['Value'] or 0)/1e9 for x in r['Values']]
            if any(v): return v,[x['Period'] for x in r['Values']]
    return None,None
F={}
for p in P:
    s=p['s'];k,y=q(p['b']);t=f'Q{k} {y}';t0=f'Q{k} {y-1}'
    B=ld(s,k,y,1);I=ld(s,k,y,2);X=ld(s,k,y,4); f={}
    def at(v,pp,z): return v[pp.index(z)] if v and z in pp else None
    v,pp=row(B,'Vốn đầu tư của chủ'); 
    if not v: v,pp=row(B,'Vốn điều lệ')
    a,b=at(v,pp,t),at(v,pp,t0); f['cp']=(a/b-1)*100 if a and b else None
    v,pp=row(X,'thuần từ hoạt động kinh doanh'); f['cfo']=at(v,pp,t); f['cfo4']=sum(v[-4:]) if v and pp[-1]==t and len(v)>=4 else None
    n,np_=row(I,'cổ đông của công ty mẹ'); f['ni']=at(n,np_,t); f['ni0']=at(n,np_,t0)
    pbt,pq=row(I,'lợi nhuận kế toán trước thuế'); of,oq=row(I,'14.','Lợi nhuận khác'); tc,tq=row(I,'Doanh thu hoạt động tài chính')
    b1=at(pbt,pq,t); f['mot']=((at(of,oq,t) or 0)+(at(tc,tq,t) or 0))/b1*100 if b1 and b1>0 else None
    gp,gq=row(I,'Lợi nhuận gộp'); a,b=at(gp,gq,t),at(gp,gq,t0); f['gp']=(a/b-1)*100 if a and b and b>0 else None
    e,eq=row(B,'I. Vốn chủ sở hữu'); no,nq=row(B,'A. Nợ phải trả'); a,b=at(no,nq,t),at(e,eq,t); f['de']=a/b if a and b and b>0 else None
    inv,iq=row(B,'IV. Tổng hàng tồn kho'); pt,ptq=row(B,'III. Các khoản phải thu ngắn')
    f['r']=(np.prod([1+x for x in p['x'].values()])-1)*100; f['b']=p['b'];f['s']=s;f['liq']=p['liq']; F[(p['b'],s)]=f
if __name__=='__main__':
    A=list(F.values()); print({k:sum(f[k] is not None for f in A) for k in A[0]},len(A))
    def sh(n,k,c):
        print('##',n)
        for lab,fn in c:
            o=[]
            for a,b in (('2016','2022'),('2022','2027')):
                x=[f['r'] for f in A if a<=f['b']<b and f[k] is not None and fn(f[k])]
                o.append(f'{len(x):3d} tb {np.mean(x) if x else 0:6.1f} giua {np.median(x) if x else 0:6.1f} lo {sum(z<-8 for z in x)}')
            print(f'  {lab:12s}',' | '.join(o))
    sh('vốn cổ phần tăng 1 năm %','cp',[('<=2',lambda v:v<=2),('2-20',lambda v:2<v<=20),('>20',lambda v:v>20)])
    sh('dòng tiền KD 4 quý','cfo4',[('âm',lambda v:v<0),('dương',lambda v:v>=0)])
    sh('dòng tiền KD quý','cfo',[('âm',lambda v:v<0),('dương',lambda v:v>=0)])
    sh('lãi 1 lần+tài chính/LNTT %','mot',[('<20',lambda v:v<20),('20-60',lambda v:20<=v<60),('>=60',lambda v:v>=60)])
    sh('lãi gộp tăng %','gp',[('<=20',lambda v:v<=20),('20-60',lambda v:20<v<=60),('>60',lambda v:v>60)])
    sh('nợ/vốn','de',[('<0.7',lambda v:v<.7),('0.7-2',lambda v:.7<=v<2),('>=2',lambda v:v>=2)])
