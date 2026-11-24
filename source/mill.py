"""Site grading, millrace, vaulted tram bridge and the school's angled quay, in Blender metres."""
from math import atan2, cos, sin, pi, radians
import random
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from studio import group, mat, materials as M, obj, mesh, orb, spin, sweep, panel, text_mesh, pivot_parts, prop_keys
from rooftop import block, rod, trim
from garden import lamp, flower
from promenade import rail_curve, gallery_slab
from clockhouse import turn

WATER=-2.63
rand=random.Random(412)


def place_rooms():
    group('31 • Site placement')
    def place(name, transform, collection_names):
        anchor=obj(name,None)
        anchor.matrix_world=transform
        anchor['site_layout']=True
        for coll in collection_names:
            for part in bpy.data.collections[coll].objects:
                if part.parent is None:
                    part.parent=anchor
    place('Upper_mill',Matrix.Translation((0,2.68,1.64)),
          ['17 • Front-facing bakehouse and loft','18 • Upper mill kitchen fittings',
           '21 • Moon brioche clockhouse','26 • Mill workbench','28 • Mill orders and oven','Biscuit • character'])
    school=Matrix.Translation((-11.60,-4.26,.31)) @ Matrix.Rotation(radians(32),4,'Z') @ Matrix.Translation((11.16,.81,0))
    place('School_quay',school,['20 • Education — pastry school','22 • Pâtisserie school conservatory','Madeleine • character'])


def pier(name, outline, top):
    gallery_slab(name,outline,WATER-.34,top,'quay')
    gallery_slab(name+' waterline',outline,WATER-.12,WATER+.13,'wetstone')


def bridge():
    # A continuous barrel vault follows the curved rail. Every bay has a free opening all the way through.
    bays=6
    def point(x,side,z):
        u=min(1,max(0,(x+7.63)/12.88))
        return (x,rail_curve(u)[1]+side,z)
    for bay in range(bays):
        left=-9.0+bay*2.62
        for j in range(21):
            u0=j/21; u1=(j+1)/21
            x0=left+2.62*u0; x1=left+2.62*u1
            def soffit(u):
                return -2.99+1.96*max(0,1-((u-.5)/.43)**2)**.62
            z0=soffit(u0);z1=soffit(u1)
            pts=[point(x,d,z) for d in (-.68,.68) for x,z in
                 [(x0,z0),(x1,z1),(x1,-.50),(x0,-.50)]]
            obj('Bridge vault',mesh('Vault masonry',pts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),
                (3,2,6,7),(0,3,7,4),(1,5,6,2)]),material=M['quay'])
            if 2<=j<=18:
                pts=[point(x,-.704,z) for x,z in [(x0+.008,z0),(x1-.008,z1),(x1-.008,z1+.129),(x0+.008,z0+.129)]]
                obj('Dressed arch stone',mesh('Front voussoir',pts,[(0,1,2,3)]),material=M['stone' if j%4 else 'mortar'])
        for j in range(9):
            x=left+(j+.5)*2.62/9
            _,y,_=point(x,0,0)
            yaw=atan2(point(x+.04,0,0)[1]-point(x-.04,0,0)[1],.08)
            block('Bridge paving',(x,y,-.475),(.308,1.49,.092),'oak',.012,(0,0,yaw))
        for d in (-.749,.749):
            sweep('Bridge stone lip',[point(left+k*2.62/16,d,-.515) for k in range(17)],.051,M['tilelip'],9)
        if bay in (0,2,4,5):
            xx,yy,_=point(left+.045,-.72,0)
            spin('Bridge lantern pier',(xx,yy,-.47),[(0,.085),(.50,.075),(.53,.12)],M['berrywood'],12)
            lamp('Glow_bridge',xx,yy,.06,.54)
    # Widen the deck at the display counters and provide a path back to the courtyard stairs.
    for x,y in [(-4.95,-7.44),(2.54,-7.53)]:
        outline=[(x-1.52,y+.85),(x-1.57,y-.27),(x-1.26,y-.61),(x+1.28,y-.61),
                 (x+1.54,y-.28),(x+1.53,y+.85)]
        gallery_slab('Cantilevered serving balcony',outline,-.69,-.431,'stone')
        for d in (-1.12,1.12):
            rod('Balcony corbel',(x+d,y+.6,-1.40),(x+d,y-.43,-.63),.077,'berrywood')
    for x,y,deep,width in [(-4.61,-5.72,1.73,1.73),(5.52,-5.26,1.82,2.38)]:
        block('Landing to tramway',(x,y,-.53),(width,deep,.20),'quay',.08)
        block('Landing paving',(x,y,-.451),(width+.05,deep+.03,.045),'stone',.023)
    block('Foundry sign',(-1.29,-7.77,-.773),(1.70,.081,.36),'enamel',.055)
    text_mesh('Bridge dedication','F E L I N E',(-1.29,-7.824,-.836),.195,M['butter'])


