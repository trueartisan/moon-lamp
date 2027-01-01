# Lamp board v2: single source of truth. Units mm, origin = top-left corner of the board, y down, seen from the parts side.
W, H = 46.0, 100.0
# 27 Dec 2026: the board outline is 48 x 100 mm. Parts, holes and copper keep their places; only the edge moved (1 mm out on each long side, 0.04 mm down),
# because JLCPCB wants every part body more than 0.3 mm away from the edge. EDGE_L, EDGE_R, EDGE_T, EDGE_B = the real edges.
EX, DY = 1.0, 0.04; EDGE_L, EDGE_R, EDGE_T, EDGE_B = -EX, W+EX, DY, H+DY
XL, XR, Y0, P = 10.5, 35.9, 1.905, 2.54                 # ESP32 pin rows, 25.4 mm apart (checked on my old board)
LEFT  = ['3V3','3V3','RST','4','5','6','7','15','16','17','18','8','3','46','9','10','11','12','13','14','5V','GND']     # antenna up, read from my photo
RIGHT = ['GND','TX','RX','1','2','42','41','40','39','38','37','36','35','0','45','48','47','21','20','19','GND','GND']
ESP = {'3V3':'3V3','5V':'5V_ESP','GND':'GND','4':'LED_3V','5':'LCD_DIN','6':'LCD_CLK','7':'LCD_CS','15':'LCD_DC','16':'LCD_RST','17':'LCD_BL',
       '8':'V_SENSE','9':'PIR','10':'SD_CS','11':'SD_MOSI','12':'SD_CLK','13':'SD_MISO',
       '42':'MIC_SCK','41':'MIC_WS','40':'MIC_SD','38':'I2S_LRC','48':'MUTE','47':'I2S_BCLK','21':'I2S_DIN',
       '1':'BT_BCLK','2':'BT_LRC','39':'BT_DIN'}
def esp_pads():
    r=[]
    for i,n in enumerate(LEFT):  r.append((f'L{i+1}',XL,Y0+P*i,n,ESP.get(n,'')))
    for i,n in enumerate(RIGHT): r.append((f'R{i+1}',XR,Y0+P*i,n,ESP.get(n,'')))
    return r
# Amp (Adafruit 3006 outline, my old HW-792 matches): turned so its 7 pins are on the left, speaker pads on the right
AL, AT, AW, AH = 26.4, 81.7, 19.05, 17.78
def amp_pads():
    names=[('LRC','I2S_LRC'),('BCLK','I2S_BCLK'),('DIN','I2S_DIN'),('GAIN',''),('SD','AMP_ON'),('GND','GND'),('VIN','5V_AMP')]
    r=[(str(i+1),AL+2.54,AT+1.27+P*i,n,net) for i,(n,net) in enumerate(names)]
    return r+[('8',AL+15.494,AT+7.09,'OUT-','SPK_N'),('9',AL+15.494,AT+10.59,'OUT+','SPK_P')]
# Mini SD module, label side up, pins on top (measured on my photo)
SL, ST, SW, SH = 0.6, 58.4, 17.7, 17.2
def sd_pads():
    return [(str(i+1),SL+3.04+P*i,ST+1.15,n,net) for i,(n,net) in enumerate([('3v3','3V3'),('CS','SD_CS'),('MOSI','SD_MOSI'),('CLK','SD_CLK'),('MISO','SD_MISO'),('GND','GND')])]
