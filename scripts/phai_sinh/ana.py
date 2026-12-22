import json,collections,sys
r=json.load(open(sys.argv[1])); T=[t for t in r['trades'] if 'pts' in t]; c=r['cfg']['cost']
S=collections.defaultdict(lambda: collections.defaultdict(list)); M=collections.defaultdict(lambda: collections.defaultdict(float))
P=lambda y:'20-22' if y<='2022' else ('23-24' if y<='2024' else '25-26')
for t in T:
    y=P(t['date'][:4]); S[t['k']][y].append((t['pts']-c)/(t['R']+c)); M[t['k']][y]+=t['pnl']/1e6
print('Khung | lợi thế TB/lệnh (R, chưa tính nhồi) · số lệnh · lãi triệu (gồm nhồi)')
for k in 'GOABPQHK':
    print(k,' | '.join(f"{y}: {(sum(S[k][y])/len(S[k][y]) if S[k][y] else 0):+.2f}R n{len(S[k][y])} {M[k][y]:+.0f}tr" for y in ['20-22','23-24','25-26']))
D=r['daily']
for a,b in [('2020-07','2022-12'),('2023-01','2026-12'),('2025-01','2026-12')]:
    s=[x for x in D if a<=x['date'][:7]<=b]; e0=s[0]['eq']-s[0]['d']; yrs=len(s)/250; pk=e0; dd=0
    for x in s: pk=max(pk,x['eq']); dd=min(dd,x['eq']/pk-1)
    print(a,b,'CAGR',round(((s[-1]['eq']/e0)**(1/yrs)-1)*100,1),'DD',round(dd*100,1))
