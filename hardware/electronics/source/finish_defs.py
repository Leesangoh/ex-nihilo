from drive import drive; from hand import hand; from power2 import split; from place_W import dW
D={**{f'drive_{k}':drive(k) for k in('L','F','M','S','XS')},'drive_W':dW(),'hand_drive':hand(),**{d.name:d for d in split()}}
