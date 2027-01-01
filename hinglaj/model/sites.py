import json
S=[("Cave of the Mother","Hinglaj Mata",752.90,2824.215),("Warden post","Gorge post",752.50,2824.10),("Warden post","Koh post",750.05,2823.05),("Warden post","North canyon post",752.55,2826.9),("Warden post","Bridge post",753.45,2821.25),("Warden post","Bahan post",756.55,2827.3),("Warden post","Plain post",757.95,2820.75),("Warden post","Gap post",755.35,2817.55),
("Visitor gate","Aghor Gate",755.72,2817.32),("Shuttle stop","Camp stop",755.3,2819.42),("Shuttle stop","Bridge stop",753.95,2821.72),("Shuttle stop","Sangam stop",755.16,2823.12),("Yatri Nagar","Yatri Nagar",755.9,2819.95),
("Bathing tank","Sangam Snan Kund",755.30,2823.42),("River station","River watch station",755.05,2822.75),("Crocodile reach","Crocodile reach",752.38,2820.85),("Crocodile reach","Bend pool",754.2,2821.6),("Native nursery","Bahan nursery",755.15,2823.72),("Native nursery","Gugal garden",754.05,2823.78),
("Rock pool","East rock pool",759.6,2823.6),("Rock pool","Koh rock pool",748.6,2824.9),("Rock pool","Canyon rock pool",751.5,2827.3),("Rock pool","Ridge rock pool",748.4,2821.9),
("Wildlife hide","Ibex hide",753.95,2822.55),("Wildlife hide","River hide",752.95,2821.0),("Village centre","Aghor crafts and clinic",754.28,2819.84)]
json.dump([[a,b,x*1000,y*1000] for a,b,x,y in S],open('hg/data/sites.json','w'))