def foundations():
    pier('Tea garden quay',[(-9.24,-4.51),(6.79,-4.51),(6.79,3.69),(-9.24,3.69)],-.49)
    # Tall masonry under the street is the working lower storey, with recessed amber openings.
    for j in range(8):
        x=-8.30+j*1.99
        arch=[(x-.54,-2.49),(x+.54,-2.49)]+[(x+.54*cos(k*pi/24),-1.59+.56*sin(k*pi/24)) for k in range(25)]
        panel('Cellar window surround',arch,-4.554,.061,M['berrywood'])
        inner=[(x-.445,-2.43),(x+.445,-2.43)]+[(x+.445*cos(k*pi/24),-1.60+.45*sin(k*pi/24)) for k in range(25)]
        panel('Lit cellar window',inner,-4.574,.025,M['roseglass' if j%3 else 'window'])
        for d in (-.19,.19):
            rod('Cellar window muntin',(x+d,-4.588,-2.41),(x+d,-4.588,-1.21),.024,'wood')
        rod('Cellar transom',(x-.44,-4.588,-1.61),(x+.44,-4.588,-1.61),.024,'wood')
        block('Buttress',(x-.85,-4.56,-1.59),(.22,.33,2.04),'mortar',.057)
    # The shifted school sits on a deep, chamfered quay, joined to the west bank.
    raw=[(-2.02,-2.23),(-1.64,-2.51),(1.97,-2.51),(1.97,1.84),(-2.02,1.84)]
    a=radians(32)
    outline=[(-11.60+x*cos(a)-y*sin(a),-4.26+x*sin(a)+y*cos(a)) for x,y in raw]
    pier('School quay',outline,-.24)
    pier('School side landing',[(-12.43,-3.55),(-9.23,-4.68),(-8.53,-3.70),(-8.70,-1.18),(-11.76,-.85)],.139)
    # Upper kitchen and its end walls sit above the original public garden entrance.
    tower=[(-5.65,1.69),(-2.00,1.69),(-1.83,2.18),(-1.83,6.37),(-5.78,6.37),(-5.78,2.19)]
    pier('Mill lower storey',tower,2.502)
    gallery_slab('Upper mill sill',tower,2.43,2.509,'cream')
    for j in range(10):
        y=-.51+j*.25
        z=.89+(j+1)*.161
        block('Mill stair core',(-3.82,y,(z+.84)/2),(1.88,.31,z-.84),'quay',.019)
        block('Honed limestone stair',(-3.82,y-.018,z),(1.96,.32,.062),'stone' if j%2 else 'cream',.021)
    for side in (-1,1):
        xx=-3.82+side*1.04
        for j in range(5):
            y=-.52+j*.55
            z=1.05+j*.355
            spin('Stair baluster',(xx,y,z),[(0,.079),(.09,.083),(.19,.052),(.46,.035),(.53,.067)],M['berrywood'],12)
        rod('Stair handrail',(xx,-.62,1.55),(xx,1.87,3.16),.046,'brass',12)


