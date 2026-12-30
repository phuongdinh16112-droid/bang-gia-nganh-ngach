_q=open('cu9p.py').read().replace('class PL(list):','SLX=[{},0];SLN=[0];from nmy import MXN,NM,NP\nclass PL(list):',1)
_q=_q.replace("THEM=[True]","THEM=[True];HI=[1.]",1).replace("    return s\n","    a=\"(lo if wk else 1)*eq\";assert s.count(a)==1;s=s.replace(a,\"(lo if wk else HI[0])*eq\")\n    return s\n",1)
_q=_q.replace("    return s\n",open('td_va2_n.txt').read(),1)
exec(_q[:_q.index("if __name__=='__main__'")])
