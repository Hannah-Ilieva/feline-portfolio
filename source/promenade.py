"""The lower serving gallery, cooling shelves and blossom pavilion. Coordinates are Z-up."""
from studio import *
from rooftop import block, rod, trim
from garden import bun, flower, heart, lamp

M=materials
FLOOR=-.43


def gallery_slab(name, outline, low, high, finish):
    n=len(outline)
    points=[(x,y,z) for z in (low,high) for x,y in outline]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return obj(name,mesh(name,points,faces),material=M[finish])


def rail_curve(u):
    return -7.63+12.88*u, -5.90-.96*sin(pi*u)**2-.19*u


def delivery_progress(seconds):
    if seconds<5: return 0
    if seconds<12: u=(seconds-5)/7
    elif seconds<16: return 1
    else: u=(24-seconds)/8
    return u*u*(3-2*u)


def macarons(x,y,z,col,scale=1):
    for h,rx,rz,finish in [(.047,.147,.057,col),(.087,.137,.025,'butter'),(.127,.147,.052,col)]:
        orb('Almond macaron',(x,y,z+h*scale),(rx*scale,rx*.94*scale,rz*scale),M[finish],seg=14)


def eclair(x,y,z):
    orb('Choux pastry shell',(x,y,z+.084),(.24,.103,.090),M['brioche'],seg=16)
    orb('Blackcurrant glaze',(x,y,z+.14),(.217,.092,.046),M['berry'],seg=16)
    trim('White chocolate zigzag',[(x-.15+j*.047,y+.045*(-1)**j,z+.181-.012*abs(j-3)/3)
         for j in range(7)],.008,'butter')


def build():
    group('19 • Stepped serving gallery')
    # The lower route follows the curved front between the two serving stations.
    for side in (-1,1):
        rail=[]
        for j in range(73):
            x,y=rail_curve(j/72)
            rail.append((x,y+side*.273,FLOOR+.044))
        tangent=Vector((12.88,-.19,0)).normalized()
        rail=[Vector(rail[0])-1.12*tangent,*rail,Vector(rail[-1])+1.12*tangent]
        sweep('Inset delivery rail',rail,.023,M['brass'],8)
    for u in (0,1):
        x,y=rail_curve(u)
        for side in (-1,1):
            block('Porcelain rail stop',(x+(1.14 if u else -1.14),y+side*.273,FLOOR+.098),
                  (.12,.13,.18),'berrywood',.022)
    pastry_islands()
    cooling_rack()
    blossom_pavilion()
    return delivery_cart()


def pastry_islands():
    # Two low counters face the viewer. The service track stays clear behind both.
    for side,(x,y) in enumerate([(-4.95,-7.44),(2.54,-7.53)]):
        block('Low pastry island',(x,y,FLOOR+.20),(2.47,.52,.39),'green',.072)
        block('Island gilt rail',(x,y,FLOOR+.40),(2.55,.57,.041),'brass',.017)
        block('Island marble shelf',(x,y,FLOOR+.45),(2.65,.62,.064),'porcelain',.038)
        for j in range(3):
            xx=x+(j-1)*.80
            block('Rosette island panel',(xx,y-.27,FLOOR+.208),(.72,.034,.267),'sage',.028)
            heart('Enamel cabinet rosette',xx,y-.294,FLOOR+.209,.112,'frost')
            spin('Patisserie scalloped plate',(xx,y,.058),[(0,.218),(.018,.247),(.033,.238)],M['butter'],20)
            if side==0:
                spin('Berry mousse biscuit',(xx,y,.092),[(0,.159),(.052,.174),(.076,.163)],M['brioche'],20)
                orb('Glazed mousse dome',(xx,y,.163),(.160,.16,.146),M[['icing','berry','sage'][j]],seg=20)
                orb('Pearl on the glaze',(xx+.024,y,.307),(.031,.028,.023),M['butter'],seg=10)
            else:
                for k in range(2):
                    eclair(xx,y+(k-.5)*.19,.093)
        for dx in (-1.20,1.20):
            # Open brass ends frame the pastries without putting glass in front of them.
            trim('Curved display end',[(x+dx,y-.21,.056),(x+dx,y-.21,.27),
                 (x+dx,y-.15,.41),(x+dx,y+.10,.46),(x+dx,y+.23,.40),(x+dx,y+.23,.054)],.017,'brass')
        rod('Display shelf back rail',(x-1.20,y+.21,.411),(x+1.20,y+.21,.411),.016,'brass')
    for i in range(3):
        yy=-4.63-i*.26
        top=.137-(i+1)*.143
        block('Salon connecting stair',(5.30,yy,(top+FLOOR)*.5),(1.28+.06*i,.35,top-FLOOR),'mortar',.028)
        block('Salon stair nose',(5.30,yy-.03,top),(1.34+.06*i,.38,.055),'tilelip',.022)
    # Packed orders wait beside the track at the eastern landing.
    for i,(xx,yy,zz) in enumerate([(6.30,-5.08,FLOOR),(6.01,-5.11,FLOOR),(6.30,-5.08,FLOOR+.251)]):
        block('Patisserie takeaway box',(xx,yy,zz+.114),(.311,.266,.213),'pink' if i%2 else 'sage',.028)
        block('Box lid',(xx,yy,zz+.229),(.323,.279,.038),'paint',.014)
        block('Velvet parcel ribbon',(xx,yy,zz+.252),(.043,.272,.009),'berry',.002)
    # A pastry shared at the café table ties the upper and lower service areas together.
    macarons(-4.51,-2.38,1.021,'icing',.85)


