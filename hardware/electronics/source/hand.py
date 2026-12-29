"""Hand drive: 16 small motors, four equal blocks of one controller and four three-phase drivers. 18 V supply."""
from kb import Design,erc
from drive import EX,R0402,C0402,C0603,C1206
FING=[('index','swing','bend','curl','end'),('middle','swing','bend','curl','end'),('ring','swing','bend','curl','end'),('little','swing','bend','curl','end'),('thumb','turn','lift','bend','end')]
MOT=['thumb_turn','thumb_lift','thumb_bend','thumb_end','index_swing','index_bend','index_curl','middle_swing','middle_bend','middle_curl','ring_swing','ring_bend','ring_curl','little_swing','little_bend','little_curl']
def hand():
    d=Design('hand_drive','Hand drive','16 motors, 18 V, one board per hand'); c=[0]; r=[0]
    def C(val,a,b,fp=C0402,h=.55): c[0]+=1; d.add(f'C{c[0]}','Device','C',val,fp,{1:a,2:b},g,height=h)
    def R(val,a,b,fp=R0402): r[0]+=1; d.add(f'R{r[0]}','Device','R',val,fp,{1:a,2:b},g,height=.4)
    g='1 Supply'
    d.add('J1',EX,'CONN2','18 V IN','exn:PWR2',{1:'+18V',2:'GND'},g,'solder pads for 1.5 mm2 wires',height=0); d.add('J2',EX,'CONN6','BUS wires','Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal',{1:'CANH',2:'CANL',3:'STO_A',4:'STO_B',5:'GND',6:'GND'},g,'no plug fitted: solder six wires to these pads, the cover leaves 2 mm',dnp=True,height=0)
    d.add('U1','Regulator_Switching','TPS54302','TPS54302','Package_TO_SOT_SMD:SOT-23-6',{'VIN':'+18V','EN':'BUCK_EN','GND':'GND','SW':'BUCK_SW','BOOT':'BUCK_BST','FB':'BUCK_FB'},g,height=1.45); R('100k','+18V','BUCK_EN'); C('100n','BUCK_BST','BUCK_SW'); C('10u 25V','+18V','GND',C1206,1.6); d.add('L1','Device','L','6.8u 2A','Inductor_SMD:L_Changjiang_FNR4030S',{1:'BUCK_SW',2:'+3V3'},g,'4 x 4 mm shielded coil, 1.8 mm high at most',height=1.8); R('100k 1%','+3V3','BUCK_FB'); R('22.1k 1%','BUCK_FB','GND')
    for i in range(3): C('22u 10V','+3V3','GND',C1206,1.6)
    for i in range(6): C('22u 25V','+18V','GND',C1206,1.6)
    d.add('U2','Interface_CAN_LIN','TCAN334G','TCAN334G','Package_TO_SOT_SMD:SOT-23-8',dict(TXD='CAN_TX',RXD='CAN_RX',SHDN='GND',STB='GND',VCC='+3V3',GND='GND',CANH='CANH',CANL='CANL'),g,'TCAN334GDCNR',height=1.45); C('100n','+3V3','GND'); C('4.7u','+3V3','GND',C0603,.8); d.add('RT1','Device','R','120',R0402,{1:'CANH',2:'CANL'},g,dnp=True,height=.4)
    g='2 Safe torque off: nSLEEP of all drivers is high only while both lines are high'
    R('10k','STO_A','STO_A_F'); R('18k','STO_A_F','GND'); R('10k','STO_B','STO_B_F'); R('18k','STO_B_F','GND'); d.add('U3','74xGxx','74LVC1G08','74LVC1G08','Package_TO_SOT_SMD:SOT-353_SC-70-5',{1:'STO_A_F',2:'STO_B_F',3:'GND',4:'DRV_ON',5:'+3V3'},g,height=1.1); C('100n','+3V3','GND'); R('10k','DRV_ON','GND')
    for q in range(4):
        P=f'{"ABCD"[q]}'; g=f'{q+3} Block {P}: '+', '.join(MOT[4*q:4*q+4]); n=lambda s:f'{P}_{s}'
        pins=dict(VDD='+3V3',VBAT='+3V3',VDDA='+3V3',VSS='GND',PG10=n('NRST'),PF0=n('OSC_IN'),PF1=n('OSC_OUT'),PC4=None,PC6=n('LED'),PC10=None,PC11=None,PC13=n('CS1'),PC14=n('CS2'),PC15=n('CS3')); pins['VREF+']='+3V3'
        ad=['PA0','PA1','PA2','PA3','PB0','PB1','PB2','PB11']                      # two currents per motor
        for m in range(4): pins[ad[2*m]]=n(f'I{m}A'); pins[ad[2*m+1]]=n(f'I{m}B')
        hall=[('PB12','PB14','PB15'),('PA8','PA9','PA10'),('PB4','PB5','PB6'),('PB7','PB9','PA15')]
        for m in range(4):
            for h in range(3): pins[hall[m][h]]=n(f'H{m}{"UVW"[h]}')
        pins.update(PA4=n('nSCS'),PA5=n('SCK'),PA6=n('MISO'),PA7=n('MOSI'),PB3=n('CS0'),PB10=n('SYNC'),PB13=n('nFLT'),PA11='CAN_RX',PA12='CAN_TX' if q==0 else 'CAN_TX',PA13=n('SWDIO'),PA14=n('SWCLK'),PB8='GND')
        d.add(f'U1{q}','MCU_ST_STM32G4','STM32G431CBUx','STM32G431CBU','Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm',pins,g,'STM32G431CBU3',height=.6)
        for i in range(3): C('100n','+3V3','GND')
        C('1u','+3V3','GND'); C('100n',n('NRST'),'GND'); R('10k',n('nFLT'),'+3V3'); R('1k',n('LED'),n('LED_A')); d.add(f'D1{q}','Device','LED','green','LED_SMD:LED_0402_1005Metric',{2:n('LED_A'),1:'GND'},g,height=.4)
        d.add(f'Y1{q}','Device','Crystal_GND24','16MHz 10ppm','Crystal:Crystal_SMD_2016-4Pin_2.0x1.6mm',{1:n('OSC_IN'),2:'GND',3:n('OSC_OUT'),4:'GND'},g,height=.55); C('10p',n('OSC_IN'),'GND'); C('10p',n('OSC_OUT'),'GND')
        for i,x in enumerate(('SWDIO','SWCLK','NRST')): d.add(f'TP{q}{i}','Connector','TestPoint',x,'TestPoint:TestPoint_Pad_D1.0mm',{1:n(x)},g,height=0)
        for m in range(4):
            w=f'{P}{m}'; ph=lambda s:f'{w}_{s}'
            d.add(f'U2{q}{m}',EX,'DRV8311P','DRV8311P','Package_DFN_QFN:Texas_RRW0024A_WQFN-24-1EP_3x3mm_P0.4mm_EP1.9x1.9mm',{'VM':'+18V','VIN_AVDD':'+18V','SCLK':n('SCK'),'SDI':n('MOSI'),'nSCS':n('nSCS'),'PWM_SYNC':n('SYNC'),'nSLEEP':'DRV_ON','AD0':'+3V3' if m&1 else 'GND','AD1':'+3V3' if m&2 else 'GND','CSAREF':'+3V3','AGND':'GND','PGND':'GND','PAD':'GND','AVDD':ph('AVDD'),'CP':ph('CP'),'OUTA':ph('U'),'OUTB':ph('V'),'OUTC':ph('W'),'SOA':n(f'I{m}A'),'SOB':n(f'I{m}B'),'SOC':None,'SDO':n('MISO'),'nFAULT':n('nFLT')},g,'DRV8311PRRWR',height=.8)
            C('100n 25V',ph('CP'),'+18V'); C('1u',ph('AVDD'),'GND'); C('10u 25V','+18V','GND','Capacitor_SMD:C_0805_2012Metric',1.25); C('100n 25V','+18V','GND')
            d.add(f'J3{q}{m}',EX,'PADS3',MOT[4*q+m]+' motor','exn:PADS3',{1:ph('U'),2:ph('V'),3:ph('W')},g,height=0)
            d.add(f'J4{q}{m}',EX,'CONN10',MOT[4*q+m]+' sensors','Connector_FFC-FPC:Hirose_FH12-10S-0.5SH_1x10-1MP_P0.50mm_Horizontal',{1:'+3V3',2:'GND',3:n(f'H{m}U'),4:n(f'H{m}V'),5:n(f'H{m}W'),6:n('SCK'),7:n('MISO'),8:n('MOSI'),9:n(f'CS{m}'),10:'GND'},g,height=2)
    d.flags=['+18V','GND','+3V3']; return d
if __name__=='__main__':
    import collections,shutil
    shutil.copy('drive_S.kicad_pro','hand_drive.kicad_pro'); d=hand(); d.write_sch('hand_drive.kicad_sch'); v=erc('hand_drive.kicad_sch','e.json'); print(len(d.parts),len(d.nets()),collections.Counter((x['severity'],x['type']) for x in v)); print('single',[n for n,p in d.nets().items() if len(p)<2])
    for x in v:
        if x['severity']=='error': print(x['type'],x['description'],[i['description'][:70] for i in x['items']])