def millwheel():
    # Rotate about the east bank axle. Open paddle boxes and hub are visible from across the water.
    x,y,z=7.12,-.96,-.59
    r=1.66
    site=group('32 • Wheel, axle and flume')
    rod('Mill axle housing',(6.64,y,z),(7.65,y,z),.16,'iron',16)
    def wheel():
        for dx in (-.31,.31):
            for radius,thick,key in [(r,.083,'berrywood'),(r-.20,.052,'brass'),(.32,.075,'bronze')]:
                sweep('Waterwheel hoop',[(x+dx,y+radius*cos(i*pi/32),z+radius*sin(i*pi/32)) for i in range(65)],
                      thick,M[key],9)
            for j in range(12):
                a=j*pi/6
                rod('Oak wheel spoke',(x+dx,y+.16*cos(a),z+.16*sin(a)),
                    (x+dx,y+(r-.04)*cos(a),z+(r-.04)*sin(a)),.049,'wood')
        for j in range(16):
            a=j*pi/8
            block('Mill scoop',(x,y+r*cos(a),z+r*sin(a)),(.73,.40,.091),'oak',.018,(a+pi/2,0,0))
        orb('Wheel axle boss',(x+.39,y,z),(.16,.22,.22),M['brass'],seg=16)
    turn('Mill_Paddlewheel',(x,y,z),wheel,0,-1)
    for dx in (-.42,.42):
        block('Millrace flume side',(x+dx,1.52,.95),(.09,2.66,.33),'wood',.03,(.09,0,0))
    block('Millrace flume bed',(x,1.52,.82),(.82,2.66,.09),'bronze',.025,(.09,0,0))
    block('Water in wooden millrace',(x,1.52,.90),(.72,2.66,.052),'glasslight',.016,(.09,0,0))
    for xx in (x-.39,x+.39):
        rod('Flume brace',(xx,1.26,-.38),(xx,.36,.86),.068,'wood')
    parts=list(site.objects)
    root=obj('Mill_wheel_site',None)
    root.matrix_world=Matrix.Translation((7.11,-3.22,-.47)) @ Matrix.Rotation(radians(62),4,'Z') @ Matrix.Translation((-x,-y,-z))
    root['site_layout']=True
    for part in parts:
        if not part.parent:part.parent=root
    group('33 • Mill landscape and moorings')


def skiff():
    # Double-ended delivery boat with sheer, clinker strakes and a real open interior.
    x,y,z=-4.92,-9.00,WATER+.04
    def hull():
        ribs=[]
        for j in range(25):
            t=j/12-1
            w=.50*(1-t*t)**.70+.013
            lip=.39+.20*t*t
            ribs.append([(x+1.45*t,y+d*w,z+h) for d,h in
                [(-1,lip),(-.93,lip*.57),(-.51,.014),(0,-.075),(.51,.014),(.93,lip*.57),(1,lip)]])
        for j in range(6):
            verts=[p for rib in ribs for p in rib[j:j+2]]
            faces=[(k,k+2,k+3,k+1) for k in range(0,48,2)]
            obj('Skiff clinker plank',mesh('Curved clinker',verts,faces,True),material=M['enamel' if j in (0,5) else 'wood'])
        for j in (0,6):
            sweep('Boat gunwale',[rib[j] for rib in ribs],.042,M['brass'],9)
        for dx in (-.69,.21,.71):
            block('Slatted thwart',(x+dx,y,z+.27),(.19,.76*(1-.28*abs(dx)),.067),'oak',.021)
        for j in range(3):
            dx=-.32+.28*j
            block('Box of pastries',(x+dx,y-.02,z+.205),(.31,.33,.21),'pink' if j%2 else 'sage',.022)
            block('Parcel satin bow band',(x+dx,y-.02,z+.317),(.045,.334,.018),'butter',.004)
        rod('Boat lantern crook',(x+1.11,y,z+.34),(x+1.11,y,z+1.04),.026,'bronze')
        trim('Bent lantern crook',[(x+1.11,y,z+1.04),(x+1.05,y,z+1.18),(x+.91,y,z+1.17),(x+.87,y,z+1.09)],.026,'bronze')
        lamp('Skiff hurricane lamp',x+.87,y,z+.64,.65)
    pivot=pivot_parts('Quay_skiff',(x,y,z),hull)
    prop_keys(pivot,'rotation_euler',[(t,(radians(roll),radians(pitch),radians(17+yaw))) for t,roll,pitch,yaw in
        [(0,-3,1,0),(4,3,-1.6,1.4),(8,-2,1.6,0),(12,2,-1,-1.4),(16,-3,1,0)]],'Skiff_At_Mooring')
    trim('Hemp painter',[(x+1.39,y+.41,z+.60),(x+1.57,y+.56,z+.37),(x+1.89,y+1.10,z+.57),
         (x+2.04,y+1.58,z+1.24)],.017,'brioche')
    spin('Oak mooring pile',(x+2.04,y+1.58,WATER-.16),[(0,.101),(1.63,.096),(1.68,.115)],M['wood'],12)


