import pickle,json,statistics as S,collections,bisect
FL=json.load(open('floor.json')); R=pickle.load(open('rows.pkl','rb')); FB,FS=0.0015,0.0025
O={}
def oh(s):
    if s not in O:
        try: O[s]=sorted(json.load(open(f'ohlc/{s}.json')))
        except Exception: O[s]=[]
    return O[s]
G=collections.defaultdict(list); N=collections.Counter()
for e in R:
    if e['dy']<5 or e['ex']<'2016' or (e['ex']>='2022' and e.get('lag') is None): continue
    q=oh(e['s']); ds=[r[0] for r in q]; i=bisect.bisect_left(ds,e['ex'])
    if i>=len(ds) or ds[i]!=e['ex'] or i<20: continue
    hi=10 if e['dy']>=8 else 7; a,sx=i-hi,i-3
    fl=FL.get(e['s'],'?'); lq='≥0.5' if e['liq']>=0.5 else '<0.5'
    for t in range(a+2,sx):            # các phiên đang có hàng (đã về sau T+2), trước ngày bán chính
        pc=q[t-1][4]; o,h,l,c=q[t][1:5]
        if not (pc and l and c): continue
        for k in (0.02,0.03,0.05):
            N[(fl,lq,k)]+=1
            lim=pc*(1-k)
            if l<=lim:
                got=min(lim,o) if o>0 else lim
                G[(fl,lq,k)].append(c/got*(1-FB)*(1-FS)-1)
print('Đặt mua thấp hơn tham chiếu k%, khớp thì bán ATC số cổ đã có (lượng giữ không đổi)')
for fl in ('HOSE','HNX','UPCOM'):
    for lq in ('≥0.5','<0.5'):
        for k in (0.02,0.03,0.05):
            v=G[(fl,lq,k)]
            if len(v)<15: continue
            w=sorted(v)
            print(f" {fl:5} {lq:5} đặt −{int(k*100)}%: khớp {len(v)*100/N[(fl,lq,k)]:4.1f}% số phiên | lãi TB/lần {S.mean(v)*100:+.2f}%  thắng {sum(x>0 for x in v)*100//len(v)}%  lần tệ nhất {w[0]*100:+.1f}%  n{len(v)}")
