"""The open-front bakehouse fitting into the shared bakery frontage."""
from studio import *
from mathutils import Matrix
from rooftop import block, rod, trim, plant
from garden import flower, lamp, bun

M=materials


def build():
    x=-5.83
    room=group('17 • Front-facing bakehouse and loft')
    frame_y=2.47
    # The kitchen stays connected by a side arch and the partition gives both rooms a backdrop.
    doorway=x+.65
    block('Passage pantry wall',(x-.73,frame_y,2.18),(1.91,.20,2.47),'berrywood',.036)
    block('Passage narrow side pier',(x+1.49,frame_y,2.18),(.37,.21,2.49),'plaster',.027)
    block('Passage top beam',(x,frame_y,3.47),(3.37,.26,.53),'green',.03)
    curve('Interior passage arch',[(doorway-.60,frame_y-.115,.95),(doorway-.60,frame_y-.115,2.52),
        (doorway-.42,frame_y-.115,2.75),(doorway,frame_y-.115,2.85),(doorway+.42,frame_y-.115,2.75),
        (doorway+.60,frame_y-.115,2.52),(doorway+.60,frame_y-.115,.95)],.055,M['cream'])
    block('Wide stepped passage threshold',(doorway,2.48,.923),(1.20,.38,.106),'oak',.028)
    block('Recipe note board',(x-.63,2.604,2.57),(1.04,.08,.73),'oak',.063)
    block('Pastel noticeboard',(x-.63,2.651,2.57),(.92,.025,.60),'sage',.034)
    for j in range(3):
        xx=x-1.00+j*.268
        block('Handwritten recipe slip',(xx,2.672,2.53+.06*sin(j)),(.18,.022,.26),
            'frost' if j%2 else 'pink',.008,(0,.10*sin(j+1),0))
        orb('Gold recipe pin',(xx,2.691,2.66+.06*sin(j)),(.019,.015,.019),M['brass'],seg=10)
    for j in range(10):
        for k in range(8):
            block('Pantry checker tile',(x-1.482+j*.329,2.73+k*.414,.921),(.317,.403,.088),
                  'cream' if (j+k)%2 else 'paint',.011)
    for side in (-1,1):
        xx=x+side*1.64
        if side<0:
            block('Plastered bakehouse side',(xx,4.26,2.32),(.17,3.62,2.73),'plaster',.025)
        else:
            for y,d in [(3.07,1.13),(5.62,.88)]:
                block('Bakehouse passage jamb',(xx,y,2.32),(.17,d,2.73),'plaster',.025)
            block('Bakehouse side lintel',(xx,4.39,3.31),(.17,1.63,.62),'plaster',.025)
        block('Lilac timber side base',(xx,4.33,1.021),(.29,3.69,.15),'green',.023)
        for yy in (2.53,4.05,5.99):
            block('Tall exterior timber',(xx+side*.09,yy,2.32),(.11,.14,2.77),'sage',.014)
        for yy in (3.19,4.99):
            block('Porcelain side window frame',(xx+side*.101,yy,2.69),(.09,.96,1.35),'cream',.038)
            block('Warm side window glass',(xx+side*.156,yy,2.68),(.039,.81,1.17),'window',.021)
            block('Side casement muntin',(xx+side*.183,yy,2.68),(.039,.053,1.21),'sage',.008)
            block('Side casement transom',(xx+side*.183,yy,2.77),(.040,.83,.052),'sage',.008)
            block('Side window box',(xx+side*.19,yy,2.03),(.29,1.06,.235),'green',.041)
            for j in range(5):
                yy2=yy-.35+j*.175
                flower('Window box blossom',(xx+side*.24,yy2,2.167+.05*sin(j)),.100,'pink' if j%2 else 'frost',j)

    # The open front is framed by structural posts and a lintel.
    for side in (-1,1):
        xx=x+side*1.61
        block('Rear cutaway post',(xx,6.03,2.36),(.20,.22,2.90),'sage',.027)
    block('Rear lintel',(x,6.06,3.79),(3.47,.31,.18),'green',.04)
    block('Reading loft front edge',(x,5.59,3.78),(3.22,.22,.14),'oak',.033)
    block('Velvet loft floor',(x,4.22,3.75),(3.19,2.85,.15),'oak',.042)
    for j in range(7):
        xx=x-1.36+j*.452
        rod('Loft turned baluster',(xx,5.61,3.855),(xx,5.61,4.18),.026,'bronze',9)
    rod('Loft handrail',(x-1.54,5.61,4.20),(x+1.54,5.61,4.20),.045,'wood')
    for dx in (-.15,.16):
        rod('Reading loft ladder rail',(x+1.26+dx,5.59,.948),(x+1.26+dx,5.00,3.77),.042,'oak')
    for j in range(8):
        t=(j+.72)/9
        z=.948+2.82*t
        y=5.59-.59*t
        rod('Loft ladder rung',(x+1.09,y,z),(x+1.43,y,z),.042,'brass')

    profile=[(1.79,3.87),(1.37,4.73),(.0,5.39)]
    for side in (-1,1):
        for segment,(p,q) in enumerate(zip(profile,profile[1:])):
            a=Vector((x+side*p[0],0,p[1])); b=Vector((x+side*q[0],0,q[1]))
            span=b-a
            r=math.atan2(-span.z,span.x)
            if abs(r)>pi/2: r+=pi
            middle=a.lerp(b,.5)
            block('Continuous underlay',(middle.x,4.17,middle.z-.028),
                  (span.length+.084,3.90,.093),'green',.019,(0,r,0))
            rows=3 if segment==0 else 5
            for row in range(rows):
                t=(row+.5)/rows
                centre=a.lerp(b,t)
                for k in range(8):
                    yy=2.468+k*.486
                    block('Gambrel roof shingle',(centre.x,yy,centre.z+.027),
                          (span.length/rows+.021,.501,.065),
                          ['slate','slate_mauve','slate_dusk','slate'][(row+k+int(side>0))%4],.019,(0,r,0))
        trim('Gambrel bargeboard',[(x+side*u,6.108,z) for u,z in profile],.055,'cream')
        trim('Patisserie front bargeboard',[(x+side*u,2.232,z) for u,z in profile],.044,'frost')
    block('Continuous house roof ridge',(x,4.17,5.403),(.23,3.95,.126),'seam',.032)
    face=[(x-1.78,3.84),(x+1.78,3.84),(x+1.37,4.73),(x,5.39),(x-1.37,4.73)]
    panel('Closed mansard street gable',face,2.25,.142,M['plaster'])
    block('Masonry chimney breast',(x-.99,3.50,4.24),(.52,.67,.95),'mortar',.023)
    for y in (3.33,3.56):
        block('Tall home chimney stack',(x-.99,y,4.95),(.48,.44,1.12),'mortar',.029)
    block('Home chimney cap',(x-.99,3.50,5.55),(.60,.73,.115),'cream',.029)
    for y in (3.34,3.66):
        spin('Lavender chimney pot',(x-.99,y,5.60),[(0,.132),(.06,.143),(.268,.098),(.30,.136),(.35,.140),(.35,.096)],M['tile'],20)
        orb('Dark flue opening',(x-.99,y,5.898),(.092,.092,.012),M['coal'],seg=16)
    # Sleep loft, basket and an embroidered blanket in the upper cutaway.
    block('Loft upholstered bed',(x-.64,4.68,4.06),(1.05,1.27,.29),'cushion',.095)
    block('Folded patchwork quilt',(x-.63,4.97,4.248),(1.023,.60,.100),'pink',.039)
    for j in range(4):
        for k in range(3):
            block('Quilt square',(x-1.009+j*.244,4.759+k*.20,4.298),(.229,.182,.021),
                ['frost','sage','piping'][(j+k)%3],.008)
    for xx in (x-.85,x-.39):
        orb('Velvet loft pillow',(xx,4.31,4.274),(.25,.205,.105),M['frost'],seg=20)
    lamp('Glow_loft',x+.67,4.79,3.85,.70)
    # Reading table with an open recipe book, tea, spectacles and bookshelves against the cut wall.
    bx,by=x-.73,5.26
    block('Rounded reading table top',(bx,by,1.72),(1.35,.86,.109),'oak',.081)
    for dx in (-.48,.48):
        for dy in (-.27,.27):
            rod('Reading table turned leg',(bx+dx,by+dy,.95),(bx+dx,by+dy,1.68),.051,'wood',12)
    block('Open book cloth cover',(bx,by+.04,1.789),(.66,.47,.034),'cushion',.019)
    for side in (-1,1):
        block('Fan of recipe pages',(bx+side*.163,by+.04,1.820),(.324,.435,.022),'frost',.01,(0,side*.092,0))
        for j in range(6):
            block('Lavender ink recipe line',(bx+side*.160,by-.113+j*.055,1.834),(.16+.06*cos(j),.009,.005),'sage',.002,(0,side*.092,0))
    for xx in (bx+.36,bx+.50):
        orb('Spectacle lens',(xx,by+.28,1.788),(.071,.069,.012),M['glasslight'],seg=18)
        points=[(xx+.076*cos(j*pi/12),by+.28+.074*sin(j*pi/12),1.790) for j in range(25)]
        sweep('Gold spectacle rim',points,.009,M['brass'],6)
    spin('Book nook stool foot',(bx+.19,by+.57,.97),[(0,.18),(.07,.195),(.13,.078),(.41,.073),(.45,.23)],M['iron'],20)
    orb('Book nook pink stool',(bx+.19,by+.57,1.45),(.248,.232,.092),M['cushion'],seg=22)
    for row in range(4):
        z=1.25+row*.58
        block('Library shelf',(x-1.50,3.86,z),(.30,1.27,.082),'wood',.015)
        for j in range(9):
            size=.19+.19*abs(sin(j*4.36+row*1.08))
            yy=3.32+j*.13
            block('Lavender recipe volume',(x-1.50,yy,z+.06+size/2),(.23,.105,size),
                  ['cushion','paint','cap','pink','green'][((j+row*2)%5)],.014,(.05*cos(j),0,0))
            block('Gold book spine mark',(x-1.376,yy,z+.10),(.016,.070,.015),'brass',.004)
    # Oven, hob and a rounded kettle in the working kitchen.
    ox,oy=x+1.08,3.59
    block('Lavender range body',(ox,oy,1.38),(.99,1.18,.89),'green',.091)
    block('White enamel hob',(ox,oy,1.855),(1.01,1.22,.120),'cream',.041)
    block('Copper oven window',(ox,oy+.609,1.377),(.73,.075,.52),'bronze',.058)
    block('Warm oven glass',(ox,oy+.654,1.376),(.60,.028,.38),'window',.048)
    rod('Oven brass handle',(ox-.29,oy+.687,1.644),(ox+.29,oy+.687,1.644),.024,'brass')
    for j in range(4):
        orb('Bakelite hob knob',(ox-.31+j*.207,oy+.641,1.808),(.041,.037,.043),M['bronze'],seg=13)
    for dx in (-.22,.22):
        for dy in (-.275,.275):
            spin('Enamel hob ring',(ox+dx,oy+dy,1.919),[(0,.16),(.028,.167),(.04,.145)],M['iron'],20)
    kx,ky=ox-.22,oy+.275
    orb('Round rose kettle',(kx,ky,2.103),(.179,.171,.164),M['pink'],seg=24)
    spin('Kettle copper lid',(kx,ky,2.24),[(0,.103),(.023,.107),(.041,.052),(.065,.036)],M['brass'],20)
    curve('Kettle swan spout',[(kx-.109,ky,2.063),(kx-.221,ky,2.111),(kx-.244,ky,2.225),(kx-.316,ky,2.263)], [.059,.046,.030,.022],M['tilelip'],12)
    trim('Kettle upper handle',[(kx-.116,ky+.027,2.17),(kx-.088,ky+.028,2.373),(kx+.092,ky+.029,2.375),(kx+.155,ky+.030,2.16)],.027,'wood')
    lamp('Glow_kitchen',x+.47,3.43,2.47,.93)
    # Pocket curtain pivots from the existing breeze beat and settles at the end of the loop.
    curtain=obj('Pantry_curtain',None,(x-1.52,6.027,3.42))
    for j in range(8):
        a=.057*j
        name='Pleated cutaway curtain'
        half=.033
        verts=[(a-half,0,0),(a+half,0,0),(a+half*.87,-.076,-.79),
               (a+half*.62,-.05,-1.49),(a-half*.79,-.065,-1.50),(a-half*.95,-.071,-.79)]
        part=obj(name,mesh(name,verts,[(0,1,2,5),(5,2,3,4)],True),material=M['pink' if j%2 else 'cloth'])
        part.parent=curtain
    rod('Brass curtain rail',(x-1.59,6.027,3.46),(x-1.01,6.027,3.46),.024,'brass')
    for t,angle in [(0,0),(4.18,0),(5.18,13),(5.85,-8),(6.46,5),(7.22,-3),(8.1,0),(16,0)]:
        curtain.rotation_euler.y=math.radians(angle)
        curtain.keyframe_insert('rotation_euler',frame=round(t*24)+1)
    curtain.animation_data.action.name='Reading_Room_Curtain'
    block('Solid bakehouse back wall',(x,2.386,2.34),(3.3,.15,2.86),'berrywood',.028)
    rotation=Matrix.Rotation(pi,3,'Z')
    for part in room.objects:
        if part.parent:
            continue
        part.location.x=-3.82-(part.location.x-x)
        part.location.y=5.65-part.location.y
        if part is curtain:
            data=curtain.animation_data
            channels=data.action.layers[0].strips[0].channelbag(data.action_slot)
            for curve_path in channels.fcurves:
                if curve_path.data_path=='rotation_euler' and curve_path.array_index==2:
                    for key in curve_path.keyframe_points: key.co.y=pi
                    curve_path.update()
        else:
            part.rotation_euler=(rotation@part.rotation_euler.to_matrix()).to_euler()


