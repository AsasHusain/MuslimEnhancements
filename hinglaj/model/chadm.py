# flood numbers
import json
A=12.9; S=(53.1-36.9)/500
for i in(25,50,75):
    Q=.278*.6*i*A
    for w in(25,40):
        y=(Q/w*.045/S**.5)**.6; print(i,'mm/h',round(Q),'m3/s width',w,'depth',round(y,2),'speed',round(Q/w/y,1))
