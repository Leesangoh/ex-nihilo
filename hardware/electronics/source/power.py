"""Power box: battery monitor, main switch, pre-charge, fuses, brake resistor, stop chain, 12 V, 24 V and 18 V supplies."""
from kb import Design,erc
from drive import EX,R0402,C0402,C0603,C1206,C1210
R0603='Resistor_SMD:R_0603_1608Metric'; R1206='Resistor_SMD:R_1206_3216Metric'; R2512='Resistor_SMD:R_2512_6332Metric'; C0805='Capacitor_SMD:C_0805_2012Metric'; SC='Package_TO_SOT_SMD:SOT-363_SC-70-6'; S23='Package_TO_SOT_SMD:SOT-23'; S235='Package_TO_SOT_SMD:SOT-23-5'; TOLL='Package_TO_SOT_SMD:Infineon_PG-HSOF-8-1'; TD='Package_TO_SOT_SMD:TDSON-8-1'
BR=[('KNEE_L','40A'),('LEG_L','40A'),('KNEE_R','40A'),('LEG_R','40A'),('WAIST','40A'),('ARM_L','40A'),('ARM_R','40A'),('NECK','5A')]
def power():
    d=Design('power_box','Power box','13s2p, 46.8 V, 100 A fuse'); c=[0]; r=[0]; dd=[0]; q=[0]; u=[0]; j=[0]
    def C(val,a,b,fp=C0402,h=.55): c[0]+=1; d.add(f'C{c[0]}','Device','C',val,fp,{1:a,2:b},g,height=h)
    def R(val,a,b,fp=R0402): r[0]+=1; d.add(f'R{r[0]}','Device','R',val,fp,{1:a,2:b},g,height=.5)
    def D(sym,val,k,a,fp,h=1.1): dd[0]+=1; d.add(f'D{dd[0]}','Device',sym,val,fp,{1:k,2:a},g,height=h)
    def Q(lib,sym,val,fp,n,h=1.1): q[0]+=1; d.add(f'Q{q[0]}',lib,sym,val,fp,n,g,val,height=h)
    def U(lib,sym,val,fp,n,h=1.1): u[0]+=1; d.add(f'U{u[0]}',lib,sym,val,fp,n,g,val,height=h)
    def J(n,val,fp,nets,h=8): j[0]+=1; d.add(f'J{j[0]}',EX,f'CONN{n}',val,fp,{i+1:x for i,x in enumerate(nets)},g,height=h)
    g='1 Cells and battery monitor'
    J(16,'CELL TAPS','Connector_JST:JST_SHL_SM16B-SHLS-TF_1x16-1MP_P1.00mm_Horizontal',[f'B{i}' for i in range(14)]+['NTC1','NTC2'],5)
    n={}
    for i in range(17): n[f'VC{i}']=f'V{min(i,12)}F' if i<16 else 'V13F'      # 13 cells: 1 to 12 and 16. The chip wants a real cell between VC16 and VC15
    n.update(SRP='SRP_F',SRN='SRN_F',VSS='BGND',TS1='NTC1',TS2='WAKE',TS3='NTC2',RST_SHUT='BMS_RST',BAT='BMS_BAT',CP1='BMS_CP',CHG='CHG_D',DSG='DSG_D',PACK='PACK_S',LD='LD_S',PCHG=None,PDSG='PDSG',FUSE='BGND',BREG='BREG',REGIN='REGIN',REG1='BMS_3V3',REG2=None,REG18='REG18',ALERT='BMS_ALERT',SCL='SCL',SDA='SDA',HDQ=None,CFETOFF='BGND',DFETOFF='BUS_OFF',DCHG=None,DDSG=None)
    U(EX,'BQ76952PFB','BQ76952','Package_QFP:TQFP-48_7x7mm_P0.5mm',n,1.2)
    for i in range(14): R('100',f'B{i}',f'V{i}F',R0603)
    for i in range(13): C('220n',f'V{i+1}F',f'V{i}F',C0603)
    D('D','1N4148W','BMS_BAT_D','BATF','Diode_SMD:D_SOD-123'); R('100','BMS_BAT_D','BMS_BAT',R0603); C('1u 100V','BMS_BAT','BGND',C1206,1.6); C('470n 25V','BMS_CP','BMS_BAT',C0603); C('2.2u','REG18','BGND'); C('22n','REGIN','BGND'); C('1u','BMS_3V3','BGND'); C('150p','BREG','BGND')
    Q('Transistor_BJT','Q_NPN_BEC','MMBTA06','Package_TO_SOT_SMD:SOT-23',{'B':'BREG','C':'BMS_BAT_D','E':'REGIN'})
    R('10k','BMS_RST','BGND'); R('10k','VBUS','PACK_S'); R('10k','VBUS','LD_S'); R('10k','SCL','+3V3'); R('10k','SDA','+3V3'); R('10k','BMS_ALERT','+3V3'); C('100n','NTC1','BGND'); C('100n','NTC2','BGND'); R('10k','BUS_OFF','BGND')
    d.add('RS1','Device','R','0.5m 1% 5W',R2512,{1:'B0',2:'GND'},g,'metal strip shunt',height=1); R('100','B0','SRP_F'); R('100','GND','SRN_F'); C('100n','SRP_F','SRN_F'); d.add('NT1','Device','R','0',R0603,{1:'B0',2:'BGND'},g,height=.5)
    g='2 Main fuse, main switch and pre-charge'
    d.add('J20',EX,'PAD1','PACK +','exn:LUG',{1:'BATP'},g,height=6); d.add('J21',EX,'PAD1','PACK -','exn:LUG',{1:'B0'},g,height=6)
    d.add('F1','Device','Fuse','100A 75V','exn:FUSE881',{1:'BATP',2:'BATF'},g,'Littelfuse 0881100.UR',height=6)
    for i in range(3):
        Q('Transistor_FET','IPT015N10N5','IPT015N10N5',TOLL,{'G':f'GC{i}','S':'BATF','D':'MID'},2.4); R('10',f'GC{i}','CHG_G')
        Q('Transistor_FET','IPT015N10N5','IPT015N10N5',TOLL,{'G':f'GD{i}','S':'VBUS','D':'MID'},2.4); R('10',f'GD{i}','DSG_G')
    R('5.1k','CHG_D','CHG_G'); R('5.1k','DSG_D','DSG_G'); R('10M','CHG_G','BATF'); R('10M','DSG_G','VBUS'); D('D_Zener','16V','CHG_G','BATF','Diode_SMD:D_SOD-123'); D('D_Zener','16V','DSG_G','VBUS','Diode_SMD:D_SOD-123')
    Q('Transistor_FET','Q_PMOS_GDS','FDN86265P','Package_TO_SOT_SMD:SOT-23',{'G':'PDSG_G','S':'BATF','D':'PRE_D'}); R('10k','PDSG','PDSG_G'); R('10M','PDSG_G','BATF'); D('D_Zener','16V','BATF','PDSG_G','Diode_SMD:D_SOD-123')
    for i in range(4): R('220 3W pulse','PRE_D','VBUS',R2512)
    for i in range(3): d.add(f'CB{i+1}','Device','C_Polarized','470u 80V','Capacitor_THT:CP_Radial_D16.0mm_P7.50mm',{1:'VBUS',2:'GND'},g,height=26)
    D('D_TVS','SMDJ58A','VBUS','GND','Diode_SMD:D_SMC',2.6)
    g='3 Brake resistor: comparator alone, no firmware. On at 56.9 V, off at 55.6 V'
    R('215k 0.1%','VBUS','OV_P',R0603); R('10k 0.1%','OV_P','GND'); R('820k','OV_P','OV_OUT'); R('4.7k','OV_OUT','+5V'); C('100p','OV_P','GND'); R('1k','+5V','REF25'); C('100n','REF25','GND')
    U('Reference_Voltage','TL431DBZ','TL431B 0.5%',S23,{'K':'REF25','REF':'REF25','A':'GND'})
    d.add('U20',EX,'LM393S','LM2903','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{1:'OV_OUT',2:'REF25',3:'OV_P',4:'GND',5:'STOPA_RC',6:'REF25',7:'SCH_A',8:'+5V'},g,height=1.75)
    U('Driver_FET','UCC27511ADBV','UCC27511A','Package_TO_SOT_SMD:SOT-23-6',{'V_{DD}':'+12V','GND':'GND','IN+':'OV_OUT','IN-':'GND','OUTH':'BR_GH','OUTL':'BR_GL'}); C('1u 25V','+12V','GND',C0603); R('4.7','BR_GH','BR_G'); R('1','BR_GL','BR_G'); R('10k','BR_G','GND')
    Q('Transistor_FET','IPT015N10N5','IPT015N10N5',TOLL,{'G':'BR_G','S':'GND','D':'BR_R'},2.4); D('D_Schottky','SK1010C','VBUS','BR_R','Diode_SMD:D_SMC',2.6); J(2,'BRAKE RESISTOR 3R 100W','exn:PWR2',['VBUS','BR_R'],0)
    g='4 Stop chain: two channels, each with its own contact, timer, gate and switch. Off 2.4 s after the button opens'
    J(4,'STOP BUTTON 2x NC','Connector_JST:JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical',['+5V','STOP_A','+5V','STOP_B'],5)
    for ch,cc,rr in(('A','22u 16V tant','205k 1%'),('B','47u 16V tant','51k 1%')):
        D('D_Schottky','BAT54W',f'STOP{ch}_K',f'STOP_{ch}','Diode_SMD:D_SOD-323'); R('100',f'STOP{ch}_K',f'STOP{ch}_RC'); c[0]+=1; d.add(f'C{c[0]}','Device','C_Polarized',cc,'Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B',{1:f'STOP{ch}_RC',2:'GND'},g,height=2.1); R(rr,f'STOP{ch}_RC','GND'); R('10k',f'STOP_{ch}','GND')
    R('4.7k','SCH_A','+5V'); U('74xGxx','74LVC1G17','74LVC1G17',S235,{2:'STOPB_RC',3:'GND',4:'SCH_B',5:'+5V'})
    for ch in 'AB':
        U('74xGxx','74LVC1G08','74LVC1G08',S235,{1:f'SCH_{ch}',2:f'EN_{ch}',3:'GND',4:f'STO_{ch}_ON',5:'+5V'}); C('100n','+5V','GND'); R('10k',f'EN_{ch}','GND')
        U(EX,'TPS22919DCK','TPS22919',SC,dict(IN='+5V',ON=f'STO_{ch}_ON',GND='GND',VOUT=f'STO_{ch}',QOD=f'STO_{ch}')); C('1u',f'STO_{ch}','GND'); R('10k',f'STO_{ch}',f'STO_{ch}_M'); R('15k',f'STO_{ch}_M','GND'); R('10k',f'STOP_{ch}',f'STOP_{ch}_M'); R('15k',f'STOP_{ch}_M','GND')
    g='5 12 V, 5 V, 3.3 V: live as soon as the key switch is on'
    J(2,'KEY SWITCH','Connector_JST:JST_VH_B2P-VH_1x02_P3.96mm_Vertical',['BATF','KEYED'],9)
    U('Regulator_Switching','LM5164DDA','LM5164','Package_SO:HTSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.4x3.2mm',{'VIN':'KEYED','EN/UVLO':'UV12','RON':'RON12','FB':'FB12','PGOOD':None,'BST':'BST12','SW':'SW12','GND':'GND','EP':'GND'},1.7)
    C('2.2u 100V','KEYED','GND',C1210,2.5); C('2.2u 100V','KEYED','GND',C1210,2.5); R('1M','KEYED','UV12'); R('43k','UV12','GND'); R('100k 1%','RON12','GND'); C('2.2n','BST12','SW12'); d.add('L1','Device','L','68u 1.5A','Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm',{1:'SW12',2:'+12V'},g,height=3); R('453k 1%','+12V','FB12'); R('49.9k 1%','FB12','GND'); R('220k','SW12','RIP12'); C('3.3n','RIP12','+12V'); C('56p','RIP12','FB12')
    for i in range(2): C('22u 25V','+12V','GND',C1210,2.5)
    U('Regulator_Switching','TPS54302','TPS54302','Package_TO_SOT_SMD:SOT-23-6',{'VIN':'+12V','EN':'+12V_EN','GND':'GND','SW':'SW5','BOOT':'BST5','FB':'FB5'}); R('100k','+12V','+12V_EN'); C('100n','BST5','SW5'); C('10u 25V','+12V','GND',C1206,1.6); d.add('L2','Device','L','10u 4A','Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm',{1:'SW5',2:'+5V'},g,height=3); R('100k 1%','+5V','FB5'); R('13.3k 1%','FB5','GND')
    for i in range(2): C('22u 10V','+5V','GND',C1206,1.6)
    U('Regulator_Linear','TLV75533PDBV','TLV75533',S235,dict(IN='+5V',EN='+5V',OUT='+3V3',GND='GND',NC=None)); C('1u','+5V','GND'); C('4.7u','+3V3','GND',C0603)
    for nm,vo,rt,fu,ff,L,co in(('24','+24V','28.7k 1%','15A','10A','10u 15A','22u 35V'),('18','+18V','21.5k 1%','15A','10A','8.2u 15A','22u 35V')):
        g=f'6 {nm} V supply, 10 A, '+('computer, cameras' if nm=='24' else 'hands'); a=f'_{nm}'
        d.add('F'+nm,'Device','Fuse',ff+' 125V','exn:FUSE456',{1:'VBUS',2:'VI'+a},g,'Schurter UMT 250, 10 A',height=3.8)
        U(EX,'LM5146RGY','LM5146','Package_DFN_QFN:Texas_RGY_R-PVQFN-N20_EP2.05x3.05mm',{'VIN':'VI'+a,'EN':'EN'+a,'RT':'RT'+a,'SS':'SS'+a,'COMP':'COMP'+a,'FB':'FB'+a,'SYNCIN':'VCC'+a,'AGND':'GND','PGND':'GND','EP':'GND','PAD':'GND','VCC':'VCC'+a,'BST':'BST'+a,'HO':'HO'+a,'SW':'SW'+a,'LO':'LO'+a,'ILIM':'ILIM'+a,'PGOOD':'PG'+a,'SYNCOUT':None},1)
        R('1M','VI'+a,'EN'+a); R('36k','EN'+a,'GND'); R('33.2k 1%','RT'+a,'GND'); C('47n','SS'+a,'GND'); C('4.7u 16V','VCC'+a,'GND',C0805,1.25); C('100n','BST'+a,'SW'+a); R('499','ILIM'+a,'SW'+a); C('15p','ILIM'+a,'GND'); R('10k','PG'+a,'+3V3')
        Q('Transistor_FET','BSC035N10NS5','BSC035N10NS5',TD,{'G':'HO'+a,'S':'SW'+a,'D':'VI'+a}); Q('Transistor_FET','BSC035N10NS5','BSC035N10NS5',TD,{'G':'LO'+a,'S':'GND','D':'SW'+a})
        for i in range(5): C('4.7u 100V','VI'+a,'GND',C1210,2.5)
        d.add('L'+nm,'Device','L',L,'Inductor_SMD:L_Bourns_SRP1245A',{1:'SW'+a,2:vo},g,height=6.5)
        for i in range(5): C(co,vo,'GND',C1210,2.5)
        R('20k 1%' if nm=='24' else '20k 1%',vo,'FB'+a); R('698' if nm=='24' else '931','FB'+a,'GND'); R('1.05k 1%',vo,'ZF'+a); C('1n C0G','ZF'+a,'FB'+a); R('5.9k 1%','COMP'+a,'ZC'+a); C('6.8n','ZC'+a,'FB'+a); C('180p C0G','COMP'+a,'FB'+a)   # simulation/power_box.py
        J(2,f'{nm} V OUT','Connector_AMASS:AMASS_XT30PW-M_1x02_P2.50mm_Horizontal',[vo,'GND'])
    J(2,'24 V COMPUTER','Connector_JST:JST_VH_B2P-VH_1x02_P3.96mm_Vertical',['+24V','GND'],9)
    g='7 Branches: one fuse each. It protects the thick wire only. Where the wire gets thinner, the harness has another fuse'
    for i,(nm,a) in enumerate(BR):
        d.add(f'FB{i+1}','Device','Fuse','40A 60V 1.5kA' if a!='5A' else '5A 500V 1.5kA','exn:FUSE45',{1:'VBUS',2:'B_'+nm},g,'PROSEMI DHC45-40A' if a!='5A' else 'Littelfuse 0885005.DR',height=3.8); J(2,nm,'Connector_AMASS:AMASS_XT60-M_1x02_P7.20mm_Vertical' if a!='5A' else 'Connector_AMASS:AMASS_XT30U-M_1x02_P5.0mm_Vertical',['B_'+nm,'GND'],16)
    for i,b in enumerate(('LEFT LEG WAIST','RIGHT LEG NECK','LEFT ARM','RIGHT ARM')): J(6,b+' BUS','Connector_JST:JST_GH_BM06B-GHS-TBT_1x06-1MP_P1.25mm_Vertical',[f'CAN{i+1}_H',f'CAN{i+1}_L','STO_A','STO_B','GND','GND'],5)
    J(8,'COMPUTER CAN','Connector_JST:JST_GH_BM08B-GHS-TBT_1x08-1MP_P1.25mm_Vertical',[f'CAN{i+1}_{x}' for i in range(4) for x in 'HL'],5)
    for i in range(4): R('120',f'CAN{i+1}_H',f'CAN{i+1}_L',R0603)
    g='8 Watch controller'
    U('MCU_ST_STM32G4','STM32G431CBUx','STM32G431CBU','Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm',{'VDD':'+3V3','VBAT':'+3V3','VDDA':'+3V3','VREF+':'+3V3','VSS':'GND','PG10':'NRST','PF0':'OSC_IN','PF1':'OSC_OUT','PA0':'VBUS_M','PA1':'KEYED_M','PA2':'STO_A_M','PA3':'STO_B_M','PA4':'STOP_A_M','PA5':'STOP_B_M','PA6':'T_BRAKE','PA7':'T_AIR','PB0':'EN_A','PB1':'EN_B','PB2':'PG_24','PB10':'PG_18','PB11':'START','PB12':'BUS_OFF','PB13':'OV_M','PB14':'TACH1','PB15':'TACH2','PA8':'FAN_PWM','PA9':'LED_R','PA10':'LED_G','PA11':'CAN_RX','PA12':'CAN_TX','PA13':'SWDIO','PA14':'SWCLK','PA15':'SCL','PB7':'SDA','PB6':'BMS_ALERT','PB8':'GND','PB9':None,'PB3':None,'PB4':'WAKE_O','PB5':None,'PC4':None,'PC6':None,'PC10':None,'PC11':None,'PC13':None,'PC14':None,'PC15':None},1)
    for i in range(4): C('100n','+3V3','GND')
    C('1u','+3V3','GND'); C('100n','NRST','GND'); d.add('Y1','Device','Crystal_GND24','16MHz 10ppm','Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',{1:'OSC_IN',2:'GND',3:'OSC_OUT_R',4:'GND'},g,height=.8); R('220','OSC_OUT','OSC_OUT_R'); C('10p','OSC_IN','GND'); C('10p','OSC_OUT_R','GND')
    R('200k','VBUS','VBUS_M',R0603); R('10k','VBUS_M','GND'); C('10n','VBUS_M','GND'); R('200k','KEYED','KEYED_M',R0603); R('10k','KEYED_M','GND'); R('10k','OV_OUT','OV_M'); R('15k','OV_M','GND'); R('10k','START','+3V3'); R('1k','WAKE_O','WAKE')
    U('Interface_CAN_LIN','TJA1042TK-3','TJA1042TK/3','Package_DFN_QFN:DFN-8-1EP_3x3mm_P0.65mm_EP1.55x2.4mm',dict(TXD='CAN_TX',RXD='CAN_RX',STB='GND',VCC='+5V',VIO='+3V3',GND='GND',CANH='CAN2_H',CANL='CAN2_L')); C('100n','+3V3','GND'); C('1u','+5V','GND')
    for f in(1,2): J(4,f'FAN {f}','Connector_JST:JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical',['GND','FAN_12V',f'TACH{f}','FAN_PWM'],5); R('10k',f'TACH{f}','+3V3')
    Q('Transistor_FET','Q_PMOS_GDS','AO3407A',S23,{'G':'FAN_G','S':'+12V','D':'FAN_12V'}); R('100k','FAN_G','+12V'); Q('Transistor_FET','Q_NMOS_GDS','BSS138',S23,{'G':'STO_A','S':'GND','D':'FAN_G'})
    J(8,'START, LAMPS, NTC','Connector_JST:JST_GH_BM08B-GHS-TBT_1x08-1MP_P1.25mm_Vertical',['START','GND','LEDR_A','LEDG_A','T_BRAKE','GND','T_AIR','GND'],5); R('330','LED_R','LEDR_A'); R('330','LED_G','LEDG_A'); R('10k 1%','T_BRAKE','+3V3'); R('10k 1%','T_AIR','+3V3'); J(4,'SWD','Connector_JST:JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical',['SWDIO','SWCLK','NRST','GND'],5)
    for a in('_24','_18'): g=f'6 {a[1:]} V supply, 10 A, '+('computer, cameras' if a=='_24' else 'hands'); C('22u 6.3V','EN'+a,'GND')      # both start about 1 s after the bus is charged
    d.flags=['GND','VBUS','B0','BATF','KEYED','+12V','+5V','VI_24','VI_18','BGND','REGIN','BMS_BAT']; return d
if __name__=='__main__':
    import collections,shutil
    shutil.copy('drive_S.kicad_pro','power_box.kicad_pro'); d=power(); d.write_sch('power_box.kicad_sch'); v=erc('power_box.kicad_sch','e.json'); print(len(d.parts),len(d.nets()),collections.Counter((x['severity'],x['type']) for x in v)); print('single',[n for n,p in d.nets().items() if len(p)<2])
    for x in v:
        if x['severity']=='error': print(x['type'],x['description'],[i['description'][:70] for i in x['items']])
