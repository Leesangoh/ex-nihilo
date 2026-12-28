import sys; from posepic import *
import look
def shot(q,views,path,box,size=(620,620),f=None): 
    it,_=posed(q); look.pics(it,views,path,size,box if isinstance(box,list) else [box]*len(views))
Z={n:0 for n in J}
if __name__=='__main__':
    T='WORK/tmp5931/'
    for a in sys.argv[1:]:
        if a=='head': shot(Z,['front','iso','left','isoback'],T+'k_head.png',((0,0,1480),300),(480,480))
        if a=='waist': shot(Z,['front','iso','left','isoback'],T+'k_waist.png',((0,0,990),520),(480,480)); shot({**Z,'waist_pitch':45,'waist_yaw':30},['front','iso','left','isoback'],T+'k_waist2.png',((0,-60,1000),520),(480,480))
        if a=='elbow': shot(Z,['front','iso','left','isoback'],T+'k_elbow.png',((190,0,1030),340),(480,480)); shot({**Z,'left_elbow':-100},['front','iso','left','isoback'],T+'k_elbow2.png',((190,-40,1030),360),(480,480))
        if a=='hip': shot(Z,['front','iso','left','isoback','back'],T+'k_hip.png',((60,0,780),440),(480,480)); shot({**Z,'left_hip_pitch':-60,'right_hip_pitch':20},['front','iso','left','isoback','back'],T+'k_hip2.png',((40,-40,780),480),(480,480))
        if a=='foot': shot(Z,['front','iso','left','isoback'],T+'k_foot.png',((92,-40,60),340),(480,480))
        if a=='sho': shot(Z,['front','iso','left','isoback'],T+'k_sho.png',((150,0,1270),420),(480,480))
        if a=='full': shot(Z,['front','iso','left','isoback'],T+'k_full.png',((0,0,800),1660),(480,960))
