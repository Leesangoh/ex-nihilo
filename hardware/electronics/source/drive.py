"""The joint drive: one circuit for L, F, M, S and XS. Only the number of power stages per phase, the shunt and the capacitors change."""
from kb import Design,erc
EX='./ex.kicad_sym'
R0402='Resistor_SMD:R_0402_1005Metric'; C0402='Capacitor_SMD:C_0402_1005Metric'; C0603='Capacitor_SMD:C_0603_1608Metric'; C1206='Capacitor_SMD:C_1206_3216Metric'; C1210='Capacitor_SMD:C_1210_3225Metric'
V=dict( # n = stages per phase, shunt, full scale = 1.65 V / (gain * shunt), gain 50 with an INA241A3 and 10 with an INA241A1 on M, because a 2010 resistor is not sold below 1 mohm
 L=dict(n=4,shunt='0.2m',sfp='Resistor_SMD:R_2512_6332Metric',bulk=(24,'4.7u 100V',C1210,2.6)),
 F=dict(n=4,shunt='0.2m',sfp='Resistor_SMD:R_2512_6332Metric',bulk=(20,'2.2u 100V',C1206,1.6)),
 M=dict(n=4,shunt='1m',amp='A1',sfp='Resistor_SMD:R_2010_5025Metric',bulk=(16,'2.2u 100V',C1206,1.6)),
 S=dict(n=2,shunt='0.5m',sfp='Resistor_SMD:R_1206_3216Metric',bulk=(12,'2.2u 100V',C1206,1.6)),
 XS=dict(n=1,shunt='4m',sfp='Resistor_SMD:R_0805_2012Metric',bulk=(5,'2.2u 100V',C1206,1.6)))
