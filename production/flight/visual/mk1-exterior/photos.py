"""Disposable capture rig for fresh comparisons of saved H01 and V1.
Run in background Blender -- series width samples view ... . Use name@frame for a pose,
+ for tanks, ~ for overcast, ^ for raking light, ! for an empty chute cup.
Only writes render evidence. No camera, lights or render options saved to the aircraft.
"""
import bpy,sys,hashlib,json,math,time,re
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from pathlib import Path
C=Path(__file__).resolve().parent
E=C.parents[3]/'.research'/'mk1-exterior'
source=Path(bpy.data.filepath).resolve()
assert source.is_relative_to(E) and bpy.app.background
sys.path.insert(0,str(C))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=sha(source)
s=bpy.context.scene
layer=bpy.context.view_layer
root=s.objects['TJ • Root']
assert s.frame_current==1 and s.frame_end==673
label,width,ns,*jobs=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch(r'[a-zA-Z0-9_-]+',label)
out=E/'proofs'/label
out.mkdir(exist_ok=True,parents=True)
# target in aircraft space, outward direction, field width, lens, aspect, frame, camera roll
shots={
 'pastTankL':((-3.096,1.818,1.77),(-.148,1.,-.138),3.659,187,2.706,337,-1.53),
 'pastTankR':((-3.096,-1.818,1.77),(-.148,-1.,-.138),3.659,187,2.706,337,1.53),
 'pastInnerL':((-2.894,1.81,1.709),(-.051,-1.,.04),2.91,6.51,2.39,337,1.98),
 'pastInnerR':((-2.894,-1.81,1.709),(-.051,1.,.04),2.91,6.51,2.39,337,-1.98),
 'blue84': ((1.09915,-.80434,2.32718),(.26858,.61424,.74201),14.76486,640,1.77778,337,18.33575),
 'sunDetail': ((-2.648,-2.119,1.49),(.00131,.05595,-.99843),5.605,1519,2.1137,337,180.08593),
 'splitUpper': ((-4.108,-2.153,1.938),(.26858,.61424,.74201),4.926,439,1.01,337,18.33575),
 'skyline': ((-3.107,.1,1.89),(-1,.015,.166),9.122,421,3.25,337,0),
 'paleL': ((-4.198,2.148,1.923),(-.648,.258,.832),1.979,271,1.887,337,-1),
 'paleR': ((-4.198,-2.148,1.923),(-.648,-.258,.832),1.979,271,1.887,337,1),
 'flatRoll': ((-.08367,-.26057,1.69054),(-.07687,.25046,-.96507),15.6705,610,1.51156,337,18.66399),
 'dasRoll': ((-.11195,.31024,2.05667),(.04339,.47753,-.87754),15.30523,450,1.66945,337,168.00861),
 'raisedL': ((-3.410,2.297,1.820),(-.300,.156,-.937),3.97,207,1.756,337,5.1),
 'raisedR': ((-3.410,-2.297,1.820),(-.300,-.156,-.937),3.97,207,1.756,337,-5.1),
 'shellsL': ((-3.445,2.39,1.819),(-.841,.482,-.454),3.11,142,1.735,337,3.55),
 'shellsR': ((-3.445,-2.39,1.819),(-.841,-.482,-.454),3.11,142,1.735,337,-3.55),
 'innL': ((-3.988,1.849,1.868),(-.214,.85,-.604),1.39,153,1.84,337,.7),
 'innR': ((-3.988,-1.849,1.868),(-.214,-.85,-.604),1.39,153,1.84,337,-.7),
 'outL': ((-4.06,2.849,1.793),(-.122,.87,-.62),1.35,187,1.815,337,.6),
 'outR': ((-4.06,-2.849,1.793),(-.122,-.87,-.62),1.35,187,1.815,337,-.6),
 'ladderL': ((-3.342,2.318,1.638),(.735,.628,-.24),4.03,244,2.084,337,3.7),
 'ladderR': ((-3.342,-2.318,1.638),(.735,-.628,-.24),4.03,244,2.084,337,-3.7),
 'webSun': ((-3.65,-2.61,1.800),(.00131,.05595,-.99843),4.523,369,1.885,337,180.08593),
 'lowTail': ((-3.106,0,1.802),(-1,0,-.081),9.23,242,3.08,337,0),
 'slimBack': ((-3.451,-2.65,1.88),(-.988,-.062,-.127),3.036,232,2.685,337,2.48),
 'endBelowL': ((-4.908,.798,1.907),(-.943,.176,-.371),1.61,137,1.626,337,0),
 'grilleR': ((-4.908,-.798,1.907),(-.943,-.176,-.371),1.61,137,1.626,337,0),
 'grilleBack': ((-4.92,0,1.787),(-1,.013,-.101),3.08,189,2.87,337,0),
 'wingPort': ((-3.585,3.3,1.89),(0,0,1),2.805,215,1.54,337,0),
 'wingStar': ((-3.585,-3.3,1.89),(0,0,-1),2.805,215,1.54,337,0),
 'bank23': ((-3.745,2.434,2.017),(-.04837,-.26891,.96195),4.911,446,1.252,337,11.02218),
 'aeroPlan': ((-.09679,.01912,1.892),(-.04837,-.26891,.96195),16.53662,560,1.5,337,11.02218),
 'practice': ((-.70842,-1.08051,2.00853),(.1076,-.08185,.99082),24.9665,550,1.5019,337,-53.38514),
 'lowPlan': ((1.13254,-1.53956,1.45845),(.00131,.05595,-.99843),15.86243,537,1.77778,337,180.08593),
 'rollPlan': ((-.15855,-.38357,1.40624),(-.18073,.47192,-.86292),14.31539,412,1.5233,337,28.8206),
 'stripL': ((-3.705,2.61,1.955),(-.67,.26,.70),4.44,186,1.71,337,1.5),
 'stripR': ((-3.705,-2.61,1.955),(-.67,-.26,.70),4.44,186,1.71,337,-1.5),
 'stripLow': ((-3.71,2.59,1.947),(-.622,.34,-.717),4.52,207,1.711,337,0),
 'joinL': ((-4.525,1.034,2.08),(-.18,.772,.636),2.17,139,1.64,337,0),
 'joinR': ((-4.525,-1.034,2.08),(-.18,-.772,.636),2.17,139,1.64,337,0),
 'pointL': ((-4.002,3.86,1.840),(.26,.652,.72),1.937,160,1.942,337,0),
 'pointR': ((-4.002,-3.86,1.840),(.26,-.652,.72),1.937,160,1.942,337,0),
 'seeRear': ((-3.20,0,2.52),(-1,0,.234),9.151,259,2.8,337,0),
 'seeLower': ((-3.102,0,1.55),(-1,0,-.232),9.151,259,2.8,337,0),
 'seeHalf': ((-3.127,.26,1.922),(-.73,.631,.423),10.44,172,1.97,337,.1),
 'finRun':((-4.36438,.0358,2.4847),(.75645,.65282,-.04013),2.87199,334,2.35294,337,3.1617),
 'finPaint':((-4.06354,.14224,2.53189),(.54481,.83694,-.05199),2.75882,334,3.47284,337,2.3888),
 'finFly':((-4.24046,-.37136,2.43207),(.18777,-.9817,.03188),4.79937,334,3.88095,337,-2.712),
 'aftHorizon':((-3.931,.188,2.606),(.209,1,.093),3.237,334,2.83,337,-1.04),
 'browL':((-2.822,.034,2.683),(1,.472,.316),1.465,163,1.651,1,0),
 'browR':((-2.822,-.034,2.683),(1,-.472,.316),1.465,163,1.651,1,0),
 'browN':((-2.807,0,2.691),(1,.021,.217),1.707,187,1.873,1,0),
 'backFairL':((-4.764,.199,2.644),(-.172,1,.25),2.708,222,2.46,1,-1.23),
 'backFairR':((-4.764,-.199,2.644),(-.172,-1,.25),2.708,222,2.46,1,1.23),
 'finLipL':((-3.67,.28,2.64),(-.694,1,.108),.945,196,1.635,1,-.3),
 'finLipR':((-3.67,-.28,2.64),(-.694,-1,.108),.945,196,1.635,1,.3),
 'taperL':((-4.794,.687,2.138),(-.53,1,.378),1.083,224,1.74,1,-2.2),
 'taperR':((-4.794,-.687,2.138),(-.53,-1,.378),1.083,224,1.74,1,2.2),
 'peakL':((-2.623,.67,2.395),(.414,.787,.587),.987,188,1.61,337,-3.67),
 'peakR':((-2.623,-.67,2.395),(.414,-.787,.587),.987,188,1.61,337,3.67),
 'fortyEight':((-4.0609,-.30768,2.61755),(.75645,.65282,-.04013),5.1234,187.22817,2.48252,337,3.1617),
 'fourLeft':((-3.96946,.07398,2.41886),(.54481,.83694,-.05199),3.23395,284.92891,3.19697,337,2.3888),
 'fourRight':((-3.98256,-.32188,2.43667),(.18777,-.9817,.03188),6.50127,246.56545,2.27381,337,-2.712),
 'lampStripL':((-4.858,.696,2.105),(-.686,1,.507),.719,314,2.176,1,-1.618),
 'lampStripR':((-4.858,-.696,2.105),(-.686,-1,.507),.719,314,2.176,1,1.618),
 'chineL':((-3.322,.677,2.359),(-.85,1,.597),2.765,188,1.933,337,-4),
 'chineR':((-3.322,-.677,2.359),(-.85,-1,.597),2.765,188,1.933,337,4),
 'dorsalFair':((-3.592,.062,2.53),(.862,.021,1),4.182,198,1.576,337,-5),
 'slotGlance':((-4.571,.318,2.514),(-.768,1,.614),2.534,244,1.613,601,0),
 'taxiplate':((-3.97803,-.44683,3.14971),(-.08330,-.99516,.0522),6.96038,324,1.79198,601,-.4387),
 'doorplate':((-4.88717,-.74101,2.68189),(-.58668,-.79342,.16216),4.68495,324,1.69283,601,1.6518),
 'rimplate':((-4.819,0,2.56),(-.96,-.287,.012),4.131,326,1.875,601,-2.18),
 'slotonly':((-4.46469,-.82316,2.57244),(.41002,-.9075,.09121),1.02544,296,1.35983,601,-8.7605),
 'slotmid':((-4.4826,-.74918,2.59035),(.19129,-.98095,-.03396),.95312,296,1.35983,601,-7.1135),
 'slotL':((-4.4826,.74918,2.59035),(.19129,.98095,-.03396),.95312,296,1.35983,601,7.1135),
 'coverL':((-4.57619,.54261,2.33717),(-.73269,.66515,.144),1.55665,318,1.24706,1,-5.9534),
 'coverR':((-4.57619,-.54261,2.33717),(-.73269,-.66515,.144),1.55665,318,1.24706,1,5.9534),
 'silverR':((-4.625,-.631,2.516),(.084,-1,.02),1.078,264,1.50,601,-9.04),
 'silverL':((-4.625,.631,2.516),(.084,1,.02),1.078,264,1.50,601,9.04),
 'troughR':((-4.671,-.53,2.401),(-.175,-1,.484),1.032,218,1.678,601,-3.04),
 'troughL':((-4.671,.53,2.401),(-.175,1,.484),1.032,218,1.678,601,3.04),
 'edgeonR':((-4.638,-.622,2.516),(-.851,-.60,.242),1.379,264,1.41,601,0),
 'edgeonL':((-4.638,.622,2.516),(-.851,.60,.242),1.379,264,1.41,601,0),
 'rimR':((-4.404,-.615,2.49),(.701,-.769,.313),1.070,210,1.417,601,0),
 'rimL':((-4.404,.615,2.49),(.701,.769,.313),1.070,210,1.417,601,0),
 'returnface':((-4.594,-.708,2.716),(-1,-.34,.297),1.13,143,1.24,601,0),
 'aftlanding':((-4.741,-.22,2.47),(-.648,-1,.024),3.878,322,1.80,601,-4.2),
 'afttake':((-4.683,.41,2.449),(-.47,.917,.927),2.684,264,1.64,337,-14.16),
 'closedmark':((-4.702,-.524,2.352),(.109,-1,.089),1.83,410,1.64,337,-1.28),
 'runstance': ((-1.54,-.07,.843),(.963,-.270,.011),4.10,345,2.105,1,-1.47),
 'trackwidth': ((-1.54,0,.907),(.999,.010,.012),3.677,184,1.958,1,-1.44),
 'turnstance':((-1.54,.0,.843),(.994,-.113,.024),3.73,252,1.976,1,-1.49),
 'fullstance':((-1.54,0,2.162),(1,.008,.043),9.964,202,1.788,1,-1.44),
 'stanceRear':((-1.54,0,.890),(-.765,.643,.052),3.013,262,2.035,1,.99),
 'pavement': ((-1.468,0,.885),(-.766,.645,.061),3.104,398,2.074,1,1.2),
 'apron':((-1.086,.065,.972),(.807,-.572,.012),3.601,334,2.046,1,-1.3),
 'bogieL': ((-1.494,1.241,.79),(-.746,.672,.038),1.487,392,1.21,1,0),
 'bogieR': ((-1.494,-1.241,.79),(-.746,-.672,.038),1.487,392,1.21,1,0),
 'discL': ((-1.536,1.383,.624),(-.132,.99,.077),.947,159,1.13,1,-2),
 'discR': ((-1.536,-1.383,.624),(-.132,-.99,.077),.947,159,1.13,1,2),
 'innerL': ((-1.507,1.042,.767),(-.635,-.770,.051),1.271,155,1.36,1,.67),
 'innerR': ((-1.507,-1.042,.767),(-.635,.770,.051),1.271,155,1.36,1,-.67),
 'clampL': ((-1.34,1.102,.87),(.875,.43,.022),1.412,305,1.36,1,.74),
 'clampR': ((-1.34,-1.102,.87),(.875,-.43,.022),1.412,305,1.36,1,-.74),
 'heelL': ((-1.39,1.087,.862),(.79,-.64,.08),1.244,254,1.20,1,0),
 'heelR': ((-1.39,-1.087,.862),(.79,.64,.08),1.244,254,1.20,1,0),
 'backLeg': ((-1.341,.902,1.122),(-.997,.177,-.18),1.431,102,1.34,1,-2),
 'lowerpair':((-1.373,0,.919),(-1,-.043,.061),4.187,409,2.46,1,0),
 'foldL': ((-1.937,1.051,1.203),(-.532,.718,-.392),2.329,196,1.411,282,1.37),
 'foldR': ((-1.937,-1.051,1.203),(-.532,-.718,-.392),2.329,196,1.411,282,-1.37),
 'linkbackR': ((-1.422,-1.094,.731),(-.42,.913,-.129),.975,136,1.47,1,-1.6),
 'linkbackL': ((-1.422,1.094,.731),(-.42,-.913,-.129),.975,136,1.47,1,1.6),
 'padL': ((-1.446,1.125,.819),(.816,.579,-.024),1.115,265,1.148,1,-.34),
 'padR': ((-1.446,-1.125,.819),(.816,-.579,-.024),1.115,265,1.148,1,.34),
 'sidewell': ((-1.340,1.12,1.298),(-.076,.841,-.48),1.71,215,1.67,1,0),
 'swingR': ((-1.834,-.819,1.082),(.136,-1,-.795),3.25,206,1.562,241,-.68),
 'swingL': ((-1.834,.819,1.082),(.136,1,-.795),3.25,206,1.562,241,.68),
 'travelL': ((3.021,.02,.982),(.226,1,-.677),3.29,232,1.421,241,0),
 'travelR': ((3.021,-.02,.982),(.226,-1,-.677),3.29,232,1.421,241,0),
 'clearL': ((3.033,.0,.992),(-.071,1,-.131),2.987,225,1.29,241,0),
 'clearR': ((3.033,.0,.992),(-.071,-1,-.131),2.987,225,1.29,241,0),
 'yokeL':((2.507,.044,1.088),(-.04,1,-.073),1.154,326,1.512,1,-1.4),
 'yokeR':((2.507,-.044,1.088),(-.04,-1,-.073),1.154,326,1.512,1,1.4),
 'lift':((2.549,.046,.676),(.174,1,.078),1.65,345,1.32,241,3.5),
 'shine':((2.648,.061,.952),(.86,.451,-.103),.939,285,1.4,1,-2),
 'noseAft':((2.591,0,.89),(-.78,.56,-.12),1.942,248,1.513,1,-1.4),
 'tightL':((2.62,.071,.709),(-.125,.972,-.113),.674,135,1.508,1,-1.4),
 'tightR':((2.62,-.071,.709),(-.125,-.972,-.113),.674,135,1.508,1,1.4),
 'foretyre':((2.688,.127,.449),(.122,1,.006),.782,175,1.355,1,-2.1),
 'tuck':((2.985,.069,1.296),(.03,1,-.658),2.48,252,1.626,282,1.9),
 'tuckR':((2.985,-.069,1.296),(.03,-1,-.658),2.48,252,1.626,282,-1.9),
 'studL':((1.878,0,1.396),(.102,.9,-.486),1.319,167,1.794,337,0),
 'studR':((1.878,0,1.396),(.102,-.9,-.486),1.319,167,1.794,337,0),
 'chinRim':((4.475,0,1.467),(.167,.967,-.552),.896,128,1.86,337,0),
 'linkL':((-1.335,.963,.868),(.527,.94,-.236),1.299,180,1.51,1,0),
 'linkR':((-1.335,-.963,.868),(.527,-.94,-.236),1.299,180,1.51,1,0),
 'chin': ((3.683,0,1.476),(0,0,-1),3.563,282,2.32,337,0),
 'row': ((-1.423,0,1.348),(.113,.238,-1),1.864,212,2.028,337,0),
 'grille': ((-4.845,-.568,1.752),(.206,-.559,-1),1.444,191,1.86,337,-5),
 'grilleL': ((-4.845,.568,1.752),(.206,.559,-1),1.444,191,1.86,337,5),
 'tankL': ((-1.301,1.872,1.544),(.02,1,.018),3.974,237,1.921,565,-4.1),
 'tankR': ((-1.301,-1.872,1.544),(.08,-1,-.006),3.974,237,1.921,565,3),
 'tarmac': ((.15,0,2.21),(.607,-1,.103),15.35,96,2.13,1,0),
 'taxi': ((.04,0,2.12),(.889,.645,.021),13.49,143,2.029,145,0),
 'spread': ((-3.71,0,2.178),(-1,-.032,-.021),10.506,512,2.03,601,.37),
 'front': ((-1.54,0,.912),(1,.010,.011),4.275,1480,2.43,1,-1.48),
 'frontlong': ((-1.54,0,.960),(1,0,.035),4.04,425,1.95,1,0),
 'face': ((-.07,0,2.414),(1,.010,.008),10.15,1280,2.036,1,-1.48),
 'returnR': ((-1.32,-.951,.867),(.958,-.285,.018),2.013,780,1.59,1,-.7),
 'returnL': ((-1.32,.951,.867),(.958,.285,.018),2.013,780,1.59,1,.7),
 'running': ((-1.34,-.43,1.076),(.915,-.438,-.083),4.43,533,1.910,565,-6),
 'profileR': ((-1.274,-1.1,.904),(.03,-1,-.031),2.25,220,1.49,1,0),
 'profileL': ((-1.274,1.1,.904),(.03,1,-.031),2.25,220,1.49,1,0),
 'lowR': ((-1.526,-.49,1.496),(.31,-.85,-.57),3.14,135,1.64,337,0),
 'lowL': ((-1.526,.49,1.496),(.31,.85,-.57),3.14,135,1.64,337,0),
 'sweep': ((-1.33,0,1.42),(.26,-.32,-1),3.42,168,1.34,319,0),
 'well': ((-1.38,0,1.468),(0,0,-1),2.84,315,1.26,337,0),
 'floor': ((-2.91,0,1.405),(0,0,-1),6.14,340,2.44,337,0),
 'vents': ((-4.35,-.14,1.511),(.36,-.42,-1),2.96,190,1.36,337,0),
 'belly': ((.24,0,1.588),(0,0,-1),15.09,433,1.50,337,1.6),
 'under': ((-.05,0,1.84),(.19,-.529,-1),15.13,125,1.81,337,0),
 'lamps': ((2.638,-.055,.937),(.721,-.692,-.352),2.66,395,1.46,565,-7.3),
 'stems': ((2.713,0,.680),(1,.01,.011),.66,256,.656,1,0),
 'stemsQ': ((2.713,0,.708),(1,.54,.011),.895,256,1.17,1,0),
 'stemBack': ((2.692,.0,.706),(-1,-.255,-.04),.796,184,1.11,1,0),
 'lamphead': ((2.724,0,.974),(1,-.115,.011),.92,170,1.5,1,0),
 'lampface': ((2.724,0,1.0),(1,.41,-.006),.78,139,1.52,565,0),
 'leg': ((2.524,-.025,.966),(.058,1,-.024),2.007,302,1.305,1,0),
 'noseL': ((4.56,.34,1.92),(.095,1,-.109),2.63,280,1.83,1,0),
 'noseR': ((4.56,-.34,1.92),(.095,-1,-.109),2.63,280,1.83,1,0),
 'headL': ((4.502,.422,1.978),(.26,1,-.184),1.247,129,1.47,1,0),
 'headR': ((4.502,-.422,1.978),(.26,-1,-.184),1.247,129,1.47,1,0),
 'sillR': ((2.795,-.482,2.43),(.083,-1,.081),2.78,262,1.932,1,0),
 'sillL': ((2.795,.482,2.43),(.083,1,.081),2.78,262,1.932,1,0),
 'shoulder': ((2.32,-.512,2.363),(.303,-1,.151),3.216,171,1.848,1,0),
 'canopy': ((2.907,-.305,2.73),(.492,-1,.323),4.39,141,1.68,73,0),
 'brakeR': ((-4.661,-.552,2.44),(-.475,-1,.474),1.91,263,1.576,601,0),
 'brakeL': ((-4.661,.552,2.44),(-.475,1,.474),1.91,263,1.576,601,0),
 'holeR': ((-4.604,-.522,2.391),(-.86,-.89,.538),1.112,181,1.305,601,0),
 'flush': ((-4.693,-.561,2.396),(-.076,-1,.506),2.12,234,1.61,337,0),
 'rear': ((-4.842,0,2.461),(-1,-.062,.159),3.80,275,1.96,601,0),
 'tail': ((-5.922,-.083,2.407),(-.79,-.721,.08),2.074,146,1.617,601,0),
 'cup': ((-6.357,0,2.645),(-1,.057,.049),.983,160,1.495,1,0),
 'cap': ((-6.31,-.022,2.585),(-.522,-1,.169),1.248,130,1.72,1,0),
 'skinR': ((-1.61,-2.023,1.934),(.19,-.52,1),4.841,153,1.75,337,0),
 'skinL': ((-1.61,2.023,1.934),(.19,.52,1),4.841,153,1.75,337,0),
 'top': ((0,0,2),(0,0,1),14.98,394,1.5,337,0),
 'runR': ((.125,0,2.052),(.387,-1,.095),15.85,110,2.25,1,0),
 'runL': ((.125,0,2.052),(.387,1,.095),15.85,110,2.25,1,0),
 'sideR': ((.125,0,2.09),(0,-1,0),15.48,480,2.826,1,0),
 'sideL': ((.125,0,2.09),(0,1,0),15.48,480,2.826,1,0),
 'bank': ((-.317,0,2.14),(.49,-.68,.69),14.91,103,1.827,337,-15),
 'seven': ((-.501,0,2.03),(-.787,.764,.273),14.898,112,1.896,601,-2.95),
 'tailR': ((-4.75, -0.18, 3.129), (-0.085, -1, 0.12), 5.29, 318, 1.49, 601, 0),
 'tailL': ((-4.75, 0.18, 3.129), (-0.085, 1, 0.12), 5.29, 318, 1.49, 601, 0),
 'paintR': ((2.84, -0.468, 2.12), (0.062, -1, -0.038), 4.28, 305, 2.01, 1, 0),
 'paintL': ((2.84, 0.468, 2.12), (0.062, 1, -0.038), 4.28, 305, 2.01, 1, 0),
 'edgeR': ((1.801, -0.546, 2.352), (0.145, -1, 0.083), 2.19, 229, 2.08, 1, 0),
 'edgeL': ((1.801, 0.546, 2.352), (0.145, 1, 0.083), 2.19, 229, 2.08, 1, 0),
 'cheek': ((4.162, 0.448, 1.892), (0.082, 1, -0.016), 1.49, 224, 1.85, 1, 0),
 'closeR': ((2.642, -0.082, 0.864), (-0.11, -1, 0.031), 2.07, 199, 1.44, 1, 0),
 'closeL': ((2.642, 0.082, 0.864), (-0.11, 1, 0.031), 2.07, 199, 1.44, 1, 0),
 'set': ((-0.97, 0, 1.965), (-0.819, -0.619, -0.031), 13.16, 285, 2.016, 289, -13),
 'turn': ((-0.97, 0, 1.965), (-0.819, -0.619, -0.031), 13.16, 285, 2.016, 313, -13),
 'fold': ((-0.97, 0, 1.965), (-0.819, -0.619, -0.031), 13.16, 285, 2.016, 337, -13),
 'cross': ((-0.8, 0, 1.27), (0.32, -0.57, -1), 7.55, 165, 1.58, 273, -3),
 'crossL': ((-0.8, 0, 1.27), (0.32, 0.57, -1), 7.55, 165, 1.58, 273, 3),
 'gates':((-1.14,0,1.42),(.014,-.015,-1),4.91,310,2.07,337,.8),
 'abdomen':((-.73,.0,1.4),(0,0,-1),7.45,312,2.72,337,0),
 'backA':((-4.04,.28,2.512),(.145,1,.405),5.85,236,1.82,337,-4),
 'backB':((-4.04,-.28,2.512),(.145,-1,.405),5.85,236,1.82,337,4),
 'dorsal':((-3.3,0,2.59),(.883,.32,.351),3.18,140,1.78,337,1),
 'keel':((2.967,0,1.404),(.03,-.01,-1),4.92,316,2.42,337,0),
 'track':((-.75,0,1.525),(-.004,-.012,-1),14.77,480,1.85,337,1.25),
 'poster':((-.1,.27,2.21),(-.25,1,.17),15.36,260,2.18,337,3.4),
 'axle':((-1.11,-.86,.97),(.524,-1,.014),2.86,184,1.80,1,-1),
 'axleL':((-1.11,.86,.97),(.524,1,.014),2.86,184,1.80,1,1),
 'outer':((-1.664,2.45,1.756),(.027,1,-.11),5.31,195,2.4,337,-.3),
 'outerR':((-1.664,-2.45,1.756),(.027,-1,-.11),5.31,195,2.4,337,.3),
 'seatL':((-1.073,.79,1.2),(.85,.44,-.326),2.65,170,1.5,1,0),
 'seatR':((-1.073,-.79,1.2),(.85,-.44,-.326),2.65,170,1.5,1,0),
 'ribL':((-4.91,.57,2.29),(-.555,.9,.22),1.37,215,1.6,601,0),
 'ribR':((-4.91,-.57,2.29),(-.555,-.9,.22),1.37,215,1.6,601,0),
}
def pose(t,eye,distance,roll=0):
    n=V(eye).normalized()
    up=V((0,-1,0)) if n.z<-.999 else V((0,1,0)) if n.z>.999 else V((0,0,1))
    u=up.cross(n).normalized()
    rot=M((u,n.cross(u),n)).transposed().to_quaternion()@Q((0,0,1),math.radians(roll))
    return M.Translation(V(t)+n*distance)@rot.to_matrix().to_4x4()
