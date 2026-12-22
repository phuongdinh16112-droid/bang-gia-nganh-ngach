# Backtest mọi trường hợp lướt cổ tức (chạy tay trong thư mục có cache/ và rows.pkl của div_bt.py)
import pickle,json,bisect,statistics as S
r=pickle.load(open('rows.pkl','rb'))
V=json.load(open('cache/VNINDEX.json')); VD=[d for d,c in V]; VC=[c for d,c in V]
def reg(d):
    i=bisect.bisect_left(VD,d); x=VC[i]/VC[i-60]
    return 'lên' if x>1.05 else 'xuống' if x<0.95 else 'ngang'
r=[x for x in r if x['ex']>='2016' and x['dy']>=5]
for x in r: x['mk']=reg(x['ex'])
def st(g,k):
    v=[x['R'][k] for x in g if k in x['R']]
    if len(v)<15: return '   —   '
    e=[x['R'][k]-x['B'][k] for x in g if k in x['R'] and x['B'].get(k) is not None]
    return f"{S.mean(v):+5.1f}% {sum(a>0 for a in v)/len(v)*100:3.0f}% {S.mean(e):+4.1f} n{len(v)}"
def W(dy): return 10 if dy>=8 else 5
print('Ô = lãi TB/lệnh | tỉ lệ thắng | hơn VNI | số lệnh.  E=mua trước GDKHQ bao nhiêu phiên; X: -1 bán ATC trước GDKHQ, 0 giữ qua (nhận cổ tức, trừ thuế), 5 = giữ thêm 5 phiên sau')
print('\n[1] Mức cổ tức × thời điểm mua × cách bán (mọi sự kiện)')
for a,b in ((5,8),(8,10),(10,99)):
    g=[x for x in r if a<=x['dy']<b]
    for E in (20,15,10,7,5,3):
        print(f'{a}-{b}% E{E:<2}', ' | '.join(f'X{X}: '+st(g,f'{E},{X}') for X in (-1,0,5)))
print('\n[2] Chỉ khi đã có lịch công bố (thực tế làm được): mua ngay khi đủ E phiên')
for a,b in ((5,8),(8,99)):
    g=[x for x in r if a<=x['dy']<b and x.get('lag') is not None]
    for E in (15,12,10,7,5,3):
        gg=[x for x in g if x['lag']>=E]
        print(f'{a}-{b}% E{E:<2}', ' | '.join(f'X{X}: '+st(gg,f'{E},{X}') for X in (-1,0)))
print('\n[3] Thị trường (VNI 60 phiên) – quy tắc trang: ≥8% E10, 5-8% E5, bán X-1')
for m in ('lên','ngang','xuống'):
    print(m.ljust(6),' | '.join(f"{a}-{b}%: "+st([x for x in r if x['mk']==m and a<=x['dy']<b],f"{W(a)},-1") for a,b in ((5,8),(8,99))))
print('\n[4] VNI trên/dưới MA50 lúc mua')
for v in (True,False):
    print('VNI>MA50' if v else 'VNI<MA50',' | '.join(f"{a}-{b}%: "+st([x for x in r if x['vu'].get(W(a))==v and a<=x['dy']<b],f"{W(a)},-1") for a,b in ((5,8),(8,99))))
print('\n[5] Thanh khoản (tỷ/phiên)')
for lo,hi in ((0,0.5),(0.5,2),(2,10),(10,1e9)):
    print(f'{lo}-{hi}'.ljust(10),' | '.join(f"{a}-{b}%: "+st([x for x in r if lo<=x['liq']<hi and a<=x['dy']<b],f"{W(a)},-1") for a,b in ((5,8),(8,99))))
