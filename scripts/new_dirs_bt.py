import pickle,statistics as S,collections,math
VD,VC,ST=pickle.load(open('px.pkl','rb')); I={d:i for i,d in enumerate(VD)}; N=len(VD)
R=pickle.load(open('rows.pkl','rb'))
FB,FS=0.0015,0.0025
print("=== 1) MUA NGAY NGÀY GDKHQ (cổ tức tiền >=5%), giữ N phiên")
for H in (3,5,10,20):
    out=collections.defaultdict(list)
    for e in R:
        if e['dy']<5 or e['liq']<0.5 or e['s'] not in ST or e['ex'] not in I: continue
        i=I[e['ex']]; c=ST[e['s']][0]
        if i+H>=N or not c[i]: continue
        r=(c[i+H]/c[i])*(1-FB)*(1-FS)-1; v=VC[i+H]/VC[i]-1
        out['all'].append((r,v)); out[e['ex'][:4]].append((r,v))
    a=out['all']; print(f" giữ {H:2}: {S.mean(x[0] for x in a)*100:+.2f}%/lệnh, hơn VNI {S.mean(x[0]-x[1] for x in a)*100:+.2f}%, thắng {sum(x[0]>0 for x in a)/len(a)*100:.0f}% n{len(a)} | "+' '.join(f"{y[2:]}:{S.mean(x[0]-x[1] for x in out[y])*100:+.1f}" for y in sorted(out) if y!='all' and len(out[y])>10))
print("=== 2) MÙA VỤ: VN-Index theo tháng (TB lợi nhuận tháng, % năm tăng) 2010-2026")
m=collections.defaultdict(list); last={}
for i,d in enumerate(VD):
    last[d[:7]]=VC[i]
ks=sorted(last)
for a,b in zip(ks,ks[1:]): m[b[5:]].append(last[b]/last[a]-1)
print(' '+' '.join(f"T{k}:{S.mean(v)*100:+.1f}%/{sum(x>0 for x in v)*100//len(v)}%" for k,v in sorted(m.items())))
TET=['2016-02-08','2017-01-28','2018-02-16','2019-02-05','2020-01-25','2021-02-12','2022-02-01','2023-01-22','2024-02-10','2025-01-29','2026-02-17']
pre=[];post=[]
for t in TET:
    j=next(i for i,d in enumerate(VD) if d>=t)  # phiên đầu sau Tết
    pre.append(VC[j-1]/VC[j-11]-1); post.append(VC[j+9]/VC[j-1]-1)
print(f" 10 phiên trước Tết: TB {S.mean(pre)*100:+.1f}%, tăng {sum(x>0 for x in pre)}/{len(pre)} năm | 10 phiên sau Tết: TB {S.mean(post)*100:+.1f}%, tăng {sum(x>0 for x in post)}/{len(post)}")
print("=== 3) DANH MỤC PHÒNG THỦ XOAY THÁNG (mã thanh khoản >= 5 tỷ)")
def run(kind,n=10,start='2016-01-04',flt=False):
    s0=I[next(d for d in VD if d>=start)]; eq=1; pk=1; dd=0; hold=[]; yr={}; v0=VC[s0]
    reb=[i for i in range(s0,N) if i==s0 or VD[i][:7]!=VD[i-1][:7]]
    for k,i in enumerate(reb):
        j=reb[k+1] if k+1<len(reb) else N-1
        # chọn mã tại phiên i (dùng dữ liệu tới i)
        ok = (not flt) or VC[i]>sum(VC[i-199:i+1])/200
        cand=[]
        if ok:
            for s,(c,v) in ST.items():
                if c[i] is None or c[i-250] is None: continue
                if sum(v[i-20:i])/20/1e9<5: continue
                rets=[c[t]/c[t-1]-1 for t in range(i-119,i+1)]
                vol=S.pstdev(rets); mom=c[i-21]/c[i-250]-1
                cand.append((s,vol,mom))
            if kind=='lowvol': cand.sort(key=lambda x:x[1])
            elif kind=='mom': cand.sort(key=lambda x:-x[2])
            else:
                rv={x[0]:r for r,x in enumerate(sorted(cand,key=lambda x:x[1]))}; rm={x[0]:r for r,x in enumerate(sorted(cand,key=lambda x:-x[2]))}
                cand.sort(key=lambda x:rv[x[0]]+rm[x[0]])
        pick=[x[0] for x in cand[:n]]
        turn=len(set(pick)^set(hold))/max(1,2*n); hold=pick
        for t in range(i+1,j+1):
            r=S.mean([ST[s][0][t]/ST[s][0][t-1]-1 for s in hold]) if hold else 0
            if t==i+1: r-=turn*(FB+FS)*2
            eq*=1+r; pk=max(pk,eq); dd=min(dd,eq/pk-1); yr[VD[t][:4]]=(eq,VC[t]/v0)
    n_=(N-s0)/250; p=(1,1); ys=[]
    for y,(e,v) in yr.items(): ys.append(f"{y[2:]}:{(e/p[0]-1)*100:+.0f}/{(v/p[1]-1)*100:+.0f}"); p=(e,v)
    vdd=0;pk=0
    for t in range(s0,N): pk=max(pk,VC[t]); vdd=min(vdd,VC[t]/pk-1)
    print(f" {kind:7} top{n} {'lọc VNI>MA200' if flt else '':13} từ {start[:4]}: {(eq**(1/n_)-1)*100:+.1f}%/năm sụt {dd*100:.0f}% | VNI {((VC[-1]/v0)**(1/n_)-1)*100:+.1f}%/năm sụt {vdd*100:.0f}% | {' '.join(ys)}")
for k in ('lowvol','mom','both'):
    for f in (False,True): run(k,flt=f)
