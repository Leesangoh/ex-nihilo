"""Stop impact: what the small pads and the gear train take up, and what is left for a rubber stop on the limb. Estimates."""
import math as m,json
from units import U,calc
import gen
def impact(k,Jout,TP):
    if k not in gen.EN: gen.prep(k);gen.gen(k)
    e=gen.EN[k];c=calc(U[k]);th=m.radians(.5)
    A=(e['Rtv']-.3-e['Rcl']-.32)*(e['tt']-.1);Ep=2*A*e['pad']*4e-3          # two pads, 4 MJ/m3 at 40 % squash (polyurethane 95A, assumed)
    Eg=.5*TP*th;w=m.sqrt(2*(Ep+Eg)/Jout);kg=TP/th;v0=c['v0'];hold=U[k]['need'][1]
    s=hold/c['Tbrake'];wc=2*c['Tbrake']/c['damp'];fall=wc*(1-m.sqrt(max(0,1-s*s)))/s if s<1 else None
    E=.5*Jout*v0**2
    return dict(rotor_energy_at_top_speed_J=round(E,1),pads_J=round(Ep,2),gear_wind_up_J=round(Eg,2),speed_ok_on_built_in_stop_rad_s=round(w,1),
      torque_if_hit_at_top_speed_Nm=round(v0*m.sqrt(Jout*kg)),times_3s_torque=round(v0*m.sqrt(Jout*kg)/TP,1),
      brake_from_top_speed_deg=round(m.degrees(E/TP)),limb_rubber_stop_J=round(E-Ep-Eg,1),falling_speed_with_windings_shorted_rad_s=round(fall,1) if fall else None)
if __name__=='__main__':
    M=json.load(open('mass.json'))
    for k in 'fmsx': print(k,impact(k,M[k]['Jout'],gen.TP[k]))
