import json,os
G=json.load(open('/home/user/bang-gia-nganh-ngach/data/base.json'))['groups']; G.pop('Danh mục theo dõi',None)
VN=dict((d,c) for d,c in json.load(open('vni.json')))
def mret(series):
    m={}
    for d,c in series: m.setdefault(d[:7],[c,c]); m[d[:7]][1]=c
    ks=sorted(m); return {k:m[k][1]/m[ks[i-1]][1]-1 for i,k in enumerate(ks) if i}
vm=mret(sorted(VN.items()))
GM={}
for g,ss in G.items():
    acc={}
    for s in ss:
        if not os.path.exists(f'ohlc/{s}.json'): continue
        q=[(r[0],r[4]) for r in json.load(open(f'ohlc/{s}.json'))]
        v=[r[4]*r[5] for r in json.load(open(f'ohlc/{s}.json'))]
        for k,r in mret(q).items(): acc.setdefault(k,[]).append(r)
    GM[g]={k:sum(v)/len(v)-vm.get(k,0) for k,v in acc.items() if len(v)>=2}
res=[]
for g,m in GM.items():
    for mo in range(1,13):
        tr=[m[f'{y}-{mo:02d}'] for y in range(2016,2022) if f'{y}-{mo:02d}' in m]
        te=[m[f'{y}-{mo:02d}'] for y in range(2022,2027) if f'{y}-{mo:02d}' in m]
        if len(tr)<5: continue
        res.append((g,mo,sum(x>0 for x in tr),len(tr),sum(tr)/len(tr)*100,sum(x>0 for x in te),len(te),sum(te)/max(1,len(te))*100))
res.sort(key=lambda r:(-r[2]/r[3],-r[4]))
print('Nhóm | tháng | 2016-21: số năm thắng VNI, TB vượt | 2022-26: thắng, TB vượt')
for r in res[:25]: print(f"{r[0]:26s} T{r[1]:<2d} | {r[2]}/{r[3]} {r[4]:+5.1f}% | {r[5]}/{r[6]} {r[7]:+5.1f}%")
sel=[r for r in res if r[2]/r[3]>=5/6 and r[4]>2]
import statistics
print('\nCác cặp mạnh 2016-21 (≥5/6 năm, TB>+2%):',len(sel),'→ 2022-26 TB vượt VNI', round(statistics.mean([r[7] for r in sel]),2) if sel else '-', '% , tỉ lệ năm thắng', round(sum(r[5] for r in sel)/max(1,sum(r[6] for r in sel))*100),'%')
allte=[r[7] for r in res]; print('Mọi cặp 2022-26 TB',round(statistics.mean(allte),2))
