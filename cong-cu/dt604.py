import sys,json,glob,os;sys.path.insert(0,'scripts')
import doc_truoc as d
F={}
for p in glob.glob('fin/*.json'):
    j=json.load(open(p));k=lambda x:{(int(a[3:]),int(a[1])):v for a,v in (j.get(x) or {}).items() if a[0]=='Q'}
    F[os.path.basename(p)[:-5]]=(k('ni'),k('rev'),None)
d.tu_earn(F,(2026,3));print(d.dong())
J=json.load(open('data/doc_truoc.json'))
for x in J['t']:print(x['s'],x['p'],'60p',x['r60'],'tk',x['tk'],'lãi',x['ni'],'4q',x['n4'],'dấu',x['dau'],x['g'],x['vao'])
print(J['bo'],J['hong'][:20])
