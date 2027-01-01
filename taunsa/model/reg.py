import sys; s=open('ls/src/reg.py').read().replace('ls/','ts/').replace('32643','32642')
import re; i=s.index("X0,X1,Y0,Y1="); j=s.index("R=60"); s=s[:i]+"X0,X1,Y0,Y1=600000,720000,3130000,3430000; "+s[j:]
s=re.sub(r"for t in\('42RXS'.*?\):","for t in('42RXU','42RXV','42RXT','42RWT','42RWU','42RWV','42RXS','42RWS'):",s); s=s.replace("R=60;","R=80;"); exec(s)
