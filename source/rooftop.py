"""Architecture, furnishings, courtyard planting and the wind-driven linen."""
from studio import *
import studio as s

M = materials
cloth_parts = []
FPS = 24
CYCLE = 16


def block(name, loc, dims, key, r=.025, rot=(0,0,0)):
    return box(name,loc,dims,M[key],r,rot)


def rod(name, a, b, r, key, sides=10):
    return sweep(name,[a,b],r,M[key],sides)


def trim(name, pts, r, key):
    return curve(name,pts,r,M[key])


@lru_cache(None)
def sage_leaf():
    outline=[(0,-1,0),(.80,-.57,.16),(1,-.04,.24),(.72,.54,.22),(0,1,.06),
             (-.72,.54,.22),(-1,-.04,.24),(-.80,-.57,.16)]
    return mesh('Folded sage leaf',outline+[(0,-.03,.79),(0,-.03,-.29)],
                [face for i in range(8) for face in [(8,i,(i+1)%8),(9,(i+1)%8,i)]],True)


def plant(name, x,y,z, scale=1, flowers=False):
    sc=scale
    spin(name+' · planter',(x,y,z),[(0,.22*sc),(.05*sc,.26*sc),(.40*sc,.34*sc),(.42*sc,.36*sc),(.49*sc,.36*sc),(.50*sc,.30*sc)],M['tile'],28)
    spin('Rolled terracotta rim',(x,y,z+.43*sc),[(0,.357*sc),(.045*sc,.357*sc)],M['tilelip'])
    orb('Earth',(x,y,z+.46*sc),(.30*sc,.30*sc,.04*sc),M['shade'])
    for j in range(10):
        a=j*2.4
        start=Vector((x,y,z+.47*sc))
        end=start+Vector((cos(a)*rng.uniform(.18,.55),sin(a)*rng.uniform(.18,.5),rng.uniform(.28,.69)))*sc
        mid=start.lerp(end,.58)+Vector((0,0,.10*sc))
        curve('Branch',[start,mid,end],.014*sc,M['olive'],6)
        for k in (0,1):
            leaf=obj('Sage leaf',sage_leaf(),mid.lerp(end,.64*k),M[['leaf','olive','mint'][j%3]])
            leaf.scale=(.082*sc,.19*sc,.042*sc)
            leaf.rotation_euler=(.40+.27*k,.18,a-pi/2+.35*k)
        if flowers and j%2==0:
            for k in range(5):
                a2=k*2*pi/5
                petal=obj('Flower petal',petal_mesh(),end,M['pink'])
                petal.scale=(.092*sc,)*3
                petal.rotation_euler.z=a2
            orb('Flower centre',end,(.029*sc,)*3,M['flower'],seg=10)


