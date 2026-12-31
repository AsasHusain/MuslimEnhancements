import sys; AV_=list(sys.argv); t=open('cm/src/rend.py').read().replace("cm/","ls/").replace("sys.path[:0]=['jl/src','ls/src']","sys.path[:0]=['ls/src','jl/src','cm/src']").replace("S=json.load(open('ls/data/sites.json'))","S=[]").replace("FG_=gpd.read_file('ls/data/forest.gpkg').geometry.union_all()","FG_=None")
t=t.replace("T25=from_origin(B[0],B[3],2.5,2.5)","T25=from_origin(B[0],B[3],5,5)").replace("_aut_sr.npy","_sr.npy"); exec(t); sys.argv=AV_
WN['ls']=(196000,3228000,240000,3268000)
NM.update({1:'Shisham and kikar forest',2:'Frash and jand woodland',3:'Jand and rohira savanna',4:'Phog on dunes',5:'Dune grassland',6:'Grass on clay flats',7:'Reed marsh',9:'Lana salt scrub',10:'Dahar, bare clay',11:'Tall wet grass',12:'Water'})
GC.update({1:'#4f6545',2:'#7a8a58',3:'#b3a56c',4:'#c7a873',5:'#d9bf8c',6:'#d8cda4',7:'#8fa27a',9:'#bdb48e',10:'#efe8d8',11:'#c2b468'})
TR[2]=[(120,(2.6,4.8),['#5a7a48','#6a8752','#4d6b40']),(40,(1.2,2),['#8b8c55','#7b8050'])]; TR[3]=[(15,(2.6,4.6),['#5a7543','#6a814e','#4d6839']),(22,(.9,1.6),['#8b8c55','#7b8050'])]
TR[4]=[(120,(.9,1.9),['#8a7a48','#7a7244','#97854f']),(1.2,(2.6,4.),['#5f7846'])]; TR[5]=[(150,(.5,1.),['#b89a5c','#c4a869','#a88f55']),(1.3,(2.4,4.2),['#617a47','#6f8650']),(6,(.9,1.5),['#8f8450'])]
TR[6]=[(30,(.6,1.),['#a9a06a','#b8ae7a']),(.6,(2.6,4.),['#5f7846'])]; TR[9]=[(90,(.7,1.4),['#8a8a62','#979670','#7b7d58'])]; TR[10]=[(2,(.7,1.2),['#b3a988'])]; TR[11]=[(420,(.6,1.3),['#a9a04e','#bdb25e','#8f9a4e','#d0c674']),(5,(2.8,5.2),['#4a6d3f','#577c47'])]
