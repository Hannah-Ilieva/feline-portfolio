"""The moon-brioche clockhouse, pastry conservatory and confectionery display cases."""
from math import cos, sin, pi, radians
from studio import (group, mat, materials as M, obj, mesh, orb, sweep, spin, panel,
                    pivot_parts, prop_keys, text_mesh)
from rooftop import block, rod, trim
from garden import flower, heart, bow
from promenade import delivery_progress, rail_curve


def ellipse(name, x, y, z, w, h, wire, finish):
    points=[(x+w*cos(a*pi/32),y,z+h*sin(a*pi/32)) for a in range(65)]
    return sweep(name,points,wire,M[finish],8)


def star(name,x,y,z,r,finish):
    shape=[]
    for i in range(8):
        a=i*pi/4
        k=r if i%2==0 else r*.23
        shape.append((x+.68*k*cos(a),z+k*sin(a)))
    return panel(name,shape,y,.03,M[finish])


def turn(name, center, parts, axis, turns=1):
    pivot=pivot_parts(name,center,parts)
    end=tuple(2*pi*turns if j==axis else 0 for j in range(3))
    prop_keys(pivot,'rotation_euler',[(0,(0,0,0)),(16,end)],name)
    data=pivot.animation_data
    channels=data.action.layers[0].strips[0].channelbag(data.action_slot)
    for fc in channels.fcurves:
        for key in fc.keyframe_points:
            key.interpolation='LINEAR'


def sleeping_finial(x,y,z):
    # A curved, tapered brioche cradle with hand-scored ridges. Its tips rise above the paws.
    def pastry(t):
        a=radians(-158+152*t)
        return (x+1.35*cos(a),y,z+.48+1.02*sin(a))
    widths=[.035+.30*sin(pi*j/48)**.73 for j in range(49)]
    sweep('Honey crescent', [pastry(j/48) for j in range(49)], widths,M['honey'],24)
    for j in range(1,8):
        t=j/8
        cx,cy,cz=pastry(t)
        a=radians(-158+152*t)
        r=.035+.30*sin(t*pi)**.73
        pts=[]
        for k in range(17):
            u=-1.36+2.72*k/16
            pts.append((cx+r*cos(a)*sin(u),cy-r*cos(u)-.013,cz+r*sin(a)*sin(u)))
        sweep('Caramel scoring',pts,.014,M['butter'],7)
    orb('Porcelain kitten curled flank',(x+.22,y,z+.01),(.72,.385,.44),M['lilaccream'],(0,-.13,0),32)
    trim('Curled glazed tail',[(x+.60,y+.03,z+.26),(x+.94,y-.12,z+.29),
         (x+.97,y-.30,z-.02),(x+.77,y-.38,z-.17),(x+.47,y-.39,z-.11)],
         [.12,.115,.113,.10,.044],'patch')
    hx,hy,hz=x-.41,y-.12,z+.21
    orb('Sleeping kitten cheeks',(hx,hy,hz),(.55,.40,.47),M['frost'],(0,-.15,0),32)
    for side in (-1,1):
        ex=hx+side*.32
        # Convex ceramic ears with a recessed rose centre, rounded at the tip.
        for inset,finish in [(0,'frost'),(.075,'ear')]:
            base=.226-inset
            outline=[(ex-base,hz+.26+inset*.3),(ex+base,hz+.26+inset*.3),
                     (ex+side*(.135-inset/2)+.027,hz+.69-inset),
                     (ex+side*(.135-inset/2)-.028,hz+.71-inset)]
            panel('Glazed porcelain ear',outline,hy-.17-inset*.45,.21 if inset==0 else .018,M[finish])
        ex=hx+side*.218
        trim('Painted sleeping eyelid',[(ex-.090,hy-.358,hz+.052),
             (ex,hy-.397,hz+.008),(ex+.091,hy-.368,hz+.043)],.020,'ink')
        for j in range(2):
            trim('Gilded whisker',[(hx+side*.32,hy-.32,hz-.08-j*.052),
                 (hx+side*.51,hy-.34,hz-.067-j*.060),(hx+side*.63,hy-.30,hz-.04-j*.09)],.009,'brass')
        orb('Porcelain forepaw',(hx+side*.18,hy-.18,z-.156),(.159,.164,.102),M['ivory'],seg=20)
    orb('Berry heart nose',(hx,hy-.402,hz-.082),(.058,.035,.039),M['nose'],seg=14)
    bow('Silk ear ribbon',hx-.39,hy-.23,hz+.34,.39,'icing')