def build():
    group('01 • Courtyard, paving and foundry plaque')
    block('Floating plinth', (-1.21,-.42,-.30),(16.10,8.31,.55),'base',.15)
    block('Bronze reveal',(-1.21,-.42,-.43),(16.09,8.30,.042),'bronze',.015)
    block('Stone coping',(-1.21,-.42,-.02),(16.21,8.39,.19),'stone',.075)
    for row in range(12):
        y=-4.41+(row+.5)*.665
        x=-9.20
        idx=0
        while x<6.79:
            w=min(.57 if row%2 and idx==0 else 1.14,6.80-x)
            if w>.03:
                block('Courtyard limestone',(x+w/2,y,.107),(w-.014,.643,.074),'paver'+str(rng.randrange(5)),.016)
            x+=w
            idx+=1
    group('02 • Attic, arched joinery and shutters')
    block('Bakery café back wall',(1.03,2.53,2.14),(5.78,.86,4.00),'plaster',.06)
    for x,width in ((-.86,1.98),(3.59,.65)):
        block('Café side pier',(x,1.70,2.14),(width,.80,4.00),'plaster',.05)
    block('Tea room upper wall',(1.70,1.70,3.12),(3.16,.82,2.12),'plaster',.045)
    block('Tea room recessed bed',(1.70,1.72,.41),(3.16,.84,.48),'stone',.055)
    block('Attic skirting',(1.03,1.30,.39),(5.85,.18,.45),'stone')
    # Exposed brick courses sit in small irregular islands of weathered limewash.
    for row in range(8):
        for j in range(12):
            if (row<3 and j<3-row//2) or (j>9 and row<6) or (row in (5,6) and j==0):
                x=-1.57+j*.461+(row%2)*.18
                if x<3.76:
                    block('Exposed handmade brick',(x,1.337,.65+row*.217),(.439,.08,.19),'brick'+str(rng.randrange(5)),.021)
    for row in range(17):
        for j in range(3):
            y=1.57+j*.48+.13*(row%2)
            if row<6 or j==2 or (row+j)%6==0:
                block('East return brick',(3.926,y,.41+row*.21),(.063,.43,.18),'brick'+str(rng.randrange(5)),.016)
    # Dormer glazing is recessed visually with concentric arched mouldings.
    cx, y0, bottom, spring, rad=1.45,1.16,2.11,3.19,.98
    def arch(radius,base):
        return [(cx-radius,base),(cx+radius,base)]+[(cx+radius*cos(i*pi/32),spring+radius*sin(i*pi/32)) for i in range(33)]
    panel('Arched stone surround',arch(1.15,2.00),1.19,.14,M['cream'])
    panel('Arched recessed frame',arch(1.02,2.08),1.125,.08,M['green'])
    panel('Honey window panes',arch(.91,2.15),1.095,.045,M['window'])
    block('Interior of open sash',(cx-.39,1.045,2.71),(.77,.09,1.09),'shade')
    block('Interior wooden lining',(cx-.39, .992,2.69),(.64,.038,.95),'wood')
    for o in [(-.94,2.66,.07,1.13),(.94,2.66,.07,1.13),(0,2.71,.065,1.2),(.48,2.7,.037,1.07)]:
        x,z,w,h=o
        block('Window stile',(cx+x,1.032,z),(w,.09,h),'green',.009)
    block('Arched transom',(cx,1.004,spring),(1.9,.13,.092),'green',.012)
    block('Sash rail',(cx+.47,1.012,2.72),(.91,.07,.037),'green',.008)
    for j in range(1,6):
        a=pi*j/6
        rod('Fanlight glazing bar',(cx,1.044,spring),(cx+.93*cos(a),1.044,spring+.93*sin(a)),.022,'green')
    for j in range(11):
        a=(j+.5)*pi/11
        block('Cut stone voussoir',(cx+1.086*cos(a),1.167,spring+1.086*sin(a)),(.085,.078,.245),'stone',.012,(0,-a,0))
    for side in [-1,1]:
        x=cx+side*1.29
        block('Sage shutter',(x,1.15,2.72),(.47,.17,1.20),'green')
        for row in range(10):
            block('Shutter louvre',(x,1.037,2.24+row*.104),(.372,.082,.065),'sage',.009,(.25,0,0))
        for x2 in (-.205,.205):
            block('Shutter frame',(x+x2,1.024,2.74),(.044,.057,1.19),'paint',.009)
    block('Deep window seat',(1.42,.89,2.12),(2.84,1.02,.21),'cream',.052)
    block('Window seat nosing',(1.42,.381,2.14),(2.94,.12,.115),'stone',.032)
    cushion=orb('Depressed velvet cushion',(1.63,.80,2.30),(.88,.43,.145),M['cushion'],seg=40)
    pts=[(1.63+.85*cos(t*2*pi/48),.8+.412*sin(t*2*pi/48),2.30) for t in range(49)]
    sweep('Cushion edge piping',pts,.018,M['piping'])
    for x in (.95,2.29):
        for y in (.59,.99):
            orb('Tuft button',(x,y,2.359),(.045,.037,.021),M['piping'],seg=12)
    # A pitched standing-seam cap and a pair of chimney pots give the skyline depth.
    slope=.37
    for ix in range(12):
        x=-1.90+(ix+.5)*.506
        block('Patinated zinc roof pan',(x,2.10,4.52),(.511,2.04,.105),'zinc',.016,(slope,0,0))
        block('Standing seam',(x-.25,2.10,4.592),(.035,2.05,.048),'seam',.012,(slope,0,0))
    block('Attic roof fascia',(1.13,1.13,4.17),(6.18,.15,.18),'green',.026)
    rod('Half-round eaves gutter',(-1.98,1.018,4.135),(4.23,1.018,4.135),.087,'zinc',18)
    for x in (-1.72,-.45,.79,2.04,3.54):
        rod('Gutter collar',(x-.025,1.018,4.135),(x+.025,1.018,4.135),.096,'bronze')
    block('Chimney stack',(-.93,2.27,4.93),(.82,.7,1.04),'mortar')
    for row in range(5):
        for j in range(2):
            block('Stack brick',(-1.13+j*.40,1.911,4.54+row*.197),(.371,.10,.17),'brick'+str((row+j)%5),.012)
    block('Chimney cap',(-.93,2.27,5.48),(.99,.86,.14),'cream')
    for x in (-1.15,-.70):
        spin('Chimney pot',(x,2.27,5.55),[(0,.18),(.05,.20),(.09,.16),(.46,.14),(.49,.18),(.56,.18),(.56,.115),(.47,.11)],M['clay'])
        orb('Chimney opening',(x,2.27,6.03),(.11,.11,.014),M['coal'])

    group('03 • Catwalk, iron brackets and rain pipe')
    block('Catwalk boards',(-.67,.64,1.97),(3.45,.91,.138),'oak')
    block('Walkway weather cap',(-.67,.64,2.057),(3.49,.94,.052),'zinc',.016)
    block('Folded zinc edge',(-.67,.161,2.014),(3.55,.063,.109),'seam',.014)
    for x in (-2.02,-1.05,-.08,.72):
        rod('Bracket upright',(x,1.22,1.16),(x,1.22,1.95),.046,'iron')
        rod('Bracket arm',(x,1.22,1.93),(x,.21,1.93),.042,'iron')
        trim('Forged brace',[(x,1.22,1.19),(x,1.03,1.62),(x,.65,1.83),(x,.27,1.93)],.035,'iron')
        for z in (1.26,1.82):
            orb('Bracket bolt',(x,1.159,z),(.062,.04,.062),M['bronze'],seg=12)
    trim('Rainwater downpipe',[(4.08,1.04,4.14),(4.09,.99,3.89),(3.83,.98,3.68),(3.83,.98,1.05),(3.83,.91,.81),(3.83,.67,.73)],.084,'zinc')
    for z in (1.28,2.87,3.63):
        spin('Pipe band',(3.83,.98,z),[(0,.092),(.066,.092)],M['bronze'])
    for j in range(13):
        x=rng.uniform(-1.75,-.35)
        trim('Worn zinc scratch',[(x,.45+j*.021,2.085),(x+.12,.45+j*.021,2.085),(x+.18,.46+j*.021,2.085)],.004,'seam')
    block('Building number escutcheon',(3.34,1.265,2.08),(.48,.075,.38),'green',.045)
    text_mesh('Enamel building number','17',(3.34,1.219,2.005),.21,M['cream'])
    # Wall lantern's glass and its frame are real geometry.
    x,y,z=3.36,1.02,3.04
    block('Sconce backplate',(x,1.264,z+.19),(.22,.09,.36),'iron')
    rod('Sconce arm',(x,1.27,z+.30),(x,y,z+.30),.037,'iron')
    block('Sconce warm glass',(x,y,z),(.245,.20,.35),'lamp')
    for h in (-.198,.198):
        block('Sconce hood',(x,y,z+h),(.34,.29,.065),'bronze',.014)
    for dx in (-.129,.129):
        for dy in (-.104,.104):
            rod('Sconce corner',(x+dx,y+dy,z-.17),(x+dx,y+dy,z+.17),.017,'iron')

    group('04 • Rooftop cold frame and garden')
    for i,(x,y,sc,fl) in enumerate([(-4.03,-.82,.86,1),(-3.63,-1.03,.6,0),(4.18,.02,.98,1),(3.38,.39,.66,0),(-1.71,1.65,.74,0)]):
        plant('Kitchen garden',x,y,.15,sc,fl)
    # Espalier follows the plaster wall and breaks its large silhouette.
    for j in range(4):
        x=-1.68+j*.19
        coords=[(x,1.247,.45),(x-.17,1.23,1.27),(x+.12,1.25,2.19),(x-.10,1.23,3.11),(x+.16*j,1.24,3.75+.08*j)]
        trim('Espalier stem',coords,.018,'olive')
        for k in range(14):
            h=.68+k*.217
            lx=x+.13*sin(k*.76)-.11*cos(k*.5)
            orb('Espalier leaf',(lx,1.205,h),(.062,.032,.128),M[['leaf','mint','olive'][k%3]],(0,(-1)**k*.7,0),seg=12)

    group('05 • Washing line and rain pool')
    for x,top in [(-2.72,2.46),(-.49,2.19)]:
        rod('Laundry standard',(x,-.52,.15),(x,-.52,top),.047,'iron')
        spin('Standard foot',(x,-.52,.145),[(0,.14),(.05,.14),(.08,.078),(.20,.059)],M['bronze'])
        orb('Brass finial',(x,-.52,top+.04),(.074,.074,.090),M['brass'])
    trim('Braided line',[(-2.74,-.52,2.42),(-2.20,-.52,2.25),(-1.64,-.52,2.14),(-.49,-.52,2.15)],.018,'oak')
    # Linen and borders share a single continuous mesh with distinct woven stripes.
    xs=[0,.038,.055,.095,.115,.145,.24,.36,.5,.64,.76,.855,.885,.905,.945,.962,1]
    rows=13
    verts,faces,indices=[],[],[]
    for j in range(rows):
        v=j/(rows-1)
        for u in xs:
            x=-2.64+1.24*u
            y=-.54-.058*sin(5*pi*u+.3)-.053*v-.054*sin(3*pi*u+2*v)*v
            z=2.28-.135*u-1.13*v+.037*sin(4*pi*u+.5)*v*v
            verts.append((x,y,z))
    for j in range(rows-1):
        for k in range(len(xs)-1):
            a=j*len(xs)+k
            faces.append((a,a+len(xs),a+len(xs)+1,a+1))
            indices.append(int(k in (1,3,12,14)))
    data=mesh('Woven linen',verts,faces,True)
    sheet=obj('Linen',data)
    data.materials.append(M['cloth'])
    data.materials.append(M['stripe'])
    uv=data.uv_layers.new(name='Woven threads')
    for f,idx in zip(data.polygons,indices):
        f.material_index=idx
        for li in f.loop_indices:
            vi=data.loops[li].vertex_index
            uv.data[li].uv=(xs[vi%len(xs)]*3,vi//len(xs)/(rows-1)*2)
    base=sheet.shape_key_add(name='Rest')
    gust=sheet.shape_key_add(name='Gust')
    tug=sheet.shape_key_add(name='Tug')
    for i,(x,y,z) in enumerate(verts):
        u=xs[i%len(xs)]
        v=(i//len(xs))/(rows-1)
        gust.data[i].co.y-=v*v*(.19+.12*sin(3*pi*u))
        gust.data[i].co.z+=.105*v*v*(.5+.5*u)
        w=u**5*v**3
        tug.data[i].co.x+=.085*w
        tug.data[i].co.y-=.105*w
        tug.data[i].co.z+=.10*w
    for key,keys in [(gust,[(0,0),(3.4,0),(4.5,.85),(5.05,1),(5.7,.5),(6.4,.61),(8.1,.03),(9,0),(16,0)]),
                     (tug,[(0,0),(5.3,0),(5.6,1),(5.9,.08),(6.18,.29),(6.65,0),(16,0)])]:
        for time,value in keys:
            key.value=value
            key.keyframe_insert('value',frame=round(time*FPS)+1)
    sheet.data.shape_keys.animation_data.action.name='Linen • breeze and tug'
    for x in (-2.58,-1.48):
        block('Beech clothes peg',(x,-.56,2.261-.08*(x+2.98)),(.055,.085,.16),'oak',.012,(.17,-.06,0))

    thread=curve('Loose_thread',[(0,0,0),(.043,-.025,-.13),(.105,-.045,-.29),(.108,-.085,-.39),(.080,-.113,-.424)],[.016,.016,.015,.013,.008],M['stripe'],7)
    thread.location=(-1.40,-.58,1.02)
    for t,dy,dz,angle in [(0,0,0,0),(3.4,0,0,0),(4.5,-.19,.09,-.18),(5.05,-.21,.105,-.30),(5.32,-.22,.11,-.48),(5.6,-.3,.19,-.95),(5.9,-.115,.06,.32),(6.18,-.17,.09,-.33),(6.65,-.10,.055,.11),(8.1,0,.003,0),(16,0,0,0)]:
        thread.location=(-1.40+( .07 if t==5.6 else 0),-.58+dy,1.02+dz)
        thread.rotation_euler.y=angle
        for path in ('location','rotation_euler'): thread.keyframe_insert(path,frame=round(t*FPS)+1)
    thread.animation_data.action.name='Thread • follow the hem'
    # A single irregular, almost flush surface; the viewer adds a planar reflection here.
    n=80
    pts=[]
    for j in range(n):
        a=j*2*pi/n
        r=1+.078*sin(3*a+.22)+.065*sin(5*a-.5)+.021*sin(8*a+.2)
        pts.append((1.52+2.60*r*cos(a),-2.17+1.34*r*sin(a),.149))
    water=obj('Rain_pool',mesh('Rain pool',pts,[tuple(range(n))]),material=M['water'])
    # A smaller wet patch and drain catch the occasional drops by the downpipe.
    block('Drain stone',(3.81,.58,.159),(.52,.55,.034),'stone')
    block('Drain grate',(3.81,.58,.183),(.35,.37,.022),'iron')
    for j in range(5):
        block('Drain slots',(3.685+j*.061,.58,.197),(.029,.28,.012),'coal',.003)
    x,y=3.87,-1.45
    spin('Watering can',(x,y,.15),[(0,.22),(.04,.28),(.42,.29),(.51,.22),(.54,.20),(.52,.15)],M['sage'])
    orb('Open can mouth',(x,y,.672),(.15,.15,.015),M['coal'])
    for h in (.22,.57):
        spin('Rolled can bead',(x,y,h),[(0,.29),(.025,.29)],M['seam'])
    trim('Can handle',[(x+.18,y,.53),(x+.42,y,.65),(x+.55,y,.52),(x+.49,y,.32),(x+.24,y,.27)],.043,'green')
    curve('Leaking can spout',[(x-.18,y,.28),(x-.34,y,.35),(x-.48,y,.58),(x-.62,y,.63)],[.105,.078,.044,.041],M['sage'])
    for j in range(3):
        px,py=(-3.7+j*.34,-2.05+.14*j)
        for k in range(3):
            leaf=orb('Fallen leaf',(px+k*.07,py+k*.022,.16),(.10,.036,.012),M[['olive','oak','mint'][k]],(0,.03,j*.9+k*.52),seg=12)


def finish_details():
    group('06 • Joinery, hardware and rooftop details')
    # Close the pitched roof ends with fitted timber bargeboards.
    for x in (-1.88,4.01):
        outline=[(x,1.25,4.11),(x,3.00,4.11),(x,3.0,4.83)]
        end=obj('Roof end panel',mesh('Roof end panel',outline,[(0,1,2)]),material=M['green'])
    block('Rear bargeboard',(1.13,3.00,4.54),(6.02,.10,.69),'green',.018)
    for x in (-1.85,4.015):
        rod('Raked roof edge',(x,1.08,4.18),(x,3.05,4.93),.060,'seam')
    # A forged weather vane, shaped as a walking cat, crowns the chimney.
    x,y,z=-.27,2.63,4.79
    spin('Weather vane stem',(x,y,z),[(0,.14),(.055,.14),(.12,.05),(.84,.026)],M['iron'])
    orb('Weather vane bearing',(x,y,z+.63),(.073,.073,.073),M['brass'])
    rod('Direction arrow',(x-.58,y,z+.72),(x+.59,y,z+.72),.018,'iron')
    panel('Arrowhead',[(x-.67,z+.72),(x-.47,z+.66),(x-.47,z+.78)],y-.022,.035,M['brass'])
    # One continuous hand drawn silhouette with raised tail, ears and four feet.
    profile=[(-.29,.77),(-.29,.86),(-.38,.88),(-.41,.93),(-.35,.95),(-.345,1.055),(-.28,1.005),(-.235,1.049),(-.225,.966),(-.15,.945),(-.05,.977),(.06,.98),(.17,.948),(.22,.98),(.24,1.05),(.22,1.11),(.25,1.14),(.28,1.07),(.275,.998),(.22,.926),(.19,.90),(.20,.78),(.17,.77),(.14,.865),(.09,.77),(.06,.77),(.091,.89),(-.12,.89),(-.15,.77),(-.18,.77),(-.18,.885),(-.255,.77)]
    panel('Walking cat weather vane',[(x+a,z+b) for a,b in profile],y-.02,.035,M['iron'])
    # Slim timber steps make the route from the cold frame to the zinc ledge continuous.
    for j in range(3):
        x=-2.45+j*.19
        block('Weathered cat stair',(x,.40,1.53+j*.18),(.50,.47,.07),'oak',.02)
        for dy in (-.16,.16):
            rod('Stair support',(x-.17,.40+dy,1.33+j*.14),(x+.16,.40+dy,1.51+j*.18),.026,'iron')
    # Small hardware and a letter box occupy the lower wall at an entirely different scale.
    # Folded edge and rivets distinguish copper flashing from masonry.
    for j in range(13):
        x=-1.70+j*.457
        orb('Eaves rivet',(x,.94,4.14),(.020,.014,.020),M['bronze'],seg=10)
    # Hand-cut pointed leaves with a midrib read clearly against the pale wall.
    for i in range(29):
        h=.71+i*.099
        x=-1.76+.19*sin(i*.4)+.018*i
        side=(-1)**i
        verts=[(x,1.17,h),(x+.093*side,1.137,h+.103),(x+.25*side,1.12,h+.13),(x+.15*side,1.145,h-.007),(x+.118*side,1.09,h+.069)]
        obj('Folded ivy leaf',mesh('Ivy blade',verts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]),material=M[['olive','leaf','mint'][i%3]])
    # A garden trowel, a propagation tray, and a stack of empty pots.
    block('Seed tray',(-2.95,-1.56,.205),(.95,.53,.1),'wood',.024)
    for i in range(6):
        tx,ty=-3.25+(i%3)*.297,-1.69+(i//3)*.23
        spin('Seed pot',(tx,ty,.255),[(0,.065),(.135,.103),(.155,.11),(.165,.092)],M['clay'],16)
        orb('Seed compost',(tx,ty,.410),(.088,.087,.013),M['shade'],seg=12)
        for k in (-1,1):
            orb('Seedling',(tx+.027*k,ty,.438),(.054,.024,.018),M['mint'],(0,k*.46,k*.28),seg=12)
    for j in range(3):
        spin('Spare terracotta pot',(3.06,-.012,.15+j*.105),[(0,.15),(.24,.22),(.26,.24),(.31,.24),(.31,.19),(.23,.17)],M['tilelip' if j==2 else 'tile'])
    orb('Empty pot inner shadow',(3.06,-.012,.63),(.176,.176,.016),M['shade'])


def greenhouse():
    group('07 • Seedlings under glass and open casement')
    for key in ('glass','glassdark','glasslight'):
        m=M[key]
        m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.59
        m.diffuse_color[3]=.59
    # Inward reveal, miniature interior shelf, and a casement hinged open toward the ledge.
    for x in (1.48,1.64,1.83):
        block('Books in the attic',(x-.42, .981,2.76),(.095,.077,.26+(x-1.4)*.19),'shade' if x<1.6 else 'green',.009,(0,.09,0))
    block('Attic bookshelf',(1.09,.95,2.60),(.65,.105,.047),'oak',.008)
    hinge=Vector((.55,.97,2.68))
    theta=-1.88
    def sash(u,z): return hinge+Vector((u*cos(theta),u*sin(theta),z))
    for z in (-.49,.49):
        rod('Open casement rail',sash(0,z),sash(.64,z),.035,'green')
    for u in (0,.64):
        rod('Open casement stile',sash(u,-.49),sash(u,.49),.035,'green')
    rod('Open sash glazing bar',sash(0,.12),sash(.64,.12),.018,'green')
    rod('Brass window latch',sash(.62,-.04),sash(.55,-.10),.024,'brass')


def align_thread():
    """Attach the loose end to the animated hem and key its contact against Pip's evaluated toes."""
    from mathutils import Quaternion
    scene=bpy.context.scene
    cloth=scene.objects['Linen']
    thread=scene.objects['Loose_thread']
    pip=scene.objects['Pip_Mesh']
    arm=pip.parent
    # Begin contact as the reach approaches its apex. The released thread then swings freely.
    f=round(5.48*FPS)+1
    scene.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    ev=pip.evaluated_get(dg)
    group_id=pip.vertex_groups['Swat'].index
    paw=[ev.matrix_world@v.co for v in ev.data.vertices if any(g.group==group_id for g in v.groups)]
    cloth_ev=cloth.evaluated_get(dg)
    root=cloth_ev.matrix_world@cloth_ev.data.vertices[-1].co
    end=Vector((.08,-.113,-.424))
    # Choose the reachable toe nearest the end's natural spherical sweep.
    target=min(paw,key=lambda p:abs((p-root).length-end.length)+.12*abs(p.z-.81))
    contact=end.rotation_difference(target-root)
    normal=Quaternion((0,1,0),-.10)
    thread.animation_data_clear()
    thread.rotation_mode='QUATERNION'
    release=Quaternion((0,1,0),-.93)
    for frame in range(1,386):
        scene.frame_set(frame)
        t=(frame-1)/FPS
        sheet=cloth.evaluated_get(dg)
        thread.location=sheet.matrix_world@sheet.data.vertices[-1].co
        if t<3.4: q=normal
        elif frame<=f:
            u=min(1,(t-3.4)/((f-1)/FPS-3.4))
            q=normal.slerp(contact,u*u*(3-2*u))
        elif t<5.75: q=contact.slerp(release,min(1,(frame-f)/(5.75*FPS+1-f)))
        else:
            v=t-5.75
            angle=-.10-.83*cos(v*7.2)*math.exp(-2.2*v)
            q=Quaternion((0,1,0),angle)
        thread.rotation_quaternion=q
        thread.keyframe_insert('location',frame=frame)
        thread.keyframe_insert('rotation_quaternion',frame=frame)
    thread.animation_data.action.name='Thread • swat and settle'
    scene.frame_set(1)

