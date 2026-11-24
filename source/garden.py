"""Patisserie, ornamental fountain and flowering terrace."""
from studio import *
from rooftop import block, rod, trim, plant

M=materials


def heart(name, x,y,z, scale, key):
    n=48
    outline=[]
    for j in range(n):
        a=2*pi*j/n
        u=16*sin(a)**3
        v=13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)+2
        outline.append((x+scale*u/32,z+scale*v/32))
    return panel(name,outline,y,scale*.065,M[key])


def bow(name,x,y,z,sc,key):
    # Two rounded silk loops and curved hanging ribbons.
    for side in (-1,1):
        # A closed ribbon curls away from the viewer and folds back into the knot.
        verts,faces,hem=[],[],[]
        for j in range(49):
            a=2*pi*j/48
            u=(1-cos(a))*.5
            dx=side*(.028+.56*u)*sc
            dz=(.19*u+.172*sin(a)*(.45+.55*u))*sc
            dy=(.070*u-.090*sin(a))*sc
            center=Vector((x+dx,y+dy,z+dz))
            normal=Vector((-side*cos(a),0,sin(a))).normalized()
            width=(.044+.102*u)*sc
            for k in range(10):
                t=k*2*pi/10
                off=Vector((0,cos(t)*width,0))+normal*(.029*sc*sin(t)-.046*sc*cos(t))
                verts.append(center+off)
                if j:
                    i=j*10+k
                    faces.append((i-10,j*10+(k+1)%10-10,j*10+(k+1)%10,i))
            hem.append(center+Vector((0,-width,0))+normal*.047*sc)
        obj(name+' folded velvet loop',mesh(name+' velvet',verts,faces,True),material=M[key])
        sweep('Ribbon embroidered edge',hem,.009*sc,M['piping'],7)
        outline=[(x,z),(x+side*.09*sc,z-.18*sc),(x+side*.18*sc,z-.34*sc),(x+side*.32*sc,z-.46*sc),
                 (x+side*.23*sc,z-.38*sc),(x+side*.37*sc,z-.38*sc),(x+side*.27*sc,z-.26*sc),(x+side*.21*sc,z-.09*sc)]
        panel('Notched ribbon end',outline,y+.01,.034,M[key])
    orb(name+' knot',(x,y-.09*sc,z),(.133*sc,.125*sc,.136*sc),M['pink'],seg=22)
    heart('Gilt ribbon brooch',x,y-.211*sc,z,.143*sc,'brass')
    heart('Blush brooch enamel',x,y-.224*sc,z,.108*sc,'icing')


def lamp(name,x,y,z,sc=.8):
    spin('Brass lamp base',(x,y,z),[(0,.17*sc),(.04*sc,.18*sc),(.08*sc,.12*sc),(.12*sc,.10*sc)],M['bronze'],16)
    orb(name,(x,y,z+.32*sc),(.14*sc,.14*sc,.22*sc),M['lamp'],seg=18)
    for i in range(6):
        a=i*pi/3
        rod('Lantern rib',(x+.108*sc*cos(a),y+.108*sc*sin(a),z+.14*sc),(x+.112*sc*cos(a),y+.112*sc*sin(a),z+.47*sc),.012*sc,'bronze')
    spin('Lantern dome',(x,y,z+.45*sc),[(0,.154*sc),(.044*sc,.173*sc),(.09*sc,.15*sc),(.18*sc,.045*sc),(.22*sc,.029*sc)],M['bronze'],16)


def flower(name,pos,r,key,rot=0, upright=False):
    x,y,z=pos
    for j in range(5):
        a=j*2*pi/5+rot
        p=obj(name,petal_mesh(),(x,y-.035 if upright else y,z),M[key])
        p.scale=(r,r,r)
        p.rotation_euler=(pi/2,-a,0) if upright else (0,0,a)
    orb('Flower centre',(x,y-.063,z) if upright else (x,y,z+r*.14),(r*.24,)*3,M['flower'],seg=10)


def bun(x,y,z,scale):
    def pastry(name,dx,dy,dz,rx,ry,rz,finish):
        return orb(name,(x+dx*scale,y+dy*scale,z+dz*scale),(rx*scale,ry*scale,rz*scale),M[finish],seg=16)
    pastry('Milk brioche',0,0,.084,.152,.118,.091,'brioche')
    for side in (-1,1):
        pastry('Brioche ear',side*.098,.016,.154,.046,.045,.053,'brioche')
        pastry('Chocolate eye',side*.050,-.099,.104,.012,.009,.012,'shade')
    pastry('Iced button nose',0,-.113,.086,.016,.009,.011,'icing')
    trim('Sugar glaze seam',[(x+t*scale,y+(.017+.031*cos(t*18))*scale,z+(.178-.8*t*t)*scale)
         for t in (-.08,-.04,0,.04,.08)],.009*scale,'butter')