def clocktower():
    group('21 • Moon brioche clockhouse')
    x,y=-3.82,1.55
    profile=[(0,1.30),(.14,1.41),(.23,1.31),(.38,1.13),(1.39,1.13),(1.48,1.26),(1.57,1.29)]
    spin('Octagonal bell chamber',(x,y,4.96),profile,M['aubergine'],8)
    for i in range(8):
        a=pi*i/4
        xx,yy=x+1.13*cos(a),y+1.13*sin(a)
        rod('Gilt clock pilaster',(xx,yy,5.34),(xx,yy,6.43),.042,'brass')
        b=a+pi/8
        xx,yy=x+1.061*cos(b),y+1.061*sin(b)
        block('Opaline clockhouse window',(xx,yy,5.89),(.49,.047,.73),'roseglass',.09,(0,0,b+pi/2))
    # Revolved ogee roof and raised radial seams give the sign an architectural foot.
    roof=[(0,1.41),(.075,1.49),(.16,1.40),(.24,1.11),(.36,.86),(.55,.66),
          (.76,.50),(.86,.36),(.91,.29)]
    spin('Enamel ogee roof',(x,y,6.49),roof,M['enamel'],48)
    for i in range(12):
        a=pi*i/6
        sweep('Radiating roof bead',[(x+r*cos(a),y+r*sin(a),6.51+h) for h,r in roof],
              .023,M['brass'],8)
    spin('Finial socket',(x,y,7.35),[(0,.33),(.09,.37),(.17,.21),(.36,.16)],M['brass'])
    front=y-1.14
    orb('Ivory clock dial',(x,front,5.94),(.62,.084,.62),M['porcelain'],seg=40)
    ellipse('Clock bezel',x,front-.046,5.94,.615,.615,.060,'brass')
    for j in range(12):
        a=j*pi/6
        rod('Clock minute baton',(x+.47*sin(a),front-.093,5.94+.47*cos(a)),
            (x+.54*sin(a),front-.093,5.94+.54*cos(a)),.021,'aubergine',8)
    def hands():
        panel('Clock sweep hand',[(x-.04,5.86),(x-.032,6.23),(x,6.40),(x+.035,6.23),(x+.04,5.86)],
              front-.115,.027,M['berrywood'])
        orb('Clock pin',(x,front-.153,5.94),(.059,.041,.059),M['brass'],seg=12)
    turn('Moonclock_Minutes',(x,front,5.94),hands,1)
    rod('Short clock hand',(x,front-.104,5.94),(x-.23,front-.104,6.10),.033,'berrywood')
    cz=8.23
    ellipse('Fixed outer halo',x,y+.18,cz,1.69,1.44,.036,'brass')
    ellipse('Enamel inner halo',x,y+.20,cz,1.60,1.36,.021,'seam')
    for side in (-1,1):
        trim('Wrought finial support',[(x+side*.16,y,7.47),(x+side*.84,y,7.24),
             (x+side*1.38,y+.06,7.47),(x+side*1.65,y+.18,7.99)],.048,'brass')
    rocker=pivot_parts('Porcelain_kitten',(x,y-.04,cz-.35),lambda: sleeping_finial(x,y-.04,cz))
    prop_keys(rocker,'rotation_euler',[(t,(0,radians(a),0)) for t,a in
              [(0,-3),(4,3),(8,-3),(12,3),(16,-3)]],'Moonkitten_Cradle')
    for dx,dz,r in [(-1.14,.61,.177),(.44,.85,.22),(1.10,.55,.119),(-.36,1.02,.10)]:
        star('Sugar star',x+dx,y+.10,cz+dz,r,'moonmilk')
    star('Crown star',x,y+.18,cz+1.53,.22,'moonmilk')