def new(name,data):
    o=bpy.data.objects.new(name,data)
    s.collection.objects.link(o)
    o.parent=root
    return o
r=s.render
r.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=int(ns)
s.cycles.seed=49
s.cycles.use_animated_seed=False
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.040 if int(ns)<12 else .016
s.cycles.max_bounces=6
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=3
s.cycles.sample_clamp_indirect=5
r.resolution_percentage=100
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.film_transparent=r.use_stamp=r.use_motion_blur=False
r.use_persistent_data=True
r.pixel_aspect_x=r.pixel_aspect_y=1.
for o in s.objects:
    if o.type=='LIGHT':o.hide_render=True
bpy.data.collections['Review • Horizon and fill'].hide_render=True
s.objects['Studio • matte sweep'].hide_render=True
s.world=bpy.data.worlds['Studio • cool horizon']
w=s.world.node_tree.nodes
grad=w['Studio falloff'].color_ramp.elements
grad[0].color,grad[1].color=(.546,.624,.716,1),(.208,.316,.478,1)
d=bpy.data.cameras.new('Compare')
cam=new('Compare',d)
d.sensor_fit='HORIZONTAL'
d.sensor_width=36
d.clip_start=.005
d.clip_end=1000
s.camera=cam
sun=new('Review sun',bpy.data.lights.new('Review sun','SUN'))
bounce=new('Review bounce',bpy.data.lights.new('Review bounce','SUN'))
sun.data.color=(1.,.911,.798)
bounce.data.color=(.858,.925,1.)
bounce.data.angle=math.radians(59)
extra=layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
def light(eye,shade,grazing,bottom):
    side=1 if eye[1]>.002 else -1
    a=(.4,.89*side,-1.25 if bottom else 1.33)
    if grazing:a=(1,.198*side,-.24 if bottom else .24)
    # Roll comparisons use oblique daylight from the same side as the footage.
    if k in ('flatRoll','dasRoll','webSun'):
        a=(.088,1.,-.375) if k!='webSun' else (-.485,1.,-.49)
    if k=='sunDetail':
        a=(-.253,-1.,-.406)
    sun.matrix_basis=pose((0,0,0),a,9)
    sun.data.angle=math.radians(4.3 if grazing else 12.7)
    if k in ('flatRoll','dasRoll','webSun','sunDetail'):sun.data.angle=math.radians(2.5)
    sun.data.energy=.535 if shade else 3.15
    bounce.matrix_basis=pose((0,0,0),(-.305,-.365*side,.858 if bottom else -.827),9)
    bounce.data.energy=.51 if shade else .858
    w['Background'].inputs[1].default_value=.86 if shade else .627