print('\n[6] Giá đã chạy 20 phiên trước lúc mua')
for lo,hi,nm in ((-99,-5,'giảm >5%'),(-5,0,'giảm 0-5%'),(0,5,'tăng 0-5%'),(5,10,'tăng 5-10%'),(10,99,'tăng >10%')):
    print(nm.ljust(11),' | '.join(f"{a}-{b}%: "+st([x for x in r if lo<=x['run'][W(a)]<hi and a<=x['dy']<b],f"{W(a)},-1") for a,b in ((5,8),(8,99))))
print('\n[7] Xu hướng mã (trên MA50 lúc mua)')
for v in (True,False):
    print('trên MA50' if v else 'dưới MA50',' | '.join(f"{a}-{b}%: "+st([x for x in r if x['tr'][W(a)]==v and a<=x['dy']<b],f"{W(a)},-1") for a,b in ((5,8),(8,99))))
print('\n[8] Chia đều tay (số năm có chia trước đó)')
for lo,hi in ((0,1),(1,3),(3,99)):
    print(f'{lo}-{hi-1} năm'.ljust(9),' | '.join(f"{a}-{b}%: "+st([x for x in r if lo<=x['reg']<hi and a<=x['dy']<b],f"{W(a)},-1") for a,b in ((5,8),(8,99))))
print('\n[9] Theo năm')
for y in range(2016,2027):
    print(y,' | '.join(f"{a}-{b}%: "+st([x for x in r if x['ex'][:4]==str(y) and a<=x['dy']<b],f"{W(a)},-1") for a,b in ((5,8),(8,99))))

print('\n[10] So sánh quy tắc (chỉ sự kiện đã có lịch, mua ngay khi đủ điều kiện)')
real=[x for x in r if x.get('lag') is not None]
def run(name,pick):
    v=[];e=[]
    for x in real:
        k=pick(x)
        if k and k in x['R']: v.append(x['R'][k]); e.append(x['R'][k]-(x['B'].get(k) or 0))
    if v: print(name.ljust(52),f"{S.mean(v):+.2f}%/lệnh thắng {sum(a>0 for a in v)/len(v)*100:.0f}% hơnVNI {S.mean(e):+.2f} n{len(v)} tổng {sum(v):+.0f}%")
run('Cũ: 5-8% E5, ≥8% E7 (min), bán X-1', lambda x: f"{5 if x['dy']<8 else 7},-1" if x['lag']>=(5 if x['dy']<8 else 7) else None)
def best(x): 
    for E in (15,10,7):
        if x['lag']>=E: return E
def newk(x,flt):
    E=best(x)
    if not E or not flt(x): return None
    return f"{E},-1"
run('Mới A: mua sớm nhất có thể (≤15, ≥7 phiên), bán X-1', lambda x: newk(x,lambda x:True))
run('Mới B: A + bỏ khi thị trường xuống', lambda x: newk(x,lambda x:x['mk']!='xuống'))
run('Mới C: B + bỏ mã lần đầu chia', lambda x: newk(x,lambda x:x['mk']!='xuống' and x['reg']>=1))
run('Mới D: C + bỏ mã thanh khoản >10 tỷ', lambda x: newk(x,lambda x:x['mk']!='xuống' and x['reg']>=1 and x['liq']<10))
run('Mới D (chỉ thanh khoản ≥0,5 tỷ)', lambda x: newk(x,lambda x:x['mk']!='xuống' and x['reg']>=1 and 0.5<=x['liq']<10))
for y0,y1 in (('2016','2020'),('2021','2023'),('2024','2027')):
    rr=[x for x in real if y0<=x['ex'][:4]<=y1]
    v=[x['R'][newk(x,lambda x:x['mk']!='xuống' and x['reg']>=1 and 0.5<=x['liq']<10)] for x in rr if newk(x,lambda x:x['mk']!='xuống' and x['reg']>=1 and 0.5<=x['liq']<10)]
    if v: print('  D giai đoạn',y0,y1,f"{S.mean(v):+.2f}% thắng {sum(a>0 for a in v)/len(v)*100:.0f}% n{len(v)}")