def cooling_rack():
    x,y=-7.72,-3.47
    block('Cooling bench painted body',(x,y,.47),(2.43,.89,.63),'green',.07)
    block('Cooling bench stone top',(x,y,.83),(2.56,1.02,.105),'porcelain',.05)
    for xx in (x-.80,x,x+.80):
        block('Bakery cabinet door',(xx,y-.458,.46),(.73,.047,.47),'paint',.036)
        heart('Cabinet pull',xx,y-.499,.53,.10,'brass')
    for side in (-1,1):
        rod('Cooling shelf end',(x+side*1.05,y+.21,.89),(x+side*1.05,y+.21,1.58),.036,'brass')
    block('Raised cooling shelf',(x,y+.19,1.37),(2.22,.34,.065),'wood',.021)
    for i in range(5):
        macarons(x-.83+i*.416,y+.17,1.406,['pink','sage','icing'][i%3],1.12)
    for i in range(4):
        xx=x-.85+i*.55
        spin('Biscuit plate',(xx,y-.17,.886),[(0,.205),(.032,.224),(.043,.199)],M['frost'],18)
        if i%2: eclair(xx,y-.17,.927)
        else: bun(xx,y-.17,.927,1.13)
    text_mesh('Cooling counter lettering','P E T I T S   F O U R S',(x,y-.523,.725),.094,M['butter'])


def blossom_pavilion():
    x,y=5.05,-3.30
    spin('Salon raised dais',(x,y,.14),[(0,1.06),(.12,1.12),(.18,1.09),(.21,1.01)],M['green'],40)
    spin('Salon porcelain floor',(x,y,.348),[(0,1.02),(.058,1.047)],M['porcelain'],40)
    for side in (-1,1):
        xx=x+side*.91
        rod('Rose pavilion upright',(xx,y+.22,.403),(xx,y+.22,2.44),.047,'green')
        spin('Gilt pavilion capital',(xx,y+.22,2.35),[(0,.072),(.09,.102),(.12,.076)],M['brass'],16)
    # Open ribs turn back in depth and leave the view of the kitten free.
    for depth in (-.11,.54):
        arch=[(x+.94*cos(j*pi/26),y+depth,2.39+.53*sin(j*pi/26)) for j in range(27)]
        sweep('Salon arched copper rib',arch,.030,M['brass'],9)
    for j in range(7):
        a=pi*(j+.5)/7
        xx,zz=x+.94*cos(a),2.39+.53*sin(a)
        rod('Pavilion cross rib',(xx,y-.11,zz),(xx,y+.54,zz),.020,'sage',8)
        if j in (0,1,5,6):flower('Pavilion porcelain rose',(xx,y-.12,zz),.099,'icing',a,True)
    spin('Mirrored dessert pedestal',(x-.31,y-.20,.405),[(0,.33),(.055,.35),(.12,.14),
         (.49,.087),(.56,.21),(.60,.44)],M['brass'],24)
    def sweets():
        spin('Porcelain dessert wheel',(x-.31,y-.20,1.005),[(0,.42),(.035,.48),(.065,.46)],M['porcelain'],24)
        for j in range(4):
            a=pi*j/2
            xx,yy=x-.31+.285*cos(a),y-.2+.285*sin(a)
            if j%2:macarons(xx,yy,1.072,'icing' if j==1 else 'sage',.92)
            else:
                spin('Fluted berry tart',(xx,yy,1.072),[(0,.105),(.062,.131),(.071,.12)],M['brioche'],12)
                for k in range(3):
                    orb('Currant',(xx+.052*cos(2*pi*k/3),yy+.052*sin(2*pi*k/3),1.164),(.049,)*3,M['berry'],seg=10)
        flower('Dessert stand finial',(x-.31,y-.20,1.13),.087,'pink')
    wheel=pivot_parts('Salon_turntable',(x-.31,y-.20,1.005),sweets)
    prop_keys(wheel,'rotation_euler',[(t,(0,0,a)) for t,a in
        [(0,0),(11,0),(16,pi),(19,pi),(24,2*pi)]],'Salon_Service')
    orb('Choux velvet cushion',(x+.46,y+.12,.515),(.38,.30,.129),M['cushion'],seg=22)