# Disposable ground for wheel contact. No ground in the underneath studies.
groundmesh=bpy.data.meshes.new('Comparison apron')
groundmesh.from_pydata([(-190,-190,0),(190,-190,0),(190,190,0),(-190,190,0)],[],[(0,1,2,3)])
ground=new('Comparison apron',groundmesh)
ground.location.z=.26595
# Let the low fill reach the gear while retaining its contact shadows on the apron.
ground.visible_shadow=False
mat=bpy.data.materials.new('Comparison concrete')
mat.use_nodes=True
nodes=mat.node_tree.nodes
links=mat.node_tree.links
bs=nodes['Principled BSDF']
bs.inputs['Roughness'].default_value=.846
noise=nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=3.2
noise.inputs['Detail'].default_value=4.6
ramp=nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.137,.141,.142,1.)
ramp.color_ramp.elements[1].color=(.26,.255,.231,1.)
links.new(nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs['Vector'])
links.new(noise.outputs['Fac'],ramp.inputs[0])
links.new(ramp.outputs[0],bs.inputs['Base Color'])
groundmesh.materials.append(mat)
def cutaway():
    # Diagnostic only. Render the actual position of the support within
    # a translucent version of the existing animated well and door skins.
    assert all(k.startswith('clear') for k in jobs)
    s.cycles.transparent_max_bounces=32
    def shell(name,colour):
        material=bpy.data.materials.new(name)
        material.use_nodes=True
        n=material.node_tree.nodes
        link=material.node_tree.links.new
        transparent=n.new('ShaderNodeBsdfTransparent')
        shape=n.new('ShaderNodeBsdfDiffuse')
        shape.inputs[0].default_value=(*colour,1)
        amount=n.new('ShaderNodeMath')
        amount.operation='MULTIPLY_ADD'
        amount.inputs[1].default_value=.545
        amount.inputs[2].default_value=.058
        layer=n.new('ShaderNodeLayerWeight')
        link(layer.outputs['Facing'],amount.inputs[0])
        mix=n.new('ShaderNodeMixShader')
        link(amount.outputs[0],mix.inputs[0])
        link(transparent.outputs[0],mix.inputs[1])
        link(shape.outputs[0],mix.inputs[2])
        link(mix.outputs[0],n['Material Output'].inputs[0])
        return material
    well=shell('Clear • well',(.057,.224,.361))
    doors=shell('Clear • covers',(.67,.276,.046))
    visible={o.name for o in s.objects['CTRL_TJ_FrontSupport'].children_recursive}
    for ob in s.objects:
        if ob.type not in ('MESH','CURVE','FONT','SURFACE') or ob.name in visible:continue
        if ob.name in ('SM_TJ_FrontWell','SM_TJ_FrontSill','SM_TJ_FrontShoulder_L','SM_TJ_FrontShoulder_R'):
            mat=well
        elif ob.name.startswith(('SM_TJ_FrontDoor_','SM_TJ_FrontLeaf_','SM_TJ_FrontReturn_','SM_TJ_FrontStep_')):
            mat=doors
        else:
            ob.hide_render=True
            continue
        for slot in ob.material_slots:
            slot.link='OBJECT'
            slot.material=mat
