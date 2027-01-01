import sys; AV_=list(sys.argv); t=open('cm/src/rend.py').read().replace("cm/","ch/").replace('32643','32642').replace("sys.path[:0]=['jl/src','ls/src']","sys.path[:0]=['ch/src','jl/src','cm/src']").replace("S=json.load(open('ch/data/sites.json'))","S=[]").replace("FG_=gpd.read_file('ch/data/forest.gpkg').geometry.union_all()","FG_=None")
t=t.replace("T25=from_origin(B[0],B[3],2.5,2.5)","T25=from_origin(B[0],B[3],5,5)").replace("_aut_sr.npy","_sr.npy"); exec(t); sys.argv=AV_
WN['ch']=(710000,3587000,738000,3616000)

NM.update({1:'Shisham forest',2:'Kikar and shisham wood',3:'Lai, tamarisk thicket',5:'Kana and kahi, tall grass',6:'Dub, short grazing lawn',7:'Dib and nar, reed marsh',8:'Obhan, riverside poplar',10:'Bare sand for nests',12:'River and dhand',13:'Farm plots that stay'})
GC.update({1:'#4f6545',2:'#6d8254',3:'#8f8a68',5:'#c5b981',6:'#d9d0a4',7:'#8aa57c',8:'#66805a',10:'#efe7d6',12:'#4d86a0',13:'#d3c9a6'})
TR[3]=[(210,(1.1,2.3),['#6f7350','#80805a','#8d7f66','#5f6b48']),(8,(2.2,3.6),['#56713f'])]; TR[8]=[(150,(2.6,5.2),['#4a7350','#5c8560','#3c6546','#7a9a6e'])]; TR[10]=[(1.5,(.7,1.3),['#9a9a72'])]; TR[5]=[(.9,(2.8,4.8),['#4f7044','#5d7c48']),(430,(.6,1.3),['#b0a266','#c2b376','#a29a5e','#d2c78d','#929b62'])]; TR[13]=[(1.2,(2.4,4.),['#4f6b3c','#5b7545'])]

NM.update({1:'Shisham forest',2:'Kikar and shisham wood',4:'Hill scrub: sanatha, khar, ber',7:'Dib and nar, reed marsh',9:'Bare rock and scree',12:'River and lake',13:'New-land farms that stay',14:'Phulai and wild olive wood'})
GC.update({4:'#b9ab86',9:'#cbb9a2',14:'#8b9166'})
TR[4]=[(120,(.9,1.9),['#7c8256','#8b8c60','#6b7448']),(6,(1.8,3.),['#55693f'])]; TR[9]=[(6,(.7,1.3),['#8d8a66'])]; TR[14]=[(150,(1.6,3.2),['#4f6440','#5d7149','#435838','#6e7d52'])]
