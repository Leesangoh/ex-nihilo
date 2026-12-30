"""Computes the true tooth shape of the 9T sun gear when cut with a hob (basic rack), and its bending at the root.
Gives undercut, interference with the planet and the root stress factor (YF*YS). Estimates."""
import numpy as np, json, math
from math import pi,sin,cos,tan,radians,sqrt
A=radians(20)
def rack_tooth(x,rho=0.3,hf=1.25,ha=1.0,n=24):
    """One rack tooth (module 1). u runs along the pitch line, v points outwards (+). The tip that cuts the root of the gear is at v=-(hf-x)"""
    tip=-(hf-x); s0=pi/4            # half width at the reference line
    # half width pi/4 at the reference line v=x, narrower further in
    w=lambda v: pi/4+(v-x)*tan(A)
    cv=tip+rho; cu=w(cv)+rho*tan(A)*0  # centre of the tip rounding
    # centre of the circle that touches flank and tip
    cu=w(tip+rho)-rho/cos(A)
    a=np.linspace(-pi/2,-A,n); arc=[(cu+rho*cos(t),cv+rho*sin(t)) for t in a]
    top=3.0
    right=arc+[(w(x+top),x+top)]
    return np.array([(-u,v) for u,v in right[::-1]]+right)
def hobbed(z,x,ha=1.0):
    from shapely.geometry import Polygon,Point
    from shapely import affinity
    from shapely.ops import unary_union
    r=z/2; ra=r+x+ha
    blank=Point(0,0).buffer(ra,512)
    T=rack_tooth(x)
    cuts=[]
    for ph in np.linspace(-1.15,1.15,341):          # roll angle
        # same as pushing the rack by r*ph and turning the gear by ph -> rack tooth in gear coordinates
        u=T[:,0]+r*ph; v=T[:,1]+r
        # gear axis at the origin, rack on the +y side
        X=u*cos(ph)-v*sin(ph)*1; Y=u*sin(ph)*1+v*cos(ph)
        cuts.append(Polygon(np.c_[X,Y]).buffer(0))
    # check of the direction: with correct rolling the gap is narrowest
    gap=unary_union(cuts)
    u_ok=gap
    g=blank
    for k in range(z): g=g.difference(affinity.rotate(u_ok,360*k/z,origin=(0,0)))
    if g.geom_type!='Polygon': g=max(g.geoms,key=lambda q:q.area)
    return g
def tooth_thickness(z,x,ry):
    inv=lambda a: tan(a)-a
    s=pi/2+2*x*tan(A); rb=z/2*cos(A); ay=math.acos(rb/ry)
    return 2*ry*(s/(z)+inv(A)-inv(ay))
def analyse(z,x,zp,xp,hap=1.0,ha=1.0):
    from shapely import affinity
    g=hobbed(z,x,ha); r=z/2; ra=r+x+ha; rap=zp/2+xp+hap; a=(z+zp)/2
    rb=r*cos(A); rbp=zp/2*cos(A)
    eps=(sqrt(ra**2-rb**2)+sqrt(rap**2-rbp**2)-a*sin(A))/(pi*cos(A))
    # innermost radius touched by the tip of the planet, and radius where the involute starts
    r_low=sqrt(rb**2+max(0,(a*sin(A)-sqrt(rap**2-rbp**2)))**2)
    P=np.array(g.exterior.coords); R=np.hypot(P[:,0],P[:,1]); th=np.degrees(np.arctan2(P[:,1],P[:,0]))
    # This centre lies between rack gaps: the gap is at 90 degrees, so the tooth is at 90+180/z
    c=90+180/z; d=((th-c+180)%360)-180; m=(abs(d)<=180/z)
    q=P[m]; ang=radians(90-c); q=np.c_[q[:,0]*cos(ang)-q[:,1]*sin(ang), q[:,0]*sin(ang)+q[:,1]*cos(ang)]
    q=q[np.argsort(q[:,1])]; right=q[q[:,0]>0]
    # narrowest half width at the root and section of the 30 degree tangent
    y=right[:,1]; xx=right[:,0]
    band=(y<rb*1.02); neck=xx[band&(y>R.min()*0.99+0.05)]
    order=np.argsort(y); yy=y[order]; xs=xx[order]
    dy=np.gradient(yy); dx=np.gradient(xs); ok=yy>0
    slope=np.degrees(np.arctan2(-dx,dy)) # slope against the centre line
    # 30 degree tangent: where the slope of the root rounding is 30 degrees
    zone=(yy<rb+0.15)
    i=np.argmin(np.where(zone&(yy>R.min()*cos(pi/z)),abs(slope-30),1e9)); sF=2*xs[i]; yF=yy[i]
    rhoF=0.3+ (1.25-x-0.3)**2/(z/2+ (1.25-x-0.3))*1.0   # approximate root curvature (ISO 6336)
    # load at the outer point of single pair contact (same place as ISO 6336 method B)
    pb=pi*cos(A); rho_tip=sqrt(ra**2-rb**2); rho_e=rho_tip-(eps-1)*pb; re=sqrt(rb**2+rho_e**2)
    ae=math.acos(rb/re); inv=lambda t: tan(t)-t
    game=(pi/2+2*x*tan(A))/z+inv(A)-inv(ae); aFe=ae-game
    hFe=rb/cos(aFe)-yF
    YF=6*hFe*cos(aFe)/(sF**2*cos(A)); L=sF/hFe; qs=sF/(2*rhoF); YS=(1.2+0.13*L)*qs**(1/(1.21+2.3/L))
    return dict(z=z,x=x,undercut_free_min_shift=round(1-z*sin(A)**2/2,3),tip_thickness_m=round(tooth_thickness(z,x,ra),3),contact_ratio=round(eps,3),
      root_radius_m=round(R.min(),3),root_section_m=round(sF,3),lowest_contact_radius_m=round(r_low,3),base_radius_m=round(rb,3),YF=round(YF,2),YS=round(YS,2),YFYS=round(YF*YS,2)),g
if __name__=='__main__':
    from shapely import affinity
    out=[];keep={}
    for x in (0.0,0.3,0.42,0.48):
        hp=0.9 if x==0.42 else 1.0          # planet tip lowered by 0.1 module so that it stays clear of the sun root
        r,g=analyse(9,x,30,-x,hap=hp)
        rp,gp=analyse(30,-x,9,x,ha=hp); r['planet_addendum_m']=hp; r['planet_YFYS']=rp['YFYS']; r['planet_tip_m']=rp['tip_thickness_m']
        # interference area over one mesh cycle (no backlash)
        worst=0
        for t in np.linspace(0,1,13):
            ph=360/9*t
            s=affinity.rotate(g,-(90)+ (ph) + 180/9*0,origin=(0,0))      # one gap at +x
            # planet: one tooth looks to -x. The gap of gp is at 90 degrees, so the tooth is at 90+6
            p=affinity.rotate(gp,180-(90+6)-ph*9/30,origin=(0,0)); p=affinity.translate(p,19.5,0)
            worst=max(worst,s.intersection(p).area)
        r['overlap_area_m2']=round(worst,5); out.append(r); keep[x]=g; print(r)
    r=[q for q in out if q['x']==0.42][0]
    g=affinity.rotate(keep[0.42],-(90+20),origin=(0,0)).simplify(0.007); P=np.array(g.exterior.coords)[:-1]
    out={k:(float(v) if not isinstance(v,int) else v) for k,v in r.items()}
    json.dump(dict(chosen=out,profile_module1=P.round(4).tolist()),open(__file__.replace('.py','.json'),'w'))
    print('points',len(P))