def shop():
    group('10 • Miette patisserie and dessert counter')
    x=-7.43
    block('Patisserie step',(x,-.27,.198),(3.55,2.28,.13),'cream',.068)
    block('Raised checkered terrace',(x,-.37,.271),(3.39,2.01,.09),'mortar',.019)
    for i in range(8):
        for j in range(5):
            block('Glazed checker tile',(x-1.442+.412*i,-1.18+.401*j,.312),(.397,.388,.055),
                  'cream' if (i+j)%2 else 'sage',.012)
    # Framed open shop front with a darker, recessed interior.
    block('Pastry counter enclosed back wall',(x,2.565,1.70),(3.36,.17,2.80),'berrywood',.031)
    block('Flocked mauve beadboard',(x,2.457,.808),(3.21,.083,.97),'green',.023)
    for j in range(12):
        xx=x-1.49+j*.272
        block('Pastry wall raised wainscot bead',(xx,2.396,.83),(.023,.025,.88),'paint',.007)
    for z in (1.30,1.89,2.43):
        block('Recessed pastry rack',(x,2.272,z),(2.02,.40,.065),'oak',.018)
    for j in range(6):
        xx=x-.84+j*.33
        if j%2:
            spin('Pastel preserve jar',(xx,2.21,1.928),[(0,.081),(.028,.108),(.251,.106),(.281,.085)],M['pink' if j<3 else 'sage'],16)
            spin('Gold preserve lid',(xx,2.21,2.208),[(0,.089),(.028,.089)],M['brass'],13)
        else:
            for i in range(2):
                orb('Lavender teacup stack',(xx,2.21,2.000+i*.114),(.108,.106,.071),M['frost'],seg=16)
        bread=orb('Flower-glazed bakery loaf',(xx,2.247,1.401),(.136,.114,.098),M['tilelip'],seg=18)
        for i in range(3):
            run=xx-.059+i*.058
            trim('Hand scored loaf seam',[(run-.018,2.185,1.465),(run,2.235,1.494),(run+.024,2.272,1.482)],.006,'cream')
        spin('Patterned tin',(xx,2.21,2.46),[(0,.088),(.035,.105),(.158,.105),(.181,.092)],M[['cushion','paint','sage'][j%3]],15)
    for xx in (x-1.61,x+1.61):
        if xx<x:
            block('Patisserie side wall',(xx,1.49,1.70),(.22,2.06,2.80),'green',.04)
        else:
            for y in (.83,2.35):
                block('Shop passage jamb',(xx,y,1.70),(.22,.33,2.80),'green',.034)
            block('Shop passage lintel',(xx,1.58,2.72),(.25,1.81,.77),'green',.029)
        block('Front painted pilaster',(xx,.34,1.73),(.29,.35,2.77),'sage',.027)
        for zz in (.43,2.56):
            block('Pilaster moulding',(xx,.32,zz),(.44,.44,.13),'cream',.026)
    block('Pastry counter front',(x,.20,.77),(3.02,.96,.90),'green',.039)
    for j in range(5):
        xx=x-1.19+j*.594
        block('Counter raised panel',(xx,-.296,.773),(.525,.067,.60),'sage',.027)
        block('Counter inner panel',(xx,-.333,.77),(.435,.029,.477),'paint',.017)
        heart('Brass panel inlay',xx,-.353,.77,.17,'brass')
    block('Polished marble counter',(x,.16,1.24),(3.20,1.15,.119),'cream',.046)
    block('Marble counter gilt edge',(x,-.414,1.218),(3.13,.021,.031),'brass',.006)
    for zz in (1.31,1.84,2.31):
        for side in (-1,1):
            block('Side pastry shelf',(x+side*1.23,2.23,zz),(.58,.45,.068),'oak',.018)
    for j,dx in enumerate(( -1.37,-1.12,1.12,1.36)):
        xx=x+dx
        spin('Glass preserve jar',(xx,2.21,1.88),[(0,.085),(.022,.108),(.234,.107),(.266,.084),(.290,.077)],M[['pink','sage','window'][j%3]],16)
        spin('Scalloped jar lid',(xx,2.21,2.158),[(0,.087),(.045,.087)],M['brass'],16)
    for j,dx in enumerate((-1.37,-1.11,1.11,1.37)):
        xx=x+dx
        spin('Stacked teacups',(xx,2.24,2.345),[(0,.073),(.03,.088),(.17,.142),(.18,.146),(.18,.114),(.08,.066)],M['cream'],18)
        trim('Gilt cup handle',[(xx+.125,2.24,2.49),(xx+.205,2.24,2.48),(xx+.198,2.24,2.41),(xx+.115,2.24,2.39)],.018,'brass')

    def cake(xx,yy,z,sc,col):
        spin('Gilded cake stand',(xx,yy,z),[(0,.23*sc),(.06*sc,.22*sc),(.09*sc,.075*sc),(.22*sc,.075*sc),(.26*sc,.32*sc),(.30*sc,.34*sc)],M['brass'],24)
        for layer in range(3):
            radius=(.275-layer*.035)*sc
            spin('Sponge and buttercream',(xx,yy,z+(.30+layer*.145)*sc),
                 [(0,radius*.99),(.024*sc,radius),(.125*sc,radius),(.145*sc,radius*.93)],M[col if layer!=1 else 'cream'],24)
            for j in range(12):
                a=j*pi/6
                orb('Piped frosting pearl',(xx+radius*.89*cos(a),yy+radius*.89*sin(a),z+(.43+layer*.145)*sc),(.027*sc,)*3,M['cream'],seg=9)
        flower('Sugar flower',(xx,yy,z+.765*sc),.121*sc,'pink')
    def special():
        cake(x-.91,-.10,1.30,.92,'icing')
        for j in range(3):
            a=j*2*pi/3
            xx,yy=x-.91+.14*cos(a),-.10+.14*sin(a)
            orb('Strawberry crown',(xx,yy,2.009),(.064,.062,.079),M['berry'],seg=16)
        trim('Candied crescent',[(x-1.02,-.10,2.01),(x-1.03,-.10,2.14),
             (x-.97,-.10,2.21),(x-.90,-.10,2.22)],.019,'butter')
    stand=pivot_parts('Cake_turntable',(x-.91,-.10,1.30),special)
    prop_keys(stand,'rotation_euler',[(0,(0,0,0)),(24,(0,0,2*pi))],'Patisserie_Turntable')
    for fc in stand.animation_data.action.layers[0].strips[0].channelbag(stand.animation_data.action_slot).fcurves:
        for key in fc.keyframe_points: key.interpolation='LINEAR'
    spin('Miette offering saucer',(x+.11,-.205,1.30),[(0,.175),(.027,.215),(.045,.20)],M['porcelain'])
    bun(x+.11,-.205,1.344,.94)
    cake(x+.84,.29,1.30,.81,'sage')
    for j in range(7):
        a=j*2*pi/7
        xx,yy=x+.82+.256*cos(a),.94+.20*sin(a)
        orb('Macaron shell',(xx,yy,1.369),(.085,.073,.038),M[['pink','sage','flower'][j%3]],seg=14)
        orb('Macaron filling',(xx,yy,1.347),(.078,.07,.021),M['cream'],seg=14)
        orb('Macaron lower shell',(xx,yy,1.327),(.083,.073,.032),M[['pink','sage','flower'][j%3]],seg=14)
    spin('Macaron serving plate',(x+.82,.94,1.299),[(0,.33),(.018,.34),(.035,.31)],M['cream'],28)
    # Continuous curved striped awning with a separately scalloped valance.
    width=3.62
    for j in range(13):
        l=x-width/2+j*width/13
        r=l+width/13+.004
        verts=[]
        for k in range(9):
            t=k/8
            y=.59-1.03*t
            z=3.15-.29*t*t-.032*t
            verts.extend([(l,y,z),(r,y,z)])
        o=obj('Curved awning stripe',mesh('Woven awning',verts,[(i,i+1,i+3,i+2) for i in range(0,16,2)],True),material=M['pink' if j%2 else 'cream'])
        outline=[(l,2.83),(r,2.83)]+[(r-(r-l)*k/12,2.77-.105*sin(k*pi/12)) for k in range(13)]
        panel('Scalloped valance',outline,-.45,.035,M['pink' if j%2 else 'cream'])
    rod('Awning gilt hem',(x-1.82,-.438,2.830),(x+1.82,-.438,2.830),.016,'brass')
    block('Mansard roof',(x,1.48,3.08),(3.68,2.38,.20),'green',.075)
    # Tiny standing copper seams and sculpted roof ornament.
    for j in range(12):
        xx=x-1.67+j*.306
        block('Lavender roof standing seam',(xx,1.45,3.188),(.036,2.22,.051),'seam',.01)
    block('Marquee plaque',(x,.23,3.39),(2.65,.195,.72),'green',.085)
    block('Rounded sign border',(x,.112,3.39),(2.50,.042,.60),'brass',.065)
    block('Porcelain sign inset',(x,.080,3.39),(2.43,.024,.535),'berrywood',.049)
    text_mesh('Marquee lettering','F E L I N E',(x,.057,3.362),.234,M['flour'])
    text_mesh('Counter signature','P A T I S S E R I E',(x,.054,3.223),.086,M['butter'])
    for side in (-1,1):
        heart('Marquee heart',x+side*1.02,.052,3.39,.17,'pink')
    bow('Porcelain ribbon',x,.035,4.16,1.52,'cushion')
    lamp('Glow_shop_left',x-1.37,-.01,1.30,.83)
    lamp('Glow_shop_right',x+1.37,-.01,1.30,.83)