if any(k.startswith('clear') for k in jobs):cutaway()
for job in jobs:
    start=time.time()
    assert re.fullmatch('[a-zA-Z0-9]+(?:@[0-9]+)?[+~^!]*',job),job
    name=job.rstrip('+~^!')
    k=name.split('@')[0]
    t,eye,span,lens,aspect,frame,roll=shots[k]
    if '@' in name:frame=int(name.split('@')[1])
    s.frame_set(frame)
    extra.exclude='+' not in job
    for part in ("L","R"):
        for opened,state in ((True,"Open"),(False,"Closed")):
            obj=s.objects.get('SM_TJ_V1_Chute'+state+'_'+part)
            if obj:obj.hide_render=obj.hide_viewport=opened!=('!' in job)
    ground.hide_render=k not in ("trackwidth","turnstance","runstance","fullstance","stanceRear","pavement","apron","bogieL","bogieR","discL","discR","innerL","innerR","clampL","clampR","lowerpair","runR","runL","sideR","sideL","face","taxi","tarmac","front","frontlong","returnR","returnL","profileR","profileL")
    light(eye,'~' in job,'^' in job,eye[2]<-.43)
    if not ground.hide_render:
        bounce.data.energy=1.16 if '~' in job else 1.64
    cam.matrix_basis=pose(t,eye,span*lens/36,roll)
    d.lens=lens
    r.resolution_x=int(width)
    r.resolution_y=round(int(width)/aspect)
    layer.update()
    stem=job.replace('@','-').replace('+','-pair').replace('~','-shade').replace('^','-rake').replace('!','-empty')
    p=out/(stem+'.png')
    data=dict(shot=job,model=source.relative_to(E).as_posix(),source=digest,frame=frame,paired=not extra.exclude,
              pose=[list(a) for a in cam.matrix_basis],span=span,lens=lens,pixels=[r.resolution_x,r.resolution_y],samples=int(ns),
              eye=eye,sun=[list(a) for a in sun.matrix_basis],world=w['Background'].inputs[1].default_value,
              key=sun.data.energy,fill=bounce.data.energy,apron=not ground.hide_render,
              script=sha(Path(__file__)),blender=bpy.app.version_string)
    if k.startswith("clear"):data["diagnostic"]="Well and covers translucent. Other aircraft surfaces omitted."
    if p.exists() and p.with_suffix('.json').exists():
        old=json.loads(p.with_suffix('.json').read_text())
        if all(old.get(k)==v for k,v in json.loads(json.dumps(data)).items()) and sha(p)==old['image']:continue
        raise FileExistsError(p)
    r.filepath=str(p)
    bpy.ops.render.render(write_still=True)
    data.update(seconds=round(time.time()-start,3),image=sha(p))
    p.with_suffix('.json').write_text(json.dumps(data,indent=1)+'\n')
    print('CAPTURED',stem,width,data['seconds'],flush=True)
assert digest==sha(source)