def banks():
    # Continuous banks recede in three dimensions. Keep their middle saddle low behind the clock.
    for name,y,scale,key in [('Near orchard',10.,1.,'heath'),('Far lilac hills',19.,1.66,'hills')]:
        points=[];faces=[]
        columns=81
        for row in range(13):
            q=row/12
            for j in range(columns):
                x=(j-40)*1.47
                yy=y+q*8*scale+1.12*sin(x*.24)+.67*cos(x*.52)
                h=(2.50+1.23*sin(x*.26+.65)+.94*cos(x*.41)) * scale
                zz=WATER-.32+sin(q*pi)*h+.20*sin(x*.9+q*4)*sin(q*pi)
                points.append((x,yy,zz))
                if row and j:
                    n=len(points)-1
                    faces.append((n-columns-1,n-columns,n,n-1))
        obj(name,mesh(name,points,faces,True),material=M[key])
        ground=BVHTree.FromPolygons(points,faces)
        # Plant in uneven groves. A low grassy saddle separates the two wooded ridges.
        for j in range(104 if scale==1 else 90):
            cluster=j//8
            seed=cluster*2.39996
            x=-36+cluster*(6.33 if scale>1 else 5.75)+1.93*sin(j*2.73)
            q=.49+.16*sin(seed)+.083*cos(j*1.81)
            yy=y+q*8*scale+1.12*sin(x*.24)+.67*cos(x*.52)
            soil=ground.ray_cast(Vector((x,yy,12)),Vector((0,0,-1)))[0]
            zz=soil.z
            ht=rand.uniform(.83,1.93)*scale
            if j%5==0:
                spin('Orchard cypress',(x,yy,zz-.10),[(0,.10*ht),(.18*ht,.18*ht),(.47*ht,.18*ht),
                     (.71*ht,.12*ht),(ht,.021)],M['hedge' if scale==1 else 'hills'],11)
            else:
                rod('Orchard bole',(x,yy,zz-.09),(x+.045,yy,zz+.69*ht),.065*ht,'hedge',8)
                for k in range(4):
                    angle=k*2.4+j
                    rad=ht*(.32+.06*sin(angle))
                    orb('Orchard crown',(x+.22*ht*cos(angle),yy+.18*ht*sin(angle),zz+ht*(.57+.099*k)),
                        (rad*1.13,rad,.81*rad),M['hills' if scale>1 else ('orchard' if cluster%4==1 else 'grove')],(0,.21*sin(angle),angle),seg=12)
    # Low natural shoreline clusters break the straight quay at water level.
    for cx,cy in [(-13.6,-6.7),(-10.4,-7.1),(6.78,-4.07),(7.14,2.26),(-9.8,1.35)]:
        for j in range(12):
            a=2.4*j
            xx=cx+.35*(j**.5)*cos(a); yy=cy+.28*(j**.5)*sin(a)
            k=rand.uniform(.18,.58)
            orb('Weathered bank stone',(xx,yy,WATER+.018),(1.25*k,.78*k,.78*k),M['wetstone' if j%3 else 'heath'],
                (0,.17*sin(a),a),seg=12)
        for j in range(16):
            dx=rand.uniform(-.61,.61);dy=rand.uniform(-.43,.43)
            h=rand.uniform(.31,.93)
            trim('Reed blade',[(cx+dx,cy+dy,WATER),(cx+dx+.02,cy+dy,WATER+h*.55),
                 (cx+dx+.13,cy+dy+.05,WATER+h)],[.024,.027,.003],'olive')
    for cx,cy in [(-8.31,-8.65),(-9.68,-6.01),(6.38,-8.14),(3.84,-5.12)]:
        for j in range(7):
            a=j*2.4
            xx=cx+.41*j**.5*cos(a);yy=cy+.27*j**.5*sin(a)
            orb('Lily pad',(xx,yy,WATER+.059),(.19+.035*(j%3),.146,.018),M['mint' if j%3 else 'olive'],(0,0,a),seg=16)
            if j in (0,3):flower('Water lily',(xx,yy,WATER+.09),.111,'icing')


