from hollow import *
C=lambda r,y,z:f'circle(r: {r}, center: [{y}, {z}])'
hollow('shin',2.0,110,470,[
 ('ear_block','xy(112)','rect(33, 46, center: [92, 0])',19),
 ('frame_low','xy(131)','rect(3, 110, center: [77, 0]) + rect(110, 3, center: [92, 14.5])',47.5),
 ('side_low','xy(131)','rect(24, 60, center: [114, 0])',48),
 ('belt','xy(178)','rect(140, 140, center: [92, 0])',62),
 ('stringers','xy(230)','rect(10, 34, center: [70.6, -26]) + rect(10, 34, center: [113.4, -26]) + rect(9, 24, center: [47.6, 8]) + rect(9, 24, center: [136.4, 8])',180),
 ('plate_p','xy(357)','rect(140, 140, center: [92, 0])',5),
 ('pad','yz(68)','rect(52, 82, center: [-3, 405])',15),
 ('pad_ribs','yz(40)','rect(4, 90, center: [-27, 405]) + rect(4, 90, center: [21, 405]) + rect(120, 4, center: [-3, 432]) + rect(120, 5, center: [0, 377])',100),
 ('lug_root','yz(104)','polygon([[-22, 442], [22, 442], [40, 360], [-40, 360]])',7.5),
 ('inner_corner','yz(43)','rect(16, 34, center: [-19, 414])',17),
 ('front_right','yz(108)','rect(16, 70, center: [-33, 385])',25),
 ('tube_p_in','yz(68)',C(10,-10,392.6),14),
 ('tube_p_out','yz(116)',C(10,-10,392.6),30),
])
t=open(P+'shin.part.txt').read(); t=re.sub(r'  material "[^\n]*\n','  material "Ti-6Al-4V" (density: 0.00443 g/mm3, modulus: 114000 MPa, yield: 880 MPa)\n',t,1); open(P+'shin.part.txt','w').write(t)