def terrace():
    group('11 • Fountain and ornamental terrace')
    for step in range(3):
        block('Terrace entrance step',(-4.6,-4.63-step*.22,-.035-step*.17),(2.05+step*.14,.52,.18),'stone',.057)
    for j in range(64):
        a=j*2*pi/64
        r=1+.078*sin(3*a+.22)+.065*sin(5*a-.5)+.021*sin(8*a+.2)
        x,y=1.52+2.60*r*cos(a),-2.17+1.34*r*sin(a)
        a2=a+.017
        r2=1+.078*sin(3*a2+.22)+.065*sin(5*a2-.5)+.021*sin(8*a2+.2)
        tangent=math.atan2(-2.17+1.34*r2*sin(a2)-y,1.52+2.60*r2*cos(a2)-x)
        block('Glazed pool coping',(x,y,.160),(.29,.22,.105),'tilelip' if j%4==0 else 'cream',.038,(0,0,tangent))
    x,y=1.57,-2.24
    spin('Fountain pedestal',(x,y,.15),[(0,.41),(.055,.40),(.125,.26),(.27,.16),(.67,.17),(.79,.28)],M['sage'],36)
    spin('Porcelain fountain bowl',(x,y,.85),[(0,.27),(.09,.39),(.21,.61),(.27,.67),(.31,.67),(.32,.57),(.21,.46),(.13,.26)],M['cream'],40)
    orb('Pink glazed bowl water',(x,y,1.118),(.563,.563,.02),M['glasslight'],seg=40)
    spin('Fountain brass nozzle',(x,y,1.14),[(0,.19),(.07,.17),(.10,.10),(.26,.075),(.30,.098)],M['brass'],24)
    for j in range(10):
        a=j*pi/5
        flower('Porcelain relief',(x+.509*cos(a),y+.509*sin(a),1.032),.063,'pink',a)
    for j,(x,y,r) in enumerate([(2.92,-2.68,.24),(.15,-2.72,.19),(2.87,-1.62,.16),(.39,-1.81,.17),(3.39,-2.3,.17)]):
        orb('Floating lily pad',(x,y,.166),(r*1.22,r*.93,.025),M['leaf'],(0,.02,j*1.8),seg=20)
        if j!=3: flower('Water lily',(x,y,.20),r*.65,'pink' if j%2 else 'cream',j)
    # A low ornamental railing keeps the foreground open and catches edge light.
    for a,b in [(-7.43,-5.9),(-3.43,-1.62),(4.05,4.55),(6.10,6.56)]:
        for z in (.37,.88):
            rod('Balustrade rail',(a,-4.36,z),(b,-4.36,z),.032,'bronze')
        count=int((b-a)/.20)
        for j in range(count+1):
            x=a+(b-a)*j/count
            rod('Baluster',(x,-4.36,.23),(x,-4.36,.90),.024,'green')
        for x in (a,b):
            orb('Baluster finial',(x,-4.36,.945),(.055,.055,.061),M['brass'],seg=12)
    for j,(x,y,z) in enumerate([(-7.44,-2.04,.15),(-4.0,-2.38,.15),(-1.27,-3.87,.15),(3.84,-3.81,.15),(6.30,-2.65,.15),(6.21,.4,.15)]):
        lamp('Glow_path_'+str(j),x,y,z,1.06 if j in (0,4) else .84)
    for x,y,scale in [(5.69,-1.1,1.14),(5.07,-1.47,.72),(6.08,-1.91,.90),(-7.06,-1.43,.83),(-3.76,-3.08,.74)]:
        plant('Terrace flowers',x,y,.146,scale,True)
    for j in range(7):
        a=-.84+j*.28
        x,y=5.42+1.07*cos(a),-1.67+1.11*sin(a)
        block('Radial lavender bench slat',(x,y,.52),(.48,.305,.07),'sage',.022,(0,0,a))
        if j%2==0: rod('Bench cast iron foot',(x,y,.15),(x,y,.49),.065,'iron')
    for x,y in [(6.28,-1.91),(6.40,-1.64)]:
        orb('Scalloped bench cushion',(x,y,.60),(.19,.17,.096),M['cushion'],seg=22)