def school_walk():
    # The school's rear landing turns into a short covered passage to Miette's shop.
    a=Vector((-11.09,-2.47,0)); b=Vector((-9.17,.46,0))
    tangent=(b-a).normalized()
    normal=Vector((-tangent.y,tangent.x,0))
    def at(t,side,z):
        v=a.lerp(b,t)+normal*side
        return (v.x,v.y,z)
    outline=[at(t,d,0)[:2] for t,d in [(0,-.60),(1,-.60),(1,.60),(0,.60)]]
    gallery_slab('School cloister paving',outline,.13,.22,'stone')
    for i in range(4):
        t=i/3
        for side in (-1,1):
            p=at(t,.53*side,.21)
            spin('Cloister column',p,[(0,.12),(.10,.14),(.21,.082),(1.80,.065),(1.88,.117),(1.97,.12)],M['berrywood'],12)
            xx,yy,_=p
            spin('Cloister gilt collar',(xx,yy,1.99),[(0,.096),(.044,.101)],M['brass'],12)
        if i<3:
            for side in (-1,1):
                arch=[at(t+(1-cos(j*pi/20))/6,side*.53,1.67+.50*sin(j*pi/20)) for j in range(21)]
                sweep('Cloister arch',arch,.046,M['brass'],8)
    for side in (-1,1):
        for i in range(14):
            u=i/14;v=(i+1)/14
            verts=[at(u,0,2.59),at(v,0,2.59),at(v,.69*side,2.17),at(u,.69*side,2.17)]
            obj('Cloister roof glazing',mesh('Roof glazing',verts,[(0,1,2,3)]),material=M[['opalglass','roseglass','violetglass','roseglass'][i%4]])
            rod('Cloister roof glazing bar',verts[0],verts[3],.019,'brass')
        rod('Cloister eave',at(0,.70*side,2.16),at(1,.70*side,2.16),.043,'enamel')
    # A masonry ribbon and a pair of amber archways turn the school's quay into a habitable lower floor.
    a=radians(32);centre=Vector((-11.6,-4.26,0))
    def local(dx,dy,z):
        return (centre.x+dx*cos(a)-dy*sin(a),centre.y+dx*sin(a)+dy*cos(a),z)
    for j in range(5):
        for k in range(7):
            dx=-1.36+.44*k+.19*(j%2)
            block('School quay ashlar',local(dx,-2.518,-2.37+j*.40),(.408,.061,.366),
                  ['brick0','brick1','mortar','brick3'][(j+k*7)%4],.021,(0,0,a))
    for dx in (-.77,.61):
        for material,r,dy in [('berrywood',.50,-2.556),('window',.39,-2.578)]:
            pts=[local(dx-r,dy,-2.56),local(dx+r,dy,-2.56)]
            pts.extend(local(dx+r*cos(j*pi/24),dy,-1.69+r*sin(j*pi/24)) for j in range(25))
            obj('Quayside arch window',mesh('Quay arch',pts,[tuple(range(len(pts)))]),material=M[material])
        for off in (-.17,.17):
            rod('School cellar mullion',local(dx+off,-2.599,-2.54),local(dx+off,-2.599,-1.35),.020,'wood')
        rod('School cellar transom',local(dx-.38,-2.600,-1.70),local(dx+.38,-2.600,-1.70),.023,'wood')


