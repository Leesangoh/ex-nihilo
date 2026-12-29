from drive import drive; from hand import hand; from power2 import split; from place_W import dW
D={**{f'drive_{k}':drive(k) for k in('L','F','M','S','XS')},'drive_W':dW(),'hand_drive':hand(),**{d.name:d for d in split()}}
import sense
SENSE=dict(sense_out_F=3,sense_out_M=11,sense_out_S=12,sense_finger=20,sense_palm=12,sense_palm_angle=12,sense_wrist_motor=4,sense_wrist_rods=2,battery_tap=1,battery_contacts=4)
D.update({n:sense.ALL[n]().d for n in SENSE})