def drive(k):
    v=V[k]; d=Design(f'drive_{k}',f'Joint drive {k}',f'{v["n"]} power stages per phase, shunt {v["shunt"]}ohm'); c=[0]; r=[0]
    def C(val,a,b,g,fp=C0402,h=.55,mpn=''): c[0]+=1; d.add(f'C{c[0]}','Device','C',val,fp,{1:a,2:b},g,mpn,height=h)
    def R(val,a,b,g,dnp=False,fp=R0402): r[0]+=1; d.add(f'R{r[0]}','Device','R',val,fp,{1:a,2:b},g,dnp=dnp,height=.4)
    g='1 Supply: 48 V to 5 V to 3.3 V'
    d.add('U2','Regulator_Switching','LM5166X','LM5166X','Package_SON:VSON-10-1EP_3x3mm_P0.5mm_EP1.2x2mm',dict(VIN='VBUS',EN='BUCK_EN',PGOOD=None,HYS='BUCK_HYS',RT='BUCK_RT',GND='GND',SW='BUCK_SW',VOUT='+5V',SS=None,ILIM='GND'),g,'LM5166XDRCR',height=1.0)
    d.add('L1','Device','L','22u','Inductor_SMD:L_Changjiang_FNR4012S',{1:'BUCK_SW',2:'+5V'},g,'22 uH, 4x4x1.2, Isat >= 0.8 A',height=1.2)
    C('1u 100V','VBUS','GND',g,C1206,1.6); C('22u 10V','+5V','BUCK_ESR',g,'Capacitor_SMD:C_0805_2012Metric',1.25); R('0.1','BUCK_ESR','GND',g); C('4.7u 10V','+5V','GND',g,C0603,.8)
    R('4.7M' if k=='S' else '2.2M','VBUS','BUCK_EN',g); R('200k' if k=='S' else '91k','BUCK_EN','GND',g); R('5.1k','BUCK_HYS','BUCK_EN',g); R('75k','BUCK_RT','GND',g)
    d.add('U3','Regulator_Linear','TLV75533PDRV','TLV75533P','Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm',dict(IN='+5V',EN='+5V',OUT='+3V3',GND='GND',NC=None) ,g,'TLV75533PDRVR',height=.8)
    C('1u','+5V','GND',g); C('4.7u 10V','+3V3','GND',g,C0603,.8)
    g='2 Safe torque off: two switches in series, each with its own line. Either line low, or a hot winding, takes the gate supply away'
    d.add('U4',EX,'TPS22919DCK','TPS22919','Package_TO_SOT_SMD:SOT-363_SC-70-6',dict(IN='+5V',ON='STO_A_F',GND='GND',VOUT='VDRV_1',QOD='VDRV_1'),g,'TPS22919DCKR',height=1.1)
    d.add('U5',EX,'TPS22919DCK','TPS22919','Package_TO_SOT_SMD:SOT-363_SC-70-6',dict(IN='VDRV_1',ON='STO_B_F',GND='GND',VOUT='VDRV',QOD='VDRV'),g,'TPS22919DCKR',height=1.1)
    R('10k','STO_A','STO_A_F',g); R('22k','STO_A_F','GND',g); C('10n','STO_A_F','GND',g)
    R('300 1%','STO_B_F','GND',g); C('100n','STO_B_F','GND',g); C('1u','VDRV_1','GND',g); C('10u 10V','VDRV','GND',g,C0603,.8)
    R('10k','STO_B_F','STO_B_MON',g); R('10k','VDRV','VDRV_MON',g); R('15k','VDRV_MON','GND',g); C('1n','VDRV_MON','GND',g)
    g='3 Controller'
    U1={'VDD':'+3V3','VDDA':'+3V3A','VREF+':'+3V3A','VBAT':'+3V3','VSS':'GND','VSSA':'GND'}
    # pins chosen so that only two balls of the third ring are used: every ball can leave the chip with vias in the pads
    U1.update(PG10='NRST',PF0='OSC_IN',PF1='OSC_OUT',PA0='ISNS_A',PA1='ISNS_B',PA2='ISNS_C',PA3='VBUS_MON',PB0='T_WIND',PA5='T_CASE',PB2='VDRV_MON',PA15='CS_MOTOR',PB3='SCK',PA6='MISO',PB5='MOSI',PC11='CS_OUT',PA8='HA',PA9='HB',PA10='HC',PB13='LA',PB14='LB',PB15='LC',PB12='VDRV_OK',PA11='CAN_RX',PA12='CAN_TX',PA13='SWDIO',PA14='SWCLK',PB8='GND',PC14='STO_A_F',PB7='STO_B_MON',PC6='LED',PA4=None,PA7=None,PC4=None,PB1=None,PB4=None,PB6=None,PB9=None,PB10=None,PB11=None,PC13=None,PC15=None)
    d.add('U1','MCU_ST_STM32G4','STM32G431CBYx','STM32G431CBY','Package_CSP:ST_WLCSP-49_3.15x3.13mm_Layout7x7_P0.4mm',U1,g,'STM32G431CBY3TR',height=.6)
    d.add('Y1','Device','Crystal_GND24','16MHz 10ppm','Crystal:Crystal_SMD_2016-4Pin_2.0x1.6mm',{1:'OSC_IN',2:'GND',3:'OSC_OUT_R',4:'GND'},g,'2016, CL 8 pF, 125 C',height=.55)
    R('220','OSC_OUT','OSC_OUT_R',g); C('10p C0G','OSC_IN','GND',g); C('10p C0G','OSC_OUT_R','GND',g)
    for x in('100n','100n','1u'): C(x,'+3V3','GND',g)
    d.add('FB1','Device','FerriteBead','600R','Inductor_SMD:L_0402_1005Metric',{1:'+3V3',2:'+3V3A'},g,height=.5); C('1u','+3V3A','GND',g); C('100n','+3V3A','GND',g)
    C('100n','NRST','GND',g); R('1k','VDRV_MON','VDRV_OK',g)
    R('200k','VBUS','VBUS_MON',g,fp='Resistor_SMD:R_0603_1608Metric'); R('10k','VBUS_MON','GND',g); C('1n','VBUS_MON','GND',g)
    R('1k','LED','LED_A',g); d.add('D1','Device','LED','green','LED_SMD:LED_0402_1005Metric',{2:'LED_A',1:'GND'},g,height=.4)
    for i,n in enumerate(('SWDIO','SWCLK','NRST')): d.add(f'TP{i+1}','Connector','TestPoint',n,'TestPoint:TestPoint_Pad_D1.0mm',{1:n},g,height=0)
    g='4 CAN-FD'
    d.add('U6','Interface_CAN_LIN','TJA1042TK-3','TJA1042TK/3','Package_DFN_QFN:DFN-8-1EP_3x3mm_P0.65mm_EP1.55x2.4mm',dict(TXD='CAN_TX',RXD='CAN_RX',STB='GND',VCC='+5V',VIO='+3V3',GND='GND',CANH='CANH',CANL='CANL'),g,'TJA1042TK/3',height=1.0)
    C('100n','+3V3','GND',g); C('4.7u 10V','+5V','GND',g,C0603,.8); R('120','CANH','CANL',g,dnp=True,fp='Resistor_SMD:R_0603_1608Metric')
    g='5 Angle sensors: motor side on the board, output side on a cable'
    d.add('U7',EX,'MA600A','MA600A','Package_DFN_QFN:MPS_QFN-16_3x3mm_P0.5mm',dict(AVDD='+3V3',DVDD='+3V3',SCLK='SCK',COPI='MOSI',CIPO='MISO',CS='CS_MOTOR',GND='GND',TEST='GND',IO1=None,IO2=None,IO3=None,IO4=None,IO5=None,IO6=None,CK100=None),g,'MA600AGQE-0000',height=.9)
    C('1u','+3V3','GND',g); C('100n','+3V3','GND',g)
    d.add('J3',EX,'PADS6','OUT SENSOR','exn:PADS6',{1:'+3V3',2:'GND',3:'SCK',4:'MISO',5:'MOSI',6:'CS_OUT'},g,height=0)
    g='6 Temperature'
    R('4.7k 0.1%','+3V3A','T_WIND',g); C('10n','T_WIND','GND',g); d.add('TH1','Device','Thermistor_NTC','10k B3380','Resistor_SMD:R_0402_1005Metric',{1:'T_CASE',2:'GND'},g,height=.55); R('10k 1%','+3V3A','T_CASE',g); C('10n','T_CASE','GND',g)
    d.add('J4',EX,'PADS4_FPC','WINDING TEMP','exn:PADS4',{1:'STO_B',2:'STO_B_F',3:'T_WIND',4:'GND'},g,'1-2: three PTC 130 C in series, 3-4: PT1000',height=0)
    for p in 'ABC':
        g=f'7 Phase {p}'
        for i in range(v['n']):
            u=f'U{p}{i+1}'; n=f'{p}{i+1}'
            d.add(u,'Power_Management','EPC23102','EPC23102','Package_DFN_QFN:EPC_QFN-13-3EP_3.5x5mm_P0.5mm',dict(HSIN=f'H{p}',LSIN=f'L{p}',SD='GND',VDRV='VDRV',VDD=f'VDD_{n}',RDRV=f'RDRV_{n}',AGND='GND',VIN='VBUS',PGND='GND',SW=f'SW_{p}',VPHASE=f'VPH_{n}',VBOOT=f'VB_{n}',RBOOT=f'RB_{n}'),g,'EPC23102',height=.7)
            C('2.2u','VDRV','GND',g); C('2.2u',f'VDD_{n}','GND',g); C('2.2u',f'VB_{n}',f'VPH_{n}',g); R('10',f'RDRV_{n}','VDRV',g); R('10',f'RB_{n}',f'VB_{n}',g); C('100n 100V','VBUS','GND',g,C0603,.8); C('100n 100V','VBUS','GND',g,C0603,.8)
        R('10k',f'H{p}','GND',g); R('10k',f'L{p}','GND',g)
        d.add(f'RS{p}','Device','R',v['shunt']+' 1%',v['sfp'],{1:f'SW_{p}',2:f'PH_{p}'},g,'metal strip shunt',height=.8)
        d.add(f'UI{p}','Amplifier_Current',f'INA241{v.get("amp","A3")}xDDF',f'INA241{v.get("amp","A3")}','Package_TO_SOT_SMD:TSOT-23-8',{1:f'SN_{p}',2:'GND',3:'+3V3A',4:'GND',5:f'IOUT_{p}',6:'+3V3',7:'GND',8:f'SP_{p}'},g,f'INA241{v.get("amp","A3")}IDDFR',height=1.1)
        R('10',f'SW_{p}',f'SP_{p}',g); R('10',f'PH_{p}',f'SN_{p}',g); C('100n','+3V3','GND',g); R('100',f'IOUT_{p}',f'ISNS_{p}',g); C('470p C0G',f'ISNS_{p}','GND',g)
        d.add(f'J{p}',EX,'PAD1',f'PHASE {p}','exn:PHASE',{1:f'PH_{p}'},g,height=0)
    g='8 Power input and bus capacitors'
    n,val,fp,h=v['bulk']
    for i in range(n): C(val,'VBUS','GND',g,fp,h)
    d.add('J1',EX,'PAD1','+48V','exn:POWER',{1:'VBUS'},g,height=0); d.add('J2',EX,'PAD1','GND','exn:POWER',{1:'GND'},g,height=0)
    d.add('J5',EX,'PADS4_FPC','BUS','exn:FPC4',{1:'CANH',2:'CANL',3:'STO_A',4:'STO_B'},g,'signal ground runs in the power return',height=0)
    # the supply starts 1 to 1.5 s after the bus is charged: thirty boards that wake up at 30 V would hold the bus down and the pre-charge would never end
    C('4.7u 6.3V' if k=='S' else '10u 6.3V','BUCK_EN','GND','1 Supply: 48 V to 5 V to 3.3 V',fp='Capacitor_SMD:C_0201_0603Metric' if k=='S' else C0402)
    d.flags=['VBUS','GND','+5V','+3V3A']; return d
if __name__=='__main__':
    import collections
    for k in V:
        d=drive(k); d.write_sch(f'{d.name}.kicad_sch'); v=erc(f'{d.name}.kicad_sch',f'{d.name}_erc.json'); print(k,len(d.parts),'parts',len(d.nets()),'nets',collections.Counter((x['severity'],x['type']) for x in v))
        one=[n for n,p in d.nets().items() if len(p)<2]; print('  single pin nets',one)