def connect_front():
    group('18 • Upper mill kitchen fittings')
    # The two timber seams and the broad stair join the three front-facing rooms.
    for sx in (-5.63,-1.98):
        block('Shared fluted bakery pier',(sx,1.06,2.27),(.27,.34,2.82),'sage',.035)
        for z in (.94,3.62):
            block('Porcelain pier capital',(sx,1.02,z),(.42,.47,.16),'cream',.027)
        for u in (-.07,0,.07):
            rod('Fine pier flute',(sx+u,.872,.99),(sx+u,.872,3.56),.012,'paint',8)
    block('Shop-to-kitchen threshold',(-5.69,1.57,.915),(.43,1.18,.109),'oak',.027)
    block('Bakery joiner roof',(-5.63,1.64,3.70),(.52,2.30,.17),'slate',.043)
    block('Café joiner roof',(-1.98,1.83,3.66),(.44,2.39,.17),'slate',.043)
    block('Continuous café back infill',(-1.97,2.78,2.29),(.45,.25,2.84),'plaster',.025)

    cx,y=-3.82,-.52
    block('Bakehouse exterior nameboard',(cx,y,3.775),(1.54,.147,.276),'green',.048)
    block('Marquee gold inset',(cx,y-.08,3.775),(1.44,.023,.206),'brass',.027)
    block('Marquee lavender enamel',(cx,y-.09,3.775),(1.40,.017,.178),'sage',.023)
    text_mesh('Painted Bakehouse lettering','B A K E H O U S E',(cx,y-.106,3.733),.103,M['cream'])
    group('25 • Mill stair approach')
    for i in range(3):
        z=.33+i*.187
        yy=-1.50+i*.274
        block('Central bakehouse stair body',(cx,yy,(z+.14)*.5),(1.79-i*.10,.47,z-.13),'mortar',.032)
        block('Central bakehouse biscuit pink tread',(cx,yy-.05,z),(1.84-i*.08,.50,.082),'tilelip',.028)
    block('Upper bakehouse threshold',(cx,-.829,.846),(1.58,.47,.13),'cream',.034)
    for side in (-1,1):
        lamp('Glow_bakehouse_front',cx+side*1.61,-.577,.877,.68)
    group('26 • Mill workbench')
    # Biscuit's worktop has actual cookies, a flour bowl and a miniature rolling pin.
    x,y,z=-4.42,.29,1.19
    block('Biscuit prep worktop',(x,y-.075,z),(1.08,.65,.102),'oak',.043)
    for dx in (-.43,.43):
        block('Mini pastry bench leg',(x+dx,y,1.045),(.074,.09,.28),'wood',.012)
    block('Floured pastel workboard',(x,y-.107,1.249),(.75,.285,.034),'frost',.021)
    group('27 • Tea parlour')
    # A recessed tea service is carved into the right façade below Marmalade's window.
    x,y=1.70,1.315
    steps=[(.16,.80,.39),(.41,.589,.68),(.63,.351,.848),(.87,.26,1.024)]
    for yy,depth,z in steps:
        block('Tea-room curved entry step',(x,yy,z-.065),(2.80,depth,.14),'cream',.067)
    block('Tea room tiled interior floor',(x,1.655,1.086),(3.14,.85,.12),'stone',.029)
    for i in range(9):
        for j in range(3):
            block('Tea room square floor tile',(.29+i*.348,1.34+j*.264,1.149),(.327,.248,.029),
                  'frost' if (i+j)%2 else 'sage',.007)
    for xx in (.21,3.17):
        block('Tea room rounded front post',(xx,y,1.737),(.16,.16,1.26),'green',.026)
        block('Tea room scalloped post cap',(xx,y,2.269),(.245,.235,.117),'cream',.016)
    arch=[(.20,y,2.207),(.61,y,2.414),(1.70,y,2.465),(2.80,y,2.414),(3.19,y,2.207)]
    trim('Tea room gilt opening',arch,.037,'brass')
    block('Banquette pillow base',(2.35,1.74,1.25),(1.11,.49,.221),'cushion',.066)
    block('Tea room side cabinet',(.65,1.75,1.43),(.80,.44,.53),'green',.045)
    block('Glazed cabinet face',(.65,1.52,1.423),(.68,.052,.40),'sage',.024)
    block('Tea cabinet porcelain top',(.65,1.75,1.715),(.84,.48,.099),'cream',.032)
    for i in range(3):
        xx=.40+.23*i
        spin('Tea room flower cup',(xx,1.70,1.764),[(0,.064),(.024,.074),(.110,.099),(.13,.102),(.134,.079)],M[['pink','frost','paint'][i]],18)
        trim('Demitasse enamel handle',[(xx+.078,1.70,1.873),(xx+.134,1.70,1.873),
             (xx+.137,1.70,1.804),(xx+.083,1.70,1.799)],.014,'brass')
    block('Tea room top shelf',(1.71,1.982,2.205),(2.87,.247,.058),'oak',.017)
    for i in range(8):
        xx=.58+.308*i
        orb('Tea room ceramic jar',(xx,1.942,2.296),(.11,.10,.084),M[['pink','sage','frost'][i%3]],seg=15)
    lamp('Glow_tearoom',1.12,1.455,1.16,.65)

    # Nine small ceramic portraits share the same gilded frame above Sugar's tea table.
    block('Family cameo gilt frame',(1.29,1.845,1.894),(1.36,.116,.55),'brass',.06)
    block('Family cameo velvet mat',(1.29,1.779,1.894),(1.285,.034,.477),'berrywood',.038)
    coats=('black','ginger','ivory','miette','gingerlight','frost','miette','ivory','blacklight')
    for i,coat in enumerate(coats):
        xx=1.29+(i%5-(2 if i<5 else 1.5))*.237
        zz=1.784+.215*(i//5)
        orb('Enamel portrait face',(xx,1.741,zz),(.103,.024,.082),M[coat],seg=12)
        for side in (-1,1):
            orb('Enamel portrait ear',(xx+.070*side,1.738,zz+.061),(.032,.022,.044),M[coat],(0,.38*side,0),seg=10)
            orb('Painted portrait eye',(xx+.041*side,1.713,zz),(.012,.006,.010),M['ink'],seg=8)
        orb('Cameo collar jewel',(xx,1.715,zz-.066),(.023,.009,.012),M[['brass','cap','pink','berry','butter','icing','pink','cap','bronze'][i]],seg=8)
    spin('Sugar saucer table',(2.21,1.244,1.16),[(0,.18),(.035,.18),(.061,.055),(.29,.044),(.32,.23),(.35,.24)],M['wood'])
    spin('Blossom saucer',(2.21,1.244,1.51),[(0,.096),(.021,.134),(.032,.123)],M['icing'])
    spin('Sugar breakfast cup',(2.21,1.244,1.544),[(0,.064),(.026,.069),(.123,.099),(.136,.10),(.136,.082),(.045,.053)],M['porcelain'])
    orb('Tea in Sugar cup',(2.21,1.244,1.662),(.081,.081,.006),M['brioche'],seg=16)
    trim('Sugar cup loop',[(2.299,1.244,1.65),(2.356,1.244,1.653),(2.355,1.244,1.592),(2.291,1.244,1.586)],.012,'brass')

    group('28 • Mill orders and oven')
    # A second open spread stands upright at the front of the reading table.
    x,y,z=-3.26,.37,1.82
    block('Carved lectern foot',(x,y,z),(.88,.38,.055),'wood',.026)
    block('Upright open recipe binding',(x,y+.053,z+.29),(.90,.102,.57),'berrywood',.036)
    for side in (-1,1):
        xx=x+side*.209
        block('Buttercream recipe leaf',(xx,y-.011,z+.298),(.399,.036,.504),'flour',.024,(0,0,.08*side))
    text_mesh('Recipe lettering','BRIOCHE',(x+.205,y-.048,z+.452),.070,M['shade'])
    for j in range(4):
        block('Recipe ink',(x+.20,y-.042,z+.366-j*.067),(.25-.034*(j%2),.009,.010),'oak',.003)
    orb('Recipe illustration',(x-.208,y-.043,z+.295),(.126,.013,.094),M['brioche'],seg=18)
    for side in (-1,1):
        orb('Illustrated bun ear',(x-.208+side*.085,y-.047,z+.369),(.036,.011,.047),M['brioche'],seg=10)
        orb('Cocoa ink',(x-.208+side*.042,y-.059,z+.294),(.010,.006,.012),M['shade'],seg=9)
    block('Satin bookmark',(x+.37,y-.045,z+.172),(.038,.012,.27),'berry',.006)
    block('Shared bakery fascia',(-5.62,1.40,3.49),(2.75,.19,.15),'wood',.029)
    rod('Kitchen order rail',(-5.19,1.16,2.75),(-4.08,1.16,2.75),.030,'brass')
    for j in range(3):
        xx=-4.91+j*.25
        block('Numbered order slip',(xx,1.15,2.615),(.20,.032,.259),'flour',.009)
        text_mesh('Order number',str(j+1).zfill(2),(xx,1.129,2.60),.083,M['berrywood'])
        orb('Order clip',(xx,1.122,2.733),(.026,.016,.028),M['bronze'],seg=10)

    x,y,z=-4.42,.255,1.259
    def fill_tray():
        block('Biscuit gilt baking sheet',(x,y,z+.024),(.81,.39,.045),'bronze',.027)
        block('Biscuit flour parchment',(x,y,z+.056),(.76,.36,.018),'flour',.012)
        for j in range(3): bun(x+(j-1)*.239,y,z+.068,.72)
    tray=pivot_parts('Fresh_batch_tray',(x,y,z),fill_tray)
    prop_keys(tray,'location',[(t,(x,y+dy,z)) for t,dy in
        [(0,.082),(2.7,.082),(3.3,.046),(4.5,-.18),(6.7,-.18),(8.2,.082),(24,.082)]],'Fresh_Batch_Tray')
    x,y,z=-4.53,.17,2.69
    rod('Oven bell bracket',(x,.49,z+.11),(x,y,z+.11),.018,'brass')
    rod('Oven bell hook',(x,y,z+.11),(x,y,z),.014,'brass')
    def bell_body():
        spin('Oven bell casting',(x,y,z-.265),[(0,.129),(.030,.132),(.056,.104),(.190,.065),(.225,.026)],M['brass'])
        orb('Bell clapper',(x,y,z-.265),(.031,.031,.047),M['berry'],seg=12)
    bell=pivot_parts('Oven_bell',(x,y,z),bell_body)
    prop_keys(bell,'rotation_euler',[(t,(0,math.radians(a),0)) for t,a in
        [(0,0),(1,0),(1.23,-30),(1.53,26),(1.83,-17),(2.18,10),(2.55,-5),(2.93,0),(24,0)]],'Fresh_Batch_Bell')
    group('29 • Fountain lamp')
    lamp('Glow_pool_rim',.53,-1.03,.175,.83)
