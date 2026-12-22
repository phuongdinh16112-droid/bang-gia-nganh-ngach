import pickle,json,statistics as S,collections,bisect
FL=json.load(open('floor.json')); R=pickle.load(open('rows.pkl','rb')); FB,FS=0.0015,0.0025
O={}
def oh(s):
    if s not in O:
        try: O[s]=json.load(open(f'ohlc/{s}.json'))
        except Exception: O[s]=[]
        O[s].sort()
    return O[s]
G=collections.defaultdict(list)
for e in R:
    if e['dy']<5 or e['ex']<'2016' or (e['ex']>='2022' and e.get('lag') is None): continue
    q=oh(e['s']); ds=[r[0] for r in q]; i=bisect.bisect_left(ds,e['ex'])
    if i>=len(ds) or ds[i]!=e['ex'] or i<20: continue
    hi,lo=(10,7) if e['dy']>=8 else (7,5)   # mua từ phiên ex-hi tới ex-lo (đã có lịch)
    a,b,sx=i-hi,i-lo,i-3
    if q[sx][4]<=0 or q[a][4]<=0: continue
    fl=FL.get(e['s'],'?'); lq='≥0.5' if e['liq']>=0.5 else '<0.5'
    base=q[sx][4]/q[a][4]*(1-FB)*(1-FS)-1
    G[(fl,lq,'0 mua đóng cửa phiên đầu')].append(base)
    for k in (0.02,0.04,0.06):
        got=None
        for t in range(a,b+1):
            lim=q[t-1][4]*(1-k)
            if q[t][3]>0 and q[t][3]<=lim: got=min(lim,q[t][1]) if q[t][1]>0 else lim; break
        r=q[sx][4]/(got or q[b][4])*(1-FB)*(1-FS)-1
        G[(fl,lq,f'đặt mua thấp hơn tham chiếu {int(k*100)}% (không khớp: mua cuối cửa sổ)')].append(r)
        G[(fl,lq,f'   tỷ lệ khớp {int(k*100)}%')].append(1 if got else 0)
for fl in ('HOSE','HNX','UPCOM'):
    for lq in ('≥0.5','<0.5'):
        print(f'== {fl} thanh khoản {lq} tỷ')
        for k,v in sorted(G.items()):
            if k[0]==fl and k[1]==lq and len(v)>=15:
                if 'tỷ lệ' in k[2]: print(f"   {k[2]}: {S.mean(v)*100:.0f}%")
                else:
                    w=sorted(v); print(f"  {k[2]:62} TB {S.mean(v)*100:+.2f}% giữa {S.median(v)*100:+.2f}% thắng {sum(x>0 for x in v)*100//len(v)}% lỗ>10% {sum(x<-.1 for x in v)*100/len(v):.0f}% n{len(v)}")
