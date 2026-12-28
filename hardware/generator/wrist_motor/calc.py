"""size W: hollow motor, ball nut in the rotor, 6 mm screw through the middle. Same formulas and assumptions as actuator_size_model.py / actuator_L_calc.py. Estimates, nothing measured."""
import numpy as np, json
rho=lambda T:1.72e-8*(1+.0039*(T-20)); LEAD=1.0; ETA=.82
def mot(Rg,L,hs,Ro,g=.4,hm=2.,p=5,Ns=12,fill=.42,kw=.933):
    """Rg rotor outer radius (magnet), L stack, hs slot depth, Ro stator outer radius (mm)"""
    k=p/(Rg+g); B1=1.235*4/np.pi*np.sin(np.radians(.85*90))*np.sinh(k*hm)/np.sinh(k*(hm+g+.05)) if 0 else None
    # surface magnets on an iron hub: B1 = Br*4/pi*sin(alpha)*hm/(hm+mur*g_eff), with a leakage factor for the long pole gap
    Br=1.25; ge=g*1.15+.05; B1=Br*4/np.pi*np.sin(np.radians(.85*90))*hm/(hm+1.05*ge)*.90*(Rg-hm/2)/Rg
    Ri=Rg+g; yoke=Ro-Ri-hs-.6; tp=2*np.pi*Ri/Ns; Bm=B1*2/np.pi
    flux_t=Bm*2*np.pi*Ri/Ns; tw=flux_t/1.55*1.05; By=Bm*np.pi*Ri/(2*p)/yoke/1.0/2*1.0*2/2      # tooth, yoke flux density
    Rs=Ri+.6; A=np.pi*((Rs+hs)**2-Rs**2)-Ns*tw*hs; Acu=fill*A; sw=(A/Ns)/hs; lt=L+np.pi/2*(tw+sw)*.95+1.5
    Km=lambda T:np.sqrt(1.5)*.0+ .5*np.pi**0*kw*B1*Ri/1e3*L/1e3/np.sqrt(2)*np.sqrt(Acu*1e-6/(rho(T)*lt*1e-3))*1.0*np.sqrt(1)*1.0*np.sqrt(1)*2*.785
    return dict(Km=Km(100),B1=B1,tw=tw,yoke=yoke,By=By,Acu=Acu,lt=lt,mcu=Acu*lt*8.96e-6,Ri=Ri,Ro=Ro,L=L,hs=hs,et=.5*(tw+sw)*.6+1.,shear_cap=30e3*2*np.pi*(Ri/1e3)**2*L/1e3)
def rotor_J(Rg,L,hm=2.):
    st,mg=7800,7500; h=lambda ro,ri,l,d:.5*np.pi*d*l*(ro**4-ri**4)*1e-15
    return h(Rg-hm,3.5,L+8,st)+h(Rg,Rg-hm,L,mg)+h(6.,3.2,13,st)          # hub, magnets, nut with bearing seats
def unit(L=22.,Rg=7.,hs=2.6,Ro=11.5,case=60.,air=25.,P_case=3.5,Rth=3.0):
    """P_case: heat one motor may put into the forearm skin at a 60 C case (skin 0.022 m2 x 11 W/m2K x 35 K = 8.5 W shared by two W and what is left of XS)"""
    m=mot(Rg,L,hs,Ro); FT=2*np.pi*ETA/(LEAD/1e3); fe=.25; Tw=case+Rth*(P_case-fe); k=lambda T:m['Km']*np.sqrt(rho(100)/rho(T))
    T3=m['Km']*np.sqrt(m['mcu']*385*70/3); T10=m['Km']*np.sqrt(m['mcu']*385*70/10); Tc=k(Tw)*np.sqrt(P_case-fe); J=rotor_J(Rg,L)
    return dict(m,F_per_Nm=FT,T3=T3,T10=T10,Tc=Tc,F3=T3*FT,F10=T10*FT,Fc=Tc*FT,J=J,Tw=Tw)
if __name__=='__main__':
    from kin import *
    w=W(c=12.7,b=8.5,a=13.)
    for L in(18,20,22,24,26):
        u=unit(L); print('L',L,'Km %.4f B1 %.2f tooth %.2f yoke %.2f Byoke %.2f mcu %.1f g | T3 %.3f T10 %.3f Tc %.3f | F3 %.0f F10 %.0f Fc %.0f J %.2e shear30 %.3f'%(u['Km'],u['B1'],u['tw'],u['yoke'],u['By'],u['mcu']*1e3,u['T3'],u['T10'],u['Tc'],u['F3'],u['F10'],u['Fc'],u['J'],u['shear_cap']))
    u=unit(24)
    for nm,F in(('3s, capped 850',min(850,u['F3'])),('10s',min(850,u['F10'])),('continuous',u['Fc'])):
        print(nm,'pitch at -60..60 step 30',[round(F/abs(w.force(p,0,[1,0])).max(),1) for p in(-60,-45,-30,0,30,45,60)],'side at 0,20,35',[round(F/abs(w.force(0,d,[0,1])).max(),1) for d in(0,20,35)],'side with pitch -60,-45,45,60',[round(F/abs(w.force(p,0,[0,1])).max(),1) for p in(-60,-45,45,60)])
    for n,j in(('pitch',0),('side',1)): r=w.jac(0,0)[:,j]*2*np.pi/(LEAD/1e3); print(n,'motor turns/joint turn %.1f, reflected inertia %.4f'%(abs(r[0]),u['J']*(r**2).sum()))