def canopy():
    group('12 • Flowering tree, wisteria and suspended lights')
    x,y=5.15,1.52
    spin('Tree planter',(x,y,.15),[(0,.59),(.08,.66),(.55,.74),(.63,.79),(.72,.79),(.72,.68),(.60,.65)],M['tile'],36)
    orb('Moss beneath tree',(x,y,.76),(.67,.67,.07),M['olive'],seg=28)
    root=(x,y,.75)
    bend=(x-.35,y-.06,2.02)
    fork=(x-.21,y-.09,3.37)
    curve('Flowering plum trunk',[root,(x-.09,y-.02,1.27),bend,fork,(x+.16,y-.20,4.48)], [.29,.225,.17,.135,.056],M['wood'],16)
    for j,(dx,dy,z) in enumerate([(-1.39,-.08,4.52),(-.83,-.65,5.13),(.45,-.65,5.32),(1.12,-.06,4.78),(1.29,.48,3.97),(.35,.69,5.48),(-.83,.63,4.83)]):
        end=Vector((x+dx,y+dy,z))
        start=Vector(fork if j>1 else bend).lerp(Vector(fork),.55)
        mid=start.lerp(end,.53); mid.z+=.31
        curve('Swept plum branch',[start,mid,end],[.13,.085,.022],M['wood'],12)
        for k in range(5):
            a=j*1.3+k*2.4
            target=mid.lerp(end,.43+.13*k)+Vector((.47*cos(a),.44*sin(a),.18*sin(a*1.9)+.24))
            curve('Blossom twig',[mid.lerp(end,.38+.12*k),target],[.038,.012],M['oak'],7)
            for n in range(7):
                q=target+Vector((rng.uniform(-.37,.37),rng.uniform(-.33,.33),rng.uniform(-.24,.28)))
                c=['cushion','pink','paint','cream','sage'][(n+k+j)%5]
                orb('Plum blossom cluster',q,(rng.uniform(.18,.30),rng.uniform(.16,.278),rng.uniform(.12,.22)),M[c],seg=11)
                if n%2==0: flower('Open blossom',(q.x,q.y-.13,q.z+.056),.12,c,a,True)
    for x,y,z in [(4.36,.96,3.86),(5.27,.81,4.25),(6.16,1.31,3.68)]:
        trim('Lantern suspension',[(x,y,z+.62),(x+.01,y,z+.18),(x,y,z)],.012,'bronze')
        lamp('Glow_tree',x,y,z-.41,.77)
    # Bell under the eaves. These few meshes are bound to a single moving pivot.
    pivot=obj('Wind_chime',None,(3.02,.78,4.11))
    for j in range(5):
        a=j*2*pi/5
        p=(.095*cos(a),.095*sin(a),-.27-j*.046)
        o=rod('Chime thread',(0,0,0),p,.009,'bronze'); o.parent=pivot
        o=spin('Copper chime tube',p,[(0,.032),(.13,.032)],M['brass'],14); o.parent=pivot
    for t,z in [(0,0),(1.7,0),(2.7,13),(3.3,-8),(4.0,5),(4.7,-2),(5.4,0),(16,0)]:
        pivot.rotation_euler.y=math.radians(z)
        pivot.keyframe_insert('rotation_euler',frame=round(t*24)+1)
    pivot.animation_data.action.name='Chime_Garden_Breeze'


