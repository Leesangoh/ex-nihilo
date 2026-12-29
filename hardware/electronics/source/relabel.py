"""gives the motor plugs of the hand board the order that the program uses (FINGERS in firmware/hand/hand.c)"""
import re
OLD=['index_swing','index_bend','index_curl','index_end','middle_swing','middle_bend','middle_curl','middle_end','ring_swing','ring_bend','ring_curl','little_swing','little_bend','thumb_turn','thumb_lift','thumb_bend']
NEW=['thumb_turn','thumb_lift','thumb_bend','thumb_end','index_swing','index_bend','index_curl','middle_swing','middle_bend','middle_curl','ring_swing','ring_bend','ring_curl','little_swing','little_bend','little_curl']
M=dict(zip(OLD,NEW)); r=re.compile(r'\b('+'|'.join(OLD)+r')\b')
for f in ('final/hand_drive.kicad_pcb','final/hand_drive.kicad_sch','hand_drive.kicad_sch','hand_drive.kicad_pcb','hand_drive_r.kicad_pcb'):
    t=open(f).read(); n=len(r.findall(t)); open(f,'w').write(r.sub(lambda m:M[m[1]],t)); print(f,n)
