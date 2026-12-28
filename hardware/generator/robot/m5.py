# ---- 3b. after the stress tests
cut('hip_seat.part','ring_big_room','y',RG.replace('43.3','43.8').replace('r: 44.4','r: 44.9'),9,46.2,'금속 고리 자리')
cut('hip_seat.part','ring_rear_room','y',circ(50,RCN),44,63.5); cut('hip_seat.part','block_room','y','polygon([[46, 844], [73, 859], [85, 878], [85, 887], [46, 887]]) + polygon([[46, 819], [58, 807], [66, 785], [46, 785]])',9,61)
cut('hip_yaw_tube.part','medial_trim','x','rect(100, 40, center: [0, 788])',50,62,'다리를 안으로 모을 때 고관절 받침을 비켜 갑니다')
