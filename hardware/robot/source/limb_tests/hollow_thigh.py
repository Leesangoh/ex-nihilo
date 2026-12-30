from hollow import *
C=lambda r,y,z:f'circle(r: {r}, center: [{y}, {z}])'
hollow('thigh',2.1,372,760,[
 ('ring','yz(66)',C(74,3,655)+' - '+C(52,3,655),18),
 ('deck','xy(715)','circle(r: 49, center: [92, 0])',13.3),
 ('collar','xy(715)','circle(r: 49, center: [92, 0]) - circle(r: 35, center: [92, 0])',49),
 ('deck_ribs','xy(735)','rect(4, 200, center: [70, 0]) + rect(4, 200, center: [114, 0]) + rect(200, 4, center: [92, 0]) - circle(r: 36, center: [92, 0])',27),
 ('hub','yz(66)',C(23,0,460),56),
 ('spine','yz(83)','rect(100, 175, center: [-20, 520])',6),
 ('webs','yz(66)','rect(3, 165, center: [-17, 520]) + rect(3, 165, center: [12, 520])',84),
 ('sleeve','yz(80)',C(67.5,3,655)+' - '+C(60,3,655),22),
 ('neck','yz(66)','rect(36, 70, center: [-4, 485])',38),
 ('stop_pad_a','yz(72)','rect(22, 34, center: [-40, 448])',34),
 ('stop_pad_b','yz(82)',C(14,27.7,522),18),
])
scalm('thigh')