def build():
    shop()
    terrace()
    canopy()
    tea_terrace()
    roof_frieze()


def tea_terrace():
    group('13 • Tea table, parasol and garlands')
    tx,ty=-4.52,-2.53
    spin('Pink café table foot',(tx,ty,.15),[(0,.27),(.071,.30),(.12,.20),(.44,.10),(.78,.08),(.83,.18)],M['iron'],28)
    spin('Round marble tabletop',(tx,ty,.926),[(0,.57),(.03,.61),(.073,.61),(.09,.58)],M['cream'],36)
    spin('Tabletop brass reveal',(tx,ty,.96),[(0,.615),(.021,.615)],M['brass'],36)
    for j in range(2):
        x,y=tx+(-.25+.47*j),ty+(.15-.3*j)
        spin('Teacup saucer',(x,y,1.013),[(0,.125),(.03,.155),(.035,.111)],M['pink'],24)
        spin('Fine porcelain teacup',(x,y,1.05),[(0,.068),(.05,.078),(.13,.123),(.144,.123),(.144,.103),(.078,.065)],M['cream'],24)
        orb('Steeped tea',(x,y,1.171),(.10,.10,.013),M['oak'],seg=16)
        trim('Teacup handle',[(x+.092,y,1.168),(x+.168,y,1.161),(x+.161,y,1.112),(x+.086,y,1.096)],.014,'brass')
    orb('Enamel folded napkin',(tx-.10,ty-.31,1.026),(.125,.089,.023),M['sage'],seg=16)
    heart('Sugar heart on the napkin',tx-.12,ty-.34,1.068,.115,'pink')
    for side in [-1,1]:
        x,y=tx+side*.81,ty+.12
        spin('Velvet café stool',(x,y,.15),[(0,.17),(.05,.19),(.11,.085),(.39,.073),(.435,.23),(.46,.24)],M['iron'],24)
        orb('Velvet café stool seat',(x,y,.67),(.26,.25,.093),M['cushion'],seg=20)
        curve('Scroll chair back',[(x+side*.15,y+.10,.60),(x+side*.20,y+.20,.95),
            (x+side*.28,y+.24,1.04),(x+side*.37,y+.22,1.02),(x+side*.37,y+.14,.94)],.027,M['bronze'])
    # Rosette terrace pavers and a wall-mounted bouquet tie the garden to the café.
    for j in range(7):
        x=-3.33+j*.43
        for k in range(4):
            y=-1.69-k*.43-(j%2)*.22
            if k not in (0,3) or j%2==0:
                pts=[(x+.078*cos(a*pi/2),y+.078*sin(a*pi/2),.146) for a in range(4)]
                obj('Glazed ceramic floor diamond',mesh('Ceramic diamond',pts,[(0,1,2,3)]),material=M['sage' if j%3 else 'pink'])
    pendulum=obj('Garland_breeze',None,(-7.19,.13,3.02))
    cord=[(0,0,0),(.83,.075,-.24),(1.62,.09,-.33),(2.62,.16,-.16),(3.71,.19,.05)]
    o=trim('Festoon silk cord',cord,.013,'bronze');o.parent=pendulum
    for j in range(12):
        t=(j+1)/13
        x=3.71*t; y=.19*t-.012
        z=-.32*sin(pi*t)+.05*t
        o=panel('Silk pennant',[(x-.108,z),(x+.108,z+.019),(x+.031,z-.239)],
                y,.020,M[['cream','pink','cushion','sage'][j%4]])
        o.parent=pendulum
    for t,z in [(0,0),(3.54,0),(4.12,-6.5),(4.7,4.5),(5.19,-3.7),(5.76,2.4),(6.40,0),(16,0)]:
        pendulum.rotation_euler.x=math.radians(z)
        pendulum.keyframe_insert('rotation_euler',frame=round(t*24)+1)
    pendulum.animation_data.action.name='Garland_Breeze'
    # Rim of trailing flowers brightens the dormant roof above Marmalade.
    trim('Cascading flower stems',[(-1.78,1.05,4.06),(-1.6,.955,3.91),(-1.22,1.01,3.76),(-.97,1.02,3.36)],.026,'olive')
    for j in range(12):
        x=-1.75+j*.065
        y=.96-.04*sin(j*1.48)
        z=4.08-.037*j-.0033*j*j
        flower('Trailing wisteria floret',(x,y,z),.081-.002*j,['pink','paint','sage'][j%3],j,True)


