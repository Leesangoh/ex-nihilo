from look import *
import sys
it=load(sys.argv[1] if len(sys.argv)>1 else 'WORK/tmp5931/b.json')
pics(it,['front','left','iso','isoback'],'WORK/tmp5931/c1.png',(620,900),[((205,-10,1080),420)]*2+[((-205,-10,1080),420),((205,0,1080),420)])
pics(it,['front','left','iso','isoback'],'WORK/tmp5931/c3.png',(620,800),[((92,-10,470),420)]*2+[((92,-10,470),420),((92,0,470),420)])