def macaron_cloche():
    """Six scalloped porcelain leaves open flat at either service stop."""
    closed,opened,faces,finishes=[],[],[],[]
    for j in range(6):
        centre=2*pi*j/6
        start=len(closed)
        for row in range(9):
            u=row/8
            for col in range(9):
                v=(col-4)/4
                angle=centre+v*(.40+.09*sin(pi*u))*(1-.70*u**3)
                radius=.264+.083*sin(pi*u)-.218*u*u
                z=.713+.318*u+.016*(1-v*v)*sin(pi*u)
                closed.append((.42+radius*cos(angle),-.02+radius*sin(angle),z))
                spread=.264+.170*u
                opened.append((.42+spread*cos(angle),-.02+spread*sin(angle),
                               .713+.045*sin(pi*u)+.055*u+.025*v*v*u))
                if row and col:
                    n=start+row*9+col
                    faces.append((n-10,n-9,n,n-1))
                    finishes.append(2 if col in (1,8) else j%2)
    data=mesh('Six porcelain petals',closed,faces,True)
    case=obj('Macaron_cloche',data)
    for key in ('icing','porcelain','brass'):data.materials.append(M[key])
    data.polygons.foreach_set('material_index',finishes)
    case.shape_key_add(name='In transit')
    bloom=case.shape_key_add(name='Open for service')
    for vert,point in zip(bloom.data,opened):vert.co=point
    for second,value in [(0,1),(3.3,1),(4.65,0),(12,0),(13.6,1),(15,1),(15.85,0),(22.9,0),(24,1)]:
        bloom.value=value
        bloom.keyframe_insert('value',frame=1+round(24*second))
    data.shape_keys.animation_data.action.name='Macaron_Service'
    return case


def delivery_cart():
    # Build in local coordinates, then key the entire carriage in world space.
    def body():
        block('Brioche carriage underframe',(0,0,.18),(1.83,.65,.11),'berrywood',.045)
        block('Lavender tea carriage',(0,0,.34),(1.83,.76,.24),'sage',.074)
        block('Carriage enamel front',(0,-.386,.347),(1.63,.046,.151),'berrywood',.039)
        text_mesh('Carriage lettering','M A I S O N   F E L I N E',(0,-.416,.313),.086,M['butter'])
        block('Trolley marble tray',(0,0,.50),(1.99,.85,.103),'porcelain',.058)
        for xx in (-.65,.65):
            for yy in (-.273,.273):
                wheel=spin('Gilt trolley wheel',(xx,yy-.034,.137),[(0,.129),(.06,.129)],M['bronze'],18)
                wheel.rotation_euler.x=-pi/2
        for xx in (-.86,.86):
            trim('Tea carriage side handle',[(xx,-.24,.54),(xx,-.24,.73),(xx,0,.76),(xx,.24,.73),(xx,.24,.54)],.024,'brass')
        orb('Praline carriage seat',(-.47,.09,.592),(.30,.247,.073),M['cushion'],seg=16)
        spin('Tiered pastry tray',(.42,-.02,.551),[(0,.30),(.030,.31),(.051,.09),(.14,.065),(.17,.26)],M['brass'],24)
        for j in range(3):
            a=2*pi*j/3
            macarons(.42+.16*cos(a),-.02+.16*sin(a),.722,['icing','sage','pink'][j],.73)
        bun(.04,-.23,.555,.79)
    cart=pivot_parts('Serving_trolley',(0,0,0),body)
    cloche=macaron_cloche()
    cloche.parent=cart
    # Dwell as the oven rings, cross to Choux, then return for the next batch.
    for t in range(49):
        seconds=t*.5
        u=delivery_progress(seconds)
        x,y=rail_curve(u)
        tangent=math.atan2(-.96*pi*sin(2*pi*u)-.19,12.88)
        cart.location=(x,y,FLOOR+.046)
        cart.rotation_euler.z=tangent
        for channel in ('location','rotation_euler'):
            cart.keyframe_insert(channel,frame=round(seconds*24)+1)
    cart.animation_data.action.name='Promenade_Delivery'
    return cart


