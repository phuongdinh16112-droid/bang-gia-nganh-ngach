import pickle,statistics as S,collections
VD,VC,ST=pickle.load(open('px.pkl','rb')); I={d:i for i,d in enumerate(VD)}; N=len(VD)
R=pickle.load(open('rows.pkl','rb'))
FB,FS=0.0015,0.0025
ma=lambda a,i,n: sum(a[i-n+1:i+1])/n
X=[]
for e in R:
    if e['s'] not in ST or e['ex'] not in I or e['liq']<0.5: continue
    i=I[e['ex']]; c=ST[e['s']][0]
    if i<60 or i+21>=N or not c[i] or not c[i-20]: continue
    f=dict(y=e['ex'][:4], dy=e['dy'],
        kind=('tiền' if e.get('lag') is not None else ('cổ phiếu?' if e['ex']>='2022' else 'chưa rõ')),
        pre=c[i-1]/c[i-20]-1, tr=c[i]>ma(c,i,50) and ma(c,i,20)>ma(c,i,50), vu=VC[i]>ma(VC,i,50),
        d1=c[i+1]/c[i]-1)
    for H in (10,20):
        f[H]=c[i+H]/c[i]*(1-FB)*(1-FS)-1; f['v%d'%H]=VC[i+H]/VC[i]-1
    # mua phiên sau GDKHQ nếu phiên GDKHQ đã tăng
    f['ex_up']=c[i]/c[i-1]>1.0
    X.append(f)
def show(nm,g,H=20):
    if len(g)<40: return
    r=[x[H] for x in g]; ex=[x[H]-x['v%d'%H] for x in g]
    yrs=collections.defaultdict(list)
    for x in g: yrs[x['y']].append(x[H]-x['v%d'%H])
    pos=sum(S.mean(v)>0 for v in yrs.values() if len(v)>=5); tot=sum(1 for v in yrs.values() if len(v)>=5)
    print(f" {nm:42} {S.mean(r)*100:+.2f}%  hơn VNI {S.mean(ex)*100:+.2f}%  thắng {sum(v>0 for v in r)/len(r)*100:.0f}%  năm tốt {pos}/{tot}  n{len(g)}")
print(f"Mua giá đóng cửa phiên GDKHQ, giữ 20 phiên (đã trừ phí)")
show('Tất cả',X)
for k in ('tiền','cổ phiếu?','chưa rõ'): show('Loại: '+k,[x for x in X if x['kind']==k])
for lo,hi in ((0,3),(3,5),(5,8),(8,99)): show(f'Cổ tức {lo}–{hi}%',[x for x in X if lo<=x['dy']<hi])
show('Mã đang xu hướng tăng',[x for x in X if x['tr']]); show('Mã không xu hướng tăng',[x for x in X if not x['tr']])
for lo,hi in ((-1,-.05),(-.05,0),(0,.05),(.05,.15),(.15,9)): show(f'20 phiên trước GDKHQ chạy {lo*100:g}..{hi*100:g}%',[x for x in X if lo<=x['pre']<hi])
show('VNI trên MA50',[x for x in X if x['vu']]); show('VNI dưới MA50',[x for x in X if not x['vu']])
show('Phiên GDKHQ tăng giá',[x for x in X if x['ex_up']]); show('Phiên GDKHQ giảm/đứng',[x for x in X if not x['ex_up']])
print('Kết hợp:')
show('Xu hướng tăng + VNI khỏe',[x for x in X if x['tr'] and x['vu']])
show('Xu hướng tăng + VNI khỏe + GDKHQ tăng',[x for x in X if x['tr'] and x['vu'] and x['ex_up']])
show('Xu hướng tăng + đã chạy >15% trước',[x for x in X if x['tr'] and x['pre']>.15])
show('Cổ phiếu? + xu hướng tăng',[x for x in X if x['kind']=='cổ phiếu?' and x['tr']])
show('Xu hướng tăng + VNI khỏe (giữ 10)',[x for x in X if x['tr'] and x['vu']],10)