def school_vault():
    group('22 • Pâtisserie school conservatory')
    x=-11.16
    # A vaulted lantern extends over the actual floor. Stained panes sit behind the ribs.
    width, spring, rise=1.94,3.20,1.17
    front, back=-1.97,.82
    def arch(a,y):
        return (x+width*cos(a),y,spring+rise*sin(a))
    palette=['roseglass','opalglass','violetglass','opalglass','roseglass']
    for bay in range(4):
        y0=front+(back-front)*bay/4
        y1=y0+(back-front)/4
        for j in range(14):
            a,b=j*pi/14,(j+1)*pi/14
            verts=[arch(a,y0),arch(a,y1),arch(b,y1),arch(b,y0)]
            obj('Leaded vaulted pane',mesh('Curved pane',verts,[(0,1,2,3)]),material=M[palette[(j+bay)%5]])
        if bay<3:
            sweep('Interior glazing arch',[arch(j*pi/48,y1) for j in range(49)],.030,M['brass'],8)
    # Radial coloured panes close the rear lunette. The unglazed front admits the camera.
    for j in range(14):
        a,b=j*pi/14,(j+1)*pi/14
        coords=[(x,spring),(arch(a,back)[0],arch(a,back)[2]),(arch(b,back)[0],arch(b,back)[2])]
        panel('School rear fanlight',coords,back-.026,.03,M[palette[(j//2)%5]])
        rod('Rear fanlight lead',(x,back-.038,spring),arch(a,back-.038),.016,'brass')
    for y in (front,back):
        sweep('Conservatory arch frame',[arch(j*pi/48,y) for j in range(49)],.077,M['aubergine'],10)
    for j in range(15):
        rod('Roof glazing bar',arch(j*pi/14,front),arch(j*pi/14,back),.024,'brass')
    fy=front-.038
    # Fanlight: the upper half is a pattern of open petals around a gilded shell.
    for j in range(9):
        a=(j+.5)*pi/9
        edge=arch(a,fy)
        trim('Fanlight petal',[(x,fy,3.21),(x+.64*cos(a-.16),fy,3.28+.57*sin(a-.16)),
             edge,(x+.64*cos(a+.16),fy,3.28+.57*sin(a+.16)),(x,fy,3.21)],.021,'brass')
    for side in (-1,1):
        xx=x+side*width
        for y in (front,back):
            spin('Enamel column foot',(xx,y,.47),[(0,.151),(.09,.164),(.16,.113),(.40,.106),
                 (.44,.134),(.49,.078),(2.43,.066),(2.50,.116),(2.62,.153),(2.75,.132)],M['enamel'],16)
            for h,r in [(.55,.148),(1.00,.125),(2.98,.126),(3.16,.153)]:
                spin('Column collar',(xx,y,h),[(0,r),(.036,r)],M['brass'],16)
        trim('Corner arch spandrel',[(xx,fy,2.40),(xx-side*.04,fy,2.80),
             (xx-side*.21,fy,3.04),(xx-side*.52,fy,3.18)],.051,'aubergine')
        # Squat side screens leave a clear view through the front of the classroom.
        block('School wall dado',(xx,-.50,.87),(.12,2.72,.77),'enamel',.034)
        for j in range(6):
            block('Reeded inset',(xx-side*.064,-1.60+j*.436,.87),(.029,.35,.52),'glassdark',.02)
        rod('Dado cap',(xx,front,1.27),(xx,back,1.27),.046,'brass')
    for yy in (front-.08,.47):
        block('School transom',(x,yy,3.20),(3.93,.105,.095),'brass',.025)
    block('School cartouche frame',(x,fy-.07,3.29),(2.04,.105,.36),'brass',.095)
    block('School cartouche enamel',(x,fy-.139,3.29),(1.97,.046,.304),'aubergine',.085)
    text_mesh('School lettering','PASTRY SCHOOL',(x,fy-.17,3.234),.172,M['flour'])
    for side in (-1,1):
        flower('School transom rose',(x+side*1.13,fy-.09,3.23),.148,'icing',.32,True)
    # Runner inlaid with a chain of lozenges at the visitor threshold.
    block('Woven entry runner',(x,-2.16,.487),(2.18,.47,.015),'aubergine',.008)
    for j in range(9):
        block('Runner lozenge',(x+(j-4)*.237,-2.16,.499),(.108,.108,.01),
              'butter' if j%2==0 else 'pink',.004,(0,0,pi/4))
    mixer(x+1.19,-.87)
    # Fluted flan moulds hang under the chalk ledge.
    for j in range(4):
        xx=x-1.28+j*.35
        rod('Copper mould hook',(xx,.34,1.36),(xx,.32,1.25),.010,'brass')
        orb('Copper baking mould',(xx,.315,1.19),(.104,.044,.098),M['bronze'],seg=12)


def mixer(x,y):
    block('Mixer stand',(x,y,.79),(.65,.76,.64),'berrywood',.035)
    block('Marble mixer counter',(x,y,1.12),(.74,.81,.077),'porcelain',.034)
    spin('Glazed mixer foot',(x,y,1.16),[(0,.270),(.06,.28),(.09,.235)],M['enamel'])
    trim('Cast enamel mixer arm',[(x+.16,y+.10,1.22),(x+.20,y+.11,1.48),
         (x+.17,y+.10,1.73),(x+.07,y+.04,1.80),(x-.15,y-.04,1.80)],.078,'enamel')
    orb('Mixer motor housing',(x+.03,y,1.79),(.267,.144,.115),M['icing'],seg=20)
    orb('Mixer speed selector',(x+.10,y-.139,1.78),(.043,.021,.042),M['brass'],seg=12)
    cx,cy=x-.116,y-.046
    spin('Copper mixing bowl',(cx,cy,1.235),[(0,.076),(.043,.102),(.12,.168),
         (.219,.191),(.235,.199),(.245,.183),(.175,.153),(.07,.066)],M['bronze'],28)
    orb('Vanilla batter',(cx,cy,1.421),(.150,.15,.028),M['butter'],seg=18)
    def whisk():
        rod('Whisk spindle',(cx,cy,1.727),(cx,cy,1.52),.021,'brass')
        for i in range(4):
            a=i*pi/2
            trim('Balloon whisk wire',[(cx,cy,1.57),(cx+.078*cos(a),cy+.078*sin(a),1.515),
                 (cx+.080*cos(a+.38),cy+.080*sin(a+.38),1.459),
                 (cx+.035*cos(a+.73),cy+.035*sin(a+.73),1.437)],.009,'brass')
    turn('School_Balloon_Whisk',(cx,cy,1.52),whisk,2,8)


def display_cases():
    group('23 • Sugar arcade')
    for x,y in [(-4.95,-7.44),(2.54,-7.53)]:
        # Open-front vitrines with a fluted silk canopy; the trolley travels behind them.
        for side in (-1,1):
            xx=x+side*1.22
            rod('Vitrine upright',(xx,y+.24,.066),(xx,y+.24,1.50),.031,'brass')
            trim('Scrolled counter bracket',[(xx,y+.22,1.12),(xx,y+.17,1.28),
                 (xx,y-.02,1.38),(xx,y-.27,1.348)],.024,'brass')
        def silk():
            for j in range(13):
                x0=x-1.36+j*2.72/13
                w=2.72/13
                verts=[]; faces=[]
                for k in range(9):
                    a=k*pi/16
                    yy=y+.26-.65*sin(a)
                    zz=.96+.22*cos(a)
                    verts.extend([(x0,yy,zz),(x0+w,yy,zz)])
                    if k: faces.append((2*k-2,2*k,2*k+1,2*k-1))
                obj('Silk vitrine stripe',mesh('Vitrine fabric',verts,faces,True),material=M['icing' if j%2 else 'enamel'])
                points=[(x0,.965),(x0+w,.965)]+[(x0+w*(1+cos(k*pi/10))/2,.954-.077*sin(k*pi/10)) for k in range(11)]
                panel('Scalloped silk valance',points,y-.392,.028,M['icing' if j%2 else 'enamel'])
            for side in (-1,1):
                flower('Vitrine sugar rose',(x+side*1.31,y-.40,.975),.095,'butter',0,True)
        hinge=pivot_parts('West_awning' if x<0 else 'East_awning',(x,y+.26,1.18),silk)
        hinge.location.z+=.34
        keys=[]
        for half in range(49):
            second=half*.5
            carriage_x=rail_curve(delivery_progress(second))[0]
            lift=max(0,min(1,(2.55-abs(carriage_x-x))/.94))
            keys.append((second,(-radians(74)*lift*lift*(3-2*lift),0,0)))
        prop_keys(hinge,'rotation_euler',keys,hinge.name+'_Service')


def rose_dormer():
    group('24 • Rose window and flowering tea-room eaves')
    x,y,z=1.85,1.63,5.35
    # The projecting gable lands on the pitched tea-room roof, clear of its chimney.
    outline=[(x-1.12,z-.64),(x+1.12,z-.64),(x+1.12,z+.22),
             (x+.83,z+.64),(x+.42,z+.85),(x,z+1.15),(x-.42,z+.85),
             (x-.83,z+.64),(x-1.12,z+.22)]
    panel('Projecting rose dormer',outline,y,.96,M['aubergine'])
    for side in (-1,1):
        eave=[(x+side*u,h+z) for u,h in [(1.26,.13),(1.11,.35),(.86,.65),(.50,.84),(.25,.99),(0,1.23)]]
        for (a,h),(b,k) in zip(eave,eave[1:]):
            verts=[(a,y-.17,h),(b,y-.17,k),(b,y+1.14,k),(a,y+1.14,h)]
            obj('Dormer enamel hood',mesh('Dormer hood',verts,[(0,1,2,3)] if side<0 else [(3,2,1,0)]),material=M['enamel'])
        trim('Dormer carved bargeboard',[(a,y-.18,h) for a,h in eave],.061,'brass')
        trim('Porcelain gable moulding',[(a,y-.158,h-.094) for a,h in eave],.035,'porcelain')
    fy=y-.055
    orb('Rose-window opaline glass',(x,fy,z+.13),(.69,.064,.66),M['roseglass'],seg=32)
    ellipse('Rose-window gilt came',x,fy-.032,z+.13,.72,.69,.043,'brass')
    ellipse('Rose-window frame',x,fy-.018,z+.13,.776,.745,.047,'paint')
    for j in range(8):
        a=j*pi/4
        pts=[]
        for k in range(25):
            t=k*2*pi/24
            u=.37-.28*cos(t)
            v=.122*sin(t)*(1-.24*cos(t))
            pts.append((x+u*cos(a)-v*sin(a),fy-.084,z+.13+u*sin(a)+v*cos(a)))
        sweep('Rose petal lead',pts,.021,M['brass'],7)
        panel('Rose petal glass',[(xx,zz) for xx,yy,zz in pts[:-1]],fy-.076,.018,
              M['violetglass' if j%2 else 'opalglass'])
    flower('Heart of rosette',(x,fy-.088,z+.13),.151,'butter',0,True)
    spin('Roof fleuron',(x,y+.02,z+1.16),[(0,.09),(.11,.12),(.18,.054),(.36,.033)],M['brass'],16)
    star('Dormer star',x,y+.02,z+1.57,.139,'moonmilk')
    # Wisteria follows the gutter and falls between the window and the right-hand post.
    points=[(.01,.99,4.64),(.62,.98,4.58),(1.45,.96,4.66),(2.25,.96,4.62),
            (3.04,.95,4.56),(3.68,.95,4.65),(4.06,.97,4.38),(4.09,.98,3.92)]
    trim('Eave vine',points,.027,'olive')
    for j in range(19):
        xx=.12+.211*j
        yy=.94-.050*cos(j*2.2)
        top=4.635+.040*sin(j*1.6)
        drop=.16+.27*(.5+.5*cos(j*.9))**2
        if j>15: drop+=.075*(j-15)
        orb('Wisteria leaf',(xx-.055,yy,top),(.11,.050,.043),M['mint' if j%3 else 'olive'],(0,.44*(-1)**j,0),12)
        trim('Wisteria raceme',[(xx,yy,top),(xx+.033,yy-.023,top-.55*drop),
             (xx+.012,yy-.017,top-drop)],.010,'olive')
        for k in range(6):
            t=k/6
            r=.057*(1-.65*t)
            orb('Pea blossom',(xx+.047*cos(k*2.4)*(1-t),yy-.046+.028*sin(k*2.4),top-.05-t*drop),
                (r,.82*r,1.29*r),M[('patch','piping','sage')[(j+k//3)%3]],seg=10)


def build():
    for name,args in {'enamel':('694577',.24,.34),'aubergine':('472d51',.30,.30),
                      'honey':('ffcc85',.35,.10,.27),'moonmilk':('ffe6ad',.25,.14,1.16),
                      'roseglass':('f7abad',.19,.30,.25),'violetglass':('977dbb',.18,.42,.10),
                      'opalglass':('e8c8ec',.23,.35,.21)}.items():
        mat(name,*args)
    clocktower()
    school_vault()
    display_cases()
    rose_dormer()