def lilac_tree():
    # Curved scaffold branches and tapering racemes give the weeping lilac its own silhouette.
    x,y=-12.58,-1.13
    pier('Lilac bank',[(-13.61,-2.12),(-11.94,-2.43),(-11.50,-.38),(-12.68,.06),(-13.74,-.54)],.20)
    trim('Lilac trunk',[(x,y,.14),(x-.09,y,.93),(x+.14,y+.05,1.90),(x+.02,y+.08,2.87),
         (x-.37,y+.06,3.47)],[.24,.207,.164,.115,.042],'wood')
    for j in range(13):
        a=j*2.39996
        r=.78+.84*(.5+.5*cos(j*1.9))
        end=Vector((x+r*cos(a),y+r*.67*sin(a),3.36+.44*sin(j*.81)))
        origin=Vector((x+.06,y+.05,1.75+.061*j))
        mid=origin.lerp(end,.57);mid.z+=.63
        trim('Lilac bough',[origin,mid,end],[.098,.064,.024],'wood')
        for k in range(4):
            tip=end+Vector((.33*cos(a+k),.26*sin(a+k),.095*cos(k)))
            orb('Lilac leaf cluster',tip,(.275,.224,.143),M['green' if (k+j)%3 else 'sage'],(0,.19*k,a),seg=12)
            drop=.24+.48*rand.random()
            trim('Lilac flower stem',[tip,tip+Vector((.03,0,-drop*.55)),tip+Vector((.06,.02,-drop))],.011,'olive')
            for n in range(7):
                t=n/7;rr=.095*(1-.67*t)
                c=tip+Vector((.069*cos(n*2.4)*(1-t),.068*sin(n*2.4)*(1-t),-t*drop))
                orb('Lilac flower truss',c,(rr,rr*.83,rr*1.3),M[['patch','pink','sage','piping'][(k+j+n//3)%4]],seg=10)


def canal_normal():
    # A packed tangent-space ripple tile survives a standard glTF export.
    yy,xx=np.mgrid[0:192,0:192]*2*pi/192
    waves=.13*np.sin(xx+2*yy+.7*np.sin(xx))+.07*np.sin(3*xx-yy)+.035*np.sin(2*xx+5*yy)
    nx=(np.roll(waves,1,axis=1)-np.roll(waves,-1,axis=1))*7.2
    ny=(np.roll(waves,1,axis=0)-np.roll(waves,-1,axis=0))*7.2
    normal=np.stack((nx,ny,np.ones_like(nx)),axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    image=bpy.data.images.new('Canal ripple normals',192,192)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(np.dstack((normal*.5+.5,np.ones_like(nx))).astype('float32').ravel())
    image.pack()
    nodes=M['canal'].node_tree.nodes
    links=M['canal'].node_tree.links
    texture=nodes.new('ShaderNodeTexImage')
    texture.image=image
    bump=nodes.new('ShaderNodeNormalMap')
    bump.inputs['Strength'].default_value=.54
    links.new(texture.outputs['Color'],bump.inputs['Color'])
    links.new(bump.outputs['Normal'],nodes['Principled BSDF'].inputs['Normal'])


def build():
    for name,args in {'quay':('8f7598',.86),'wetstone':('685d7d',.52),'heath':('83749a',.86),
        'grove':('827093',.90),'orchard':('a386a9',.91),'hedge':('6c6182',.91),'hills':('9b90b6',.89),'canal':('6f6a98',.18,.47)}.items():
        mat(name,*args)
    canal_normal()
    group('30 • Watermill site and tram viaduct')
    foundations()
    school_walk()
    lilac_tree()
    bridge()
    millwheel()
    banks()
    skiff()
    obj('Mill_water',mesh('Canal surface',[(-64,-44,WATER),(64,-44,WATER),(64,46,WATER),(-64,46,WATER)],[(0,1,2,3)]),material=M['canal'])
