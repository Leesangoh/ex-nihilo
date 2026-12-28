import sys,json; sys.path.insert(0,'WORK/cadgen'); from posepic import *; import look
Z={n:0 for n in J}
def shots(L,path,size=(480,480)):
    from PIL import Image; ims=[]
    for q,v,c,s in L:
        it,_=posed({**Z,**q}); ims.append(look.render(it,v,size,(c,s)))
    o=Image.new('RGB',(size[0]*len(ims),size[1])); [o.paste(i,(k*size[0],0)) for k,i in enumerate(ims)]; o.save(path)