def roof_frieze():
    group('14 • Slate, brass and carved trim')
    for row in range(6):
        for j in range(23):
            x=-1.80+j*.259+(row%2)*.104
            y=1.18+.308*row
            z=4.238+(y-1.18)*.385
            block('Individually laid lavender slate',(x,y,z),(.251,.346,.044),
                ['slate','slate_mauve','slate_dusk','slate','slate'][(j+row*3)%5],.02,(.37,0,0))
    for x in (-1.75,3.84):
        block('Carved facade upright',(x,1.284,2.2),(.14,.14,3.62),'paint',.014)
        for z in (.41,3.99):
            block('Facade moulding capital',(x,1.225,z),(.27,.20,.15),'cream',.022)
    for j in range(15):
        x=-1.69+j*.371
        orb('Cutwork cornice pearl',(x,1.199,3.98),(.031,.035,.028),M['brass'],seg=10)
    for j in range(5):
        x=.61+j*.43
        heart('Sill relief heart',x,.308,2.143,.104,'tilelip')
    # Warm brass stars on the plaster and a tiny enamel paw above the letterbox.
    for dx,dz,scale in [(0,0,.24),(-.25,.13,.094),(.19,.19,.088),(.22,-.16,.067)]:
        x,z=3.59+dx*.60,1.39+dz*.64
        star=[(x+scale*(1 if i%2==0 else .29)*cos(pi/2+i*pi/4),
               z+scale*(1 if i%2==0 else .29)*sin(pi/2+i*pi/4)) for i in range(8)]
        panel('Gilded sparkle ornament',star,1.268,.021,M['brass'])