KL='/usr/share/kicad/footprints/'
CAP='CP_Radial_D8.0mm_P3.50mm'; DISC='C_Disc_D5.0mm_W2.5mm_P5.00mm'; RES='R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
# ref, library, footprint, x, y (pad 1), rotation, {pad: net}, value, plain name, height above the board in mm (with plug, if it has one)
LIB=[
 ('J1','TerminalBlock','TerminalBlock_bornier-2_P5.08mm',4.5,91.4,270,{'1':'5V','2':'GND'},'5V IN','Power in',10.5),
 ('J2','Connector_JST','JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical',40.2,58.7,0,{'1':'SPK_OUT','2':'SPK_N'},'SPEAKER','Speaker socket',8.5),
 ('J3','Connector_JST','JST_XH_B5B-XH-A_1x05_P2.50mm_Vertical',22.3,71.0,90,{'1':'5V_LED','2':'5V_LED','3':'LED_DIN','4':'GND','5':'GND'},'LED STRIP','LED strip socket',10),
 ('J4','Connector_JST','JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical',3.9,34.97,270,{'1':'5V_ESP','2':'PIR','3':'GND'},'MOTION','Motion sensor socket',10),
 ('J5','Connector_JST','JST_XH_B8B-XH-A_1x08_P2.50mm_Vertical',3.9,7.07,270,{'1':'3V3','2':'GND','3':'LCD_DIN','4':'LCD_CLK','5':'LCD_CS','6':'LCD_DC','7':'LCD_RST','8':'LCD_BL'},'SCREEN','Screen socket',10),
 ('J6','Connector_JST','JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical',42.1,22.1,90,{'6':'3V3','5':'GND','4':'MIC_SCK','3':'MIC_WS','2':'MIC_SD','1':'GND'},'MIC','Microphone socket',10),
 ('J7','Connector_PinHeader_2.54mm','PinHeader_1x05_P2.54mm_Vertical',29.9,62.0,0,{'1':'5V_ESP','2':'GND','3':'BT_BCLK','4':'BT_LRC','5':'BT_DIN'},'BLUETOOTH LATER','Empty holes for a Bluetooth helper',0),
 ('C1','Capacitor_THT',CAP,4.4,46.0,270,{'1':'5V_ESP','2':'GND'},'470uF 16V','ESP32 supply capacitor',12.5),
 ('C2','Capacitor_THT',CAP,19.95,94.9,0,{'1':'5V_AMP','2':'GND'},'470uF 16V','Amp supply capacitor',12.5),
 ('C3','Capacitor_THT',CAP,16.65,81.6,0,{'1':'5V_LED','2':'GND'},'470uF 16V','LED supply capacitor',12.5),
 ('C4','Capacitor_THT',CAP,41.2,78.25,90,{'1':'SPK_P','2':'SPK_MID'},'470uF 16V','Speaker guard 1',12.5),
 ('C5','Capacitor_THT',CAP,41.2,65.75,270,{'1':'SPK_OUT','2':'SPK_MID'},'470uF 16V','Speaker guard 2',12.5),
 ('C7','Capacitor_THT',DISC,25.6,9.0,0,{'1':'5V_ESP','2':'GND'},'100nF','LED chip noise filter',6),
 ('C8','Capacitor_THT',DISC,13.4,35.6,0,{'1':'V_SENSE','2':'GND'},'100nF','Supply sensor filter',6),
 ('C9','Capacitor_THT',DISC,4.6,65.4,0,{'1':'3V3','2':'GND'},'100nF','SD card noise filter',6),
 ('U2','Package_DIP','DIP-14_W7.62mm',14.6,9.0,0,{'1':'GND','2':'LED_3V','3':'LED_5V','4':'GND','5':'GND','6':'','7':'GND','8':'','9':'GND','10':'GND','11':'','12':'GND','13':'GND','14':'5V_ESP'},'74AHCT125','LED signal booster',9),
 ('R1','Resistor_THT',RES,44.1,96.6,180,{'1':'GND','2':'AMP_ON'},'10k','Keeps the amp off at start',2.6),
 ('R2','Resistor_THT',RES,26.0,13.6,270,{'1':'LED_5V','2':'LED_DIN'},'1k','LED signal resistor',2.6),
 ('R3','Resistor_THT',RES,29.4,13.6,270,{'1':'LED_5V','2':'LED_DIN'},'1k','LED signal resistor',2.6),
 ('R4','Resistor_THT',RES,23.56,29.0,180,{'1':'5V_ESP','2':'V_SENSE'},'10k','Supply sensor',2.6),
 ('R5','Resistor_THT',RES,23.56,32.3,180,{'1':'GND','2':'V_SENSE'},'10k','Supply sensor',2.6),
 ('R6','Resistor_THT',RES,39.0,55.2,90,{'1':'SPK_OUT','2':'SPK_N'},'10k','Settles the speaker guards',2.6),
 ('R7','Resistor_THT',RES,13.4,4.4,0,{'1':'LED_3V','2':'GND'},'10k','Keeps the lights off at start',2.6),
 ('R8','Resistor_THT',RES,39.0,30.2,270,{'1':'MUTE','2':'AMP_ON'},'1k','Protects the amp when only USB is on',2.6),
 ('D1','Diode_THT','D_DO-15_P12.70mm_Horizontal',3.5,69.5,0,{'1':'5V','2':'GND'},'P6KE6.8A','Over-voltage guard',4),
 ('TP1','TestPoint','TestPoint_THTPad_D2.0mm_Drill1.0mm',37.8,72.0,0,{'1':'SPK_P'},'AMP TEST','Amp test point',0),
 ('TP2','TestPoint','TestPoint_THTPad_D2.0mm_Drill1.0mm',44.6,72.0,0,{'1':'SPK_N'},'AMP TEST','Amp test point',0),
]
# resettable fuses RUEF090: 5.1 mm between legs, stands 12.2 mm tall
FUSE=[('F5',10.7,88.0,{'1':'5V','2':'5V_ESP'},'ESP32 fuse'),('F1',10.7,91.6,{'1':'5V','2':'5V_AMP'},'Amp fuse'),('F2',2.2,80.4,{'1':'5V','2':'5V_LED'},'LED fuse'),('F3',2.2,83.75,{'1':'5V','2':'5V_LED'},'LED fuse'),('F4',2.2,87.1,{'1':'5V','2':'5V_LED'},'LED fuse')]
HOLES=[]      # no screw holes: the board stands upright on its bottom edge (my decision, 26 Dec)

