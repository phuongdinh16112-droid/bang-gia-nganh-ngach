# Backtest thử: hiệu ứng "làm đẹp sổ sách" cuối quý/cuối năm – kết quả: không có lợi thế, không đưa vào trang. Chạy tay trong thư mục có cache/.
import json,glob,os,collections,statistics as S,bisect
V=json.load(open('cache/VNINDEX.json')); VD=[d for d,c in V]; VC={d:c for d,c in V}
# phiên cuối mỗi quý
QE=[]
for i in range(len(VD)-1):
    if VD[i][5:7] in ('03','06','09','12') and VD[i+1][5:7]!=VD[i][5:7]: QE.append(i)
P={}
for f in glob.glob('cache/*.json'):
    s=os.path.basename(f)[:-5]
    if len(s)!=3: continue
    try: d=json.load(open(f))
    except Exception: continue
    if not isinstance(d,list) or len(d)<300 or not isinstance(d[0],list): continue
    P[s]={x[0]:(x[2],x[3]) for x in d if x[2]}
print('mã',len(P),'quý',len(QE))
FB,FS=0.0015,0.0025
res=collections.defaultdict(list)
for qi in QE:
    T=VD[qi]
    for s,p in P.items():
        for k in (5,10,15):
            for x in (0,2,5):
                a=VD[qi-k]; b=VD[qi+x] if qi+x<len(VD) else None
                if not b or a not in p or b not in p or T not in p: continue
                liq=S.mean([p[VD[j]][1] for j in range(qi-30,qi-10) if VD[j] in p] or [0])/1e9
                if liq<0.5: continue
                r=(p[b][0]/p[a][0])*(1-FB)*(1-FS)-1; vi=VC[b]/VC[a]-1
                bk='nhỏ' if liq<3 else 'vừa' if liq<20 else 'lớn'
                q='cuối năm' if T[5:7]=='12' else 'cuối quý'
                res[(k,x,bk,q)].append((r-vi)*100)
                res[(k,x,'tất cả',q)].append((r-vi)*100)
print('Ô = hơn VN-Index TB/lệnh (sau phí) | % lệnh hơn VNI | n')
for q in ('cuối quý','cuối năm'):
    print('\n==',q)
    for bk in ('tất cả','nhỏ','vừa','lớn'):
        print(bk.ljust(7),' | '.join(f"mua T-{k} bán T+{x}: {S.mean(v):+.2f}% {sum(a>0 for a in v)/len(v)*100:.0f}% n{len(v)}" for k in (5,10,15) for x in (0,2,5) if (v:=res[(k,x,bk,q)]) and x in (0,5)))
# đối chứng: cùng cửa sổ nhưng giữa quý (ngẫu nhiên) để xem có khác biệt không
print('\n== Hiệu ứng thuần = (cuối quý) − (cùng cửa sổ giữa quý, lùi 30 phiên), mã nhỏ/vừa/lớn')
def win(ix,k,x,bk_want):
    out=[]
    for qi in ix:
        a=VD[qi-k]; b=VD[qi+x] if qi+x<len(VD) else None
        if not b: continue
        for s,p in P.items():
            if a not in p or b not in p: continue
            liq=S.mean([p[VD[j]][1] for j in range(qi-30,qi-10) if VD[j] in p] or [0])/1e9
            if liq<0.5: continue
            bk='nhỏ' if liq<3 else 'vừa' if liq<20 else 'lớn'
            if bk_want and bk!=bk_want: continue
            out.append(((p[b][0]/p[a][0])*(1-FB)*(1-FS)-1-(VC[b]/VC[a]-1))*100)
    return out
for bk in ('nhỏ','vừa','lớn'):
    for k,x in ((15,0),(10,0),(5,0)):
        q=win(QE,k,x,bk); m=win([i-30 for i in QE],k,x,bk)
        print(bk,f'T-{k}→T+{x}: cuối quý {S.mean(q):+.2f}% · giữa quý {S.mean(m):+.2f}% · chênh {S.mean(q)-S.mean(m):+.2f}%')