def raised_terraces():
    """Lay the existing cat stations over three connected elevations."""
    offsets={
        '02 • Attic, arched joinery and shutters':.43,
        '03 • Catwalk, iron brackets and rain pipe':.43,
        '04 • Rooftop cold frame and garden':.20,
        '10 • Miette patisserie and dessert counter':.68,
        '12 • Flowering tree, wisteria and suspended lights':.43,
        '14 • Slate, brass and carved trim':.43,
    }
    for name,dz in offsets.items():
        for o in bpy.data.collections[name].objects:
            if o.parent is None: o.location.z+=dz
    for o in bpy.data.collections['06 • Joinery, hardware and rooftop details'].objects:
        if not o.name.startswith(('Seed','Spare terracotta','Empty pot')):
            o.location.z+=.43
    for o in bpy.data.collections['07 • Seedlings under glass and open casement'].objects:
        o.location.z+=.20 if o.name.startswith(('Glasshouse','Propagation')) else .43
    for o in bpy.data.collections['13 • Tea table, parasol and garlands'].objects:
        if o.name=='Garland_breeze':
            o.location.z+=.68
        elif o.name.startswith(('Cascading','Trailing wisteria')):
            o.location.z+=.43

    group('15 • Landings, ornamental steps and flowering arch')

    def shelf(name,verts,low,high,material):
        n=len(verts)
        pts=[(x,y,z) for z in (low,high) for x,y in verts]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        return obj(name,mesh(name,pts,faces),material=M[material])

    def footing(name,verts,top):
        shelf(name+' retaining wall',verts,.14,top-.09,'mortar')
        shelf(name+' porcelain coping',verts,top-.09,top,'stone')
        for j,(a,b) in enumerate(zip(verts,verts[1:]+verts[:1])):
            ax,ay=a; bx,by=b
            if ay>2.8 and by>2.8: continue
            dx,dy=bx-ax,by-ay
            length=math.hypot(dx,dy)
            if length<.24: continue
            n=max(1,round(length/.33))
            for i in range(n):
                t=(i+.5)/n
                x,y=ax+t*dx+.024*dy/length,ay+t*dy-.024*dx/length
                z=top-.20+(i%3==1)*.016
                block(name+' hand-glazed masonry',(x,y,z),(length/n-.016,.067,.135),
                      'brick'+str((i+j*2)%5),.018,(0,0,math.atan2(dy,dx)))

    footing('Bakery shared landing',[(-9.15,-.86),(-8.93,-1.21),(-8.63,-1.43),(-8.23,-1.55),
        (-6.12,-1.55),(-5.52,-1.23),(-4.91,-.97),(-2.03,-.94),(-1.91,-.52),(-1.91,3.65),(-9.15,3.65)],.872)
    for i in range(4):
        z=.143+(4-i)*.149
        w=1.48+i*.11
        y=-1.49-i*.237
        block('Pastry terrace stair riser',(-7.48,y,(z+.134)/2),(w,.405,z-.134),'mortar',.025)
        block('Pastry terrace stair tread',(-7.48,y-.035,z),(w+.061,.44,.087),'cream',.044)
    lamp('Glow_stair_post',-8.50,-1.41,.834,.54)
    lamp('Glow_stair_post',-6.53,-1.40,.834,.54)
    footing('Attic terrace',[(-2.12,.72),(-1.93,.44),(-1.59,.34),(-.55,.36),(.17,.49),
        (.74,.69),(2.91,.57),(3.71,.72),(4.16,1.04),(4.22,3.57),(-2.12,3.57)],.58)
    for k in range(3):
        y=.56-k*.226
        z=.15+(.39-k*.135)
        block('Attic shell-pink step',(2.63,y,z-.028),(1.36+k*.09,.43,.116),'tilelip',.037)
    footing('Blossom mound',[(4.24,.37),(4.55,.03),(5.1,-.11),(5.92,-.025),(6.47,.30),(6.69,.74),
        (6.73,2.65),(6.46,3.08),(4.63,3.08),(4.25,2.78)],.579)
    for i in range(5):
        x=4.5+.40*i
        flower('Bordered garden stepping tile',(x,.25+.13*sin(i*.9),.594),.112,'cream',i)
    for x,y,sc in [(4.47,.32,.56),(5.94,.23,.62),(6.48,.62,.57),(-7.37,-1.07,.53),(-4.43,-.92,.61)]:
        plant('Landing flower urn',x-1.60 if x<0 else x,y,.58 if x>0 else .872,sc,True)
    # An iron and gilt flowering arch creates a passage and backs the tree-shaped composition.
    x,y,z=-3.82,-.64,.89
    for depth in (-.102,.102):
        points=[(x-1.13,y+depth,z),(x-1.13,y+depth,2.53)]
        points.extend((x+1.13*cos(pi-j*pi/36),y+depth,2.53+1.04*sin(j*pi/36)) for j in range(1,37))
        points.append((x+1.13,y+depth,z))
        sweep('Rounded garden arch',points,.041,M['bronze'],9)
    for idx in range(17):
        a=idx*pi/16
        xx,zz=x+1.13*cos(a),2.53+1.04*sin(a)
        rod('Garden arch crosspiece',(xx,y-.11,zz),(xx,y+.11,zz),.025,'sage')
    for side in (-1,1):
        for j in range(10):
            zz=.64+j*.201
            xx=x+side*(1.13+.046*cos(j*.94))
            flower('Arch climbing rose',(xx,y-.132,zz),.092+(.03 if j%3==0 else 0),'pink' if (j+side)%3 else 'frost',j,True)
            leaf=orb('Arch curled leaf',(xx+side*(.11 if j%2 else -.10),y-.053,zz+.056),(.067,.03,.116),M['mint'],(0,side*.57,0),seg=10)
    for j in range(11):
        a=.18+j*(pi-.36)/10
        xx,zz=x+1.16*cos(a),2.59+1.04*sin(a)
        flower('Top arch spray',(xx,y-.11,zz),.127+.028*sin(j),'pink' if j%3 else 'frost',a,True)
    for j in range(9):
        xx=x-.88+j*.22
        zz=2.70-.27*cos((xx-x)*1.8)
        if j in (0,8):
            top=2.53+1.04*math.sqrt(max(0,1-((xx-x)/1.13)**2))
            lamp('Glow_arch',xx,y+.014,zz,.40)
            rod('Arch pendant fine copper chain',(xx,y+.014,zz+.264),(xx,y+.014,top),.009,'bronze')
            orb('Pendant beaded chain knot',(xx,y+.014,top-.063),(.018,.018,.026),M['brass'],seg=12)
    for j in range(24):
        a=j*pi/12
        x,y=1.63+.82*cos(a),.80+.404*sin(a)
        orb('Velvet cushion edge stitch',(x,y,2.735),(.031,.010,.010),M['piping'],
            (0,0,a+pi/2),seg=9)
    # A small carved paw medallion marks the start of the garden path.
    for j,(xx,yy) in enumerate([(-4.98,-3.42),(-4.52,-3.30),(-4.04,-3.245),(-3.55,-3.17),(-3.07,-3.01),(-2.58,-2.73)]):
        spin('Porcelain paw path tile',(xx,yy,.140),[(0,.17),(.035,.18),(.048,.163)],M['tilelip'],20)
        orb('Porcelain paw pad',(xx,yy-.038,.189),(.072,.054,.008),M['cream'],seg=14)
        for k in (-1,0,1):
            orb('Porcelain toe mark',(xx+k*.055,yy+.038+.015*(1-abs(k)),.191),(.022,.031,.006),M['cream'],seg=12)