def pastry_school():
    """An open teaching room on its own landing at the west end of the bakery."""
    group('20 • Education — pastry school')
    x=-11.16
    outline=[(-13.13,-2.70),(-12.83,-3.03),(-9.24,-3.03),
             (-9.24,.93),(-13.13,.93)]
    for low,high,finish in [(-.575,-.12,'base'),(-.12,.035,'stone'),(.035,.145,'paint')]:
        gallery_slab('School foundation',outline,low,high,finish)
    block('Classroom platform',(x,-.81,.27),(3.77,3.19,.25),'green',.055)
    block('Cream floor edge',(x,-.81,.414),(3.82,3.24,.058),'cream',.02)
    for i in range(10):
        block('School floorboard',(x-1.69+i*.376,-.81,.459),(.365,3.17,.038),'oak',.008)
    for i in range(2):
        block('Classroom threshold',(x,-2.52-i*.20,.29-i*.09),(2.21+i*.16,.35,.115),'stone',.022)

    block('School back panelling',(x,.66,1.86),(3.82,.20,2.76),'sage',.035)
    block('School west return',(x-1.83,-.29,1.13),(.15,1.82,1.30),'paint',.034)
    for side in (-1,1):
        xx=x+side*1.83
        block('Classroom pilaster',(xx,.48,1.86),(.14,.20,2.78),'berrywood',.021)
        block('School eave bracket',(xx,.14,3.11),(.17,.73,.16),'butter',.022)
    block('School cornice',(x,.23,3.24),(4.01,.96,.16),'green',.045)
    block('School cornice piping',(x,-.252,3.23),(4.03,.035,.05),'brass',.011)
    # An illustrated chalk lesson reads across the back, above the practice bench.
    bx=x-.55
    block('Chalkboard frame',(bx,.504,2.055),(2.18,.134,1.43),'brass',.043)
    block('Blackberry chalkboard',(bx,.420,2.055),(2.09,.036,1.34),'shade',.027)
    text_mesh('Chalk lesson title','BRIOCHE',(bx,.394,2.43),.169,M['flour'])
    for j,word in enumerate(('Roll','Shape','Bake')):
        cx=bx+(j-1)*.63
        ring=[(cx+.175*cos(a*pi/16),.390,2.13+.13*sin(a*pi/16)) for a in range(33)]
        sweep('Chalk dough outline',ring,.012,M['butter'],7)
        if j:
            for side in (-1,1):
                trim('Chalk ear',[(cx+side*.07,.390,2.23),(cx+side*.115,.390,2.35),
                                  (cx+side*.146,.390,2.20)],.012,'icing')
        if j==2:
            for side in (-1,1):
                orb('Chalk eye',(cx+side*.065,.383,2.14),(.016,.007,.016),M['flour'],seg=8)
        text_mesh('Chalk stage',word,(cx,.39,1.75),.127,M['flour'])
    block('Chalk ledge',(bx,.35,1.366),(2.23,.20,.061),'wood',.015)
    for level in range(3):
        z=1.00+.565*level
        block('School bookshelf',(x+1.16,.32,z),(.88,.42,.063),'berrywood',.017)
        for j in range(5):
            xx=x+.83+j*.155
            h=.31+.043*((j+level)%3)
            block('Clothbound school volume',(xx,.36,z+.034+h/2),(.132,.25,h),
                  ('cushion','green','icing','oak')[(j+level)%4],.012)
            block('Book spine gilding',(xx,.228,z+.13),(.087,.012,.015),'brass',.002)
    lamp('Glow_school_library',x+1.15,.25,2.62,.57)
    block('Student worktable',(x-.18,-.91,1.059),(2.14,.88,.112),'porcelain',.040)
    for dx in (-.91,.91):
        for dy in (-.32,.32):
            rod('Worktable leg',(x-.18+dx,-.91+dy,.48),(x-.18+dx,-.91+dy,1.01),.045,'wood')
    for j in range(2):
        xx=x-.64+1.01*j
        spin('Student stool',(xx,-1.76,.478),[(0,.199),(.045,.20),(.10,.060),
             (.255,.054),(.28,.216),(.335,.224)],M['cushion'],20)
    block('Practice board',(x+.18,-.88,1.141),(.75,.59,.05),'oak',.023)
    bun(x+.18,-.93,1.168,1.18)
    rod('School rolling pin',(x-.98,-.89,1.185),(x-.48,-.89,1.185),.064,'brioche',16)
    rod('Rolling pin handles',(x-1.08,-.89,1.185),(x-.38,-.89,1.185),.024,'wood',12)
