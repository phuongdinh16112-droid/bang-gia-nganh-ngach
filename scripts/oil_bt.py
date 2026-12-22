import json,csv,statistics as st
B=[(r['Date'],float(r['Price'])) for r in csv.DictReader(open('cmd/brent-daily.csv')) if r['Price']]
BK=[d for d,p in B]; BP=dict(B)
VN=json.load(open('vni.json')); VK=[d for d,c in VN]; VC=dict(VN)
G=json.load(open('/home/user/bang-gia-nganh-ngach/data/base.json'))['groups']
import bisect
def last(keys,dic,d): i=bisect.bisect_right(keys,d)-1; return dic[keys[i]] if i>=0 else None
def ago(keys,d,k): i=bisect.bisect_right(keys,d)-1; return keys[max(0,i-k)]
for g in ['Dầu khí thượng nguồn','Vận tải biển','Dịch vụ hàng không','Cao su tự nhiên','Phân bón & hóa chất']:
    O={}
    for s in G[g]:
        try: O[s]={r[0]:r[4] for r in json.load(open(f'ohlc/{s}.json'))}
        except: pass
    OK={s:sorted(v) for s,v in O.items()}
    up=[];dn=[]
    # mỗi tháng: Brent 20 phiên tăng/giảm -> lợi nhuận nhóm vượt VNI 20 phiên kế tiếp
    for i in range(60,len(VK)-20,20):
        d=VK[i]; d2=VK[i+20]
        if d<'2016-01-01': continue
        b0=last(BK,BP,ago(BK,d,20)); b1=last(BK,BP,d)
        rs=[]
        for s in O:
            a=last(OK[s],O[s],d); c=last(OK[s],O[s],d2)
            if a and c: rs.append(c/a-1)
        if not rs: continue
        ex=st.mean(rs)-(VC[d2]/VC[d]-1)
        (up if b1/b0-1>0.05 else dn if b1/b0-1<-0.05 else []).append(ex)
    print(f"{g:24s} | Brent tăng >5%/tháng: {len(up)} lần, nhóm vượt VNI tháng sau {st.mean(up)*100:+.1f}% thắng {sum(x>0 for x in up)/len(up)*100:.0f}% | Brent giảm >5%: {len(dn)} lần, {st.mean(dn)*100:+.1f}% thắng {sum(x>0 for x in dn)/len(dn)*100:.0f}%")