# ---- JLCPCB assembly: part name -> (places, drawing name, JLCPCB number, pins). All in stock on 26 Dec 2026.
# J1 must be the slim KF127: the KF128 presses against fuse F1.
JLC={
 '470uF 16V 8x12 105C':(['C1','C2','C3','C4','C5'],'CAP-TH_D8.0xL12.0-P3.50','C2943989',2),
 '100nF 50V X7R':(['C7','C8','C9'],'CAP-TH_P5.00','C342794',2),
 'P6KE6.8A':(['D1'],'DO-15','C409413',2),
 'RUEF090':(['F1','F2','F3','F4','F5'],'FUSE-TH_P5.10','C469000',2),
 'KF127-5.08-2P':(['J1'],'CONN-TH_P5.08_2P','C474906',2),
 'B2B-PH-K-S(LF)(SN)':(['J2'],'JST-PH-2P','C131337',2),
 'B5B-XH-A(LF)(SN)':(['J3'],'JST-XH-5P','C157991',5),
 'B3B-XH-A(LF)(SN)':(['J4'],'JST-XH-3P','C144394',3),
 'B8B-XH-A(LF)(SN)':(['J5'],'JST-XH-8P','C157972',8),
 'B6B-XH-A(LF)(SN)':(['J6'],'JST-XH-6P','C144397',6),
 '10k 1/4W 1%':(['R1','R4','R5','R6','R7'],'RES-TH_D2.4xL6.3-P10.16','C2649453',2),
 '1k 1/4W 1%':(['R2','R3','R8'],'RES-TH_D2.4xL6.3-P10.16','C3424075',2),
 'SN74AHCT125N':(['U2'],'DIP-14','C354152',14),
 'Female header 1x22 2.54':(['H1','H2'],'HDR-TH_1x22-P2.54-F','C41376161',22),
 'Female header 1x7 2.54':(['H3'],'HDR-TH_1x07-P2.54-F','C2932672',7),
 'Female header 1x6 2.54':(['H4'],'HDR-TH_1x06-P2.54-F','C40877',6),
}
# Extra turn, because JLCPCB's own drawing of these four parts is turned (seen in their preview, 26 Dec 2026)
JLC_TURN={'U2':270,'J2':180,'J3':180,'J5':180}
SOCKETS={'U1':'C41376161 x2','U3':'C2932672','U4':'C40877'}   # female strips the modules plug into
