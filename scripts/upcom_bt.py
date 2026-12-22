import json,pickle,statistics as S,collections
FL=json.load(open('floor.json')); VD,VC,ST=pickle.load(open('px.pkl','rb')); I={d:i for i,d in enumerate(VD)}
R=pickle.load(open('rows.pkl','rb')); FB,FS=0.0015,0.0025
ma=lambda a,i,n: sum(a[i-n+1:i+1])/n
hist=collections.defaultdict(list)
for e in sorted(R,key=lambda e:e['ex']): hist[e['s']].append(e['ex'])
X=[]
for e in R:
    if e['dy']<5 or e['s'] not in ST or e['ex'] not in I or e['ex']<'2016': continue
    if e['ex']>='2022' and e.get('lag') is None: continue
    if FL.get(e['s'])!='UPCOM' or e['liq']>=0.5: continue
    i=I[e['ex']]; c,v=ST[e['s']]; b=i-(10 if e['dy']>=8 else 7)
    if b<60 or not c[b] or not c[i-3]: continue
    r=(c[i-3]/c[b]*(1-FB)*(1-FS)-1)*100
    zero=sum(1 for k in range(b-20,b) if v[k]==0)          # số phiên không khớp
    prev=sum(1 for d in hist[e['s']] if d<e['ex'] and d>=str(int(e['ex'][:4])-3))
    X.append(dict(r=r,y=e['ex'][:4],dy=e['dy'],liq=e['liq'],zero=zero,prev=prev,
        tr=c[b]>ma(c,b,50), pre=c[b]/c[b-20]-1, vol=S.pstdev([c[k]/c[k-1]-1 for k in range(b-19,b+1)])))
def show(nm,g):
    if len(g)<15: print(f" {nm:40} n{len(g)} (ít)"); return
    v=sorted(x['r'] for x in g)
    print(f" {nm:40} TB {S.mean(v):+.2f}% giữa {S.median(v):+.2f}% thắng {sum(x>0 for x in v)*100//len(v)}% lỗ>10%: {sum(x<-10 for x in v)*100/len(v):.0f}% tệ nhất {v[0]:.0f}% n{len(v)}")
show('UPCoM < 0,5 tỷ (tất cả)',X)
for lo,hi in ((0,.05),(.05,.2),(.2,.5)): show(f'thanh khoản {lo}–{hi} tỷ',[x for x in X if lo<=x['liq']<hi])
show('cổ tức 5–8%',[x for x in X if x['dy']<8]); show('cổ tức ≥ 8%',[x for x in X if x['dy']>=8]); show('cổ tức ≥ 12%',[x for x in X if x['dy']>=12])
show('không phiên nào trắng thanh khoản (20p)',[x for x in X if x['zero']==0]); show('có ≥ 5 phiên không khớp',[x for x in X if x['zero']>=5])
show('đã trả cổ tức ≥ 2 lần/3 năm',[x for x in X if x['prev']>=2]); show('trả lần đầu / thưa',[x for x in X if x['prev']<2])
show('đang xu hướng tăng',[x for x in X if x['tr']]); show('không xu hướng tăng',[x for x in X if not x['tr']])
show('chưa chạy (20p trước < +3%)',[x for x in X if x['pre']<.03]); show('đã chạy > 10%',[x for x in X if x['pre']>.1])
show('ít biến động (độ lắc < 2%)',[x for x in X if x['vol']<.02]); show('biến động mạnh',[x for x in X if x['vol']>=.03])
print('Kết hợp:')
A=lambda x: x['zero']==0 and x['prev']>=2
show('khớp đều + trả đều',[x for x in X if A(x)])
show('khớp đều + trả đều + cổ tức ≥ 8%',[x for x in X if A(x) and x['dy']>=8])
show('khớp đều + trả đều + chưa chạy',[x for x in X if A(x) and x['pre']<.03])
show('khớp đều + trả đều + ít biến động',[x for x in X if A(x) and x['vol']<.02])
show('khớp đều + ≥0,05 tỷ + cổ tức ≥ 8%',[x for x in X if x['zero']==0 and x['liq']>=.05 and x['dy']>=8])
pickle.dump(X,open('upc.pkl','wb'))
