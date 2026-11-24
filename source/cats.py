"""Original feline models. Each cat has a named armature, rigidly bound mesh and editable action."""
import bpy
import math
import numpy as np
from mathutils import Vector, Matrix
import studio as s
from studio import box, orb, mesh, obj, sweep, curve, group, materials as M, pi, sin, cos

FPS=24


class Cat:
    def __init__(self,name,loc,yaw,scale):
        self.name,self.loc,self.yaw,self.scale=name,loc,yaw,scale
        self.bones={}
        self.parts=[]
        self.owner='Spine'
        group(name+' • character')
        s.part_owner=lambda o:self.parts.append((o,self.owner))

    def bone(self,name,at,parent=None):
        self.bones[name]=(Vector(at),parent)
        self.owner=name

    def finish(self):
        s.part_owner=None
        bones=bpy.data.armatures.new(self.name+' skeleton')
        rig=obj(self.name+'_Rig',bones)
        bpy.context.view_layer.objects.active=rig
        rig.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        for name,(head,parent) in self.bones.items():
            b=bones.edit_bones.new(name)
            b.head=head
            b.tail=head+Vector((0,.12,0))
            if parent: b.parent=bones.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        verts,faces,indices,smooth=[],[],[],[]
        slots,groups=[],{}
        blends=[]
        coat_colors=[]
        for part,bone in self.parts:
            p=part.data
            mat=part.material_slots[0].material
            if mat not in slots: slots.append(mat)
            slot=slots.index(mat)
            transform=Matrix.LocRotScale(part.location,part.rotation_euler.to_quaternion(),part.scale)
            start=len(verts)
            points=[transform@v.co for v in p.vertices]
            verts.extend(points)
            for vi,pt in enumerate(points):
                color=paint(self.name,part.name,mat.name,pt)
                if part.get('tip_tone') and vi>len(points)*.74:
                    mat_tip=M[part['tip_tone']]
                    color=tuple(min(1,mat_tip.diffuse_color[k]/max(.01,mat.diffuse_color[k])) for k in range(3))+(1,)
                coat_colors.append(color)
            if part.name.startswith('Continuous tail'):
                for vi in range(len(points)):
                    t=(vi//18)/(len(points)//18-1)*3
                    mix=max(0,min(2,t-.50))
                    lo=int(mix)
                    blends.append((start+vi,lo,mix-lo))
            else:
                groups.setdefault(bone,[]).extend(range(start,len(verts)))
            for f in p.polygons:
                faces.append(tuple(start+i for i in f.vertices))
                indices.append(slot)
                smooth.append(f.use_smooth)
            bpy.data.objects.remove(part,do_unlink=True)
        data=mesh(self.name+' coat and features',verts,faces)
        tint=data.color_attributes.new(name='Coat painting',type='BYTE_COLOR',domain='POINT')
        tint.data.foreach_set('color',np.array(coat_colors,dtype='float32').ravel())
        data.color_attributes.active_color=tint
        body=obj(self.name+'_Mesh',data)
        for mat in slots:
            surface=mat.copy()
            surface.name=self.name+' '+mat.name
            nodes=surface.node_tree.nodes
            color_node=nodes.new('ShaderNodeVertexColor')
            color_node.layer_name='Coat painting'
            mix=nodes.new('ShaderNodeMixRGB')
            mix.label='Feline coat pigment'
            mix.blend_type='MULTIPLY'
            mix.inputs[0].default_value=1
            mix.inputs[1].default_value=mat.diffuse_color
            surface.node_tree.links.new(color_node.outputs['Color'],mix.inputs[2])
            surface.node_tree.links.new(mix.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
            data.materials.append(surface)
        data.polygons.foreach_set('material_index',indices)
        data.polygons.foreach_set('use_smooth',smooth)
        body.parent=rig
        for bone,ids in groups.items():
            body.vertex_groups.new(name=bone).add(ids,1,'REPLACE')
        tail_groups=[body.vertex_groups.new(name='Tail.'+str(i)) for i in range(3)]
        for vi,lo,frac in blends:
            tail_groups[lo].add([vi],1-frac,'REPLACE')
            if frac: tail_groups[lo+1].add([vi],frac,'REPLACE')
        mod=body.modifiers.new('Feline articulation','ARMATURE')
        mod.object=rig
        rig.location=self.loc
        rig.rotation_euler.z=self.yaw
        rig.scale=(self.scale,)*3
        self.rig=rig
        for b in rig.pose.bones: b.rotation_mode='XYZ'
        return self

    def animate(self,bone,channel,keys):
        b=self.rig.pose.bones[bone]
        for t,value in keys:
            setattr(b,channel,value)
            b.keyframe_insert(channel,frame=round(t*FPS)+1,group=bone)
        return self

    def rot(self,bone,keys):
        return self.animate(bone,'rotation_euler',[(t,tuple(math.radians(x) for x in angles)) for t,angles in keys])

    def name_clip(self,label):
        self.rig.animation_data.action.name=label


def paint(cat,part,mat,p):
    x,y,z=p
    rgb=(1,1,1)
    if mat in ('ginger','gingerlight','black','blacklight','ivory','patch'):
        if cat=='Marmalade' and mat=='ginger':
            if 'Brow' in part or 'Lower jaw' in part:
                side=abs(x+.318)
                stripe=math.cos(side*46+(z-.34)*9+.6*sin(z*19))
                mask=min(1,max(0,(z-.37)*8)) if y<-.17 else .32
            else:
                stripe=math.cos(x*39+2*sin(y*6)+z*7)
                mask=min(.96,max(0,(z-.19)*4.4))
            band=min(1,max(0,(stripe-.36)*3))*mask
            rgb=(1-.28*band,1-.42*band,1-.24*band)
        elif cat=='Pip' and mat=='ivory':
            # Broad patches travel across the original coat; no appliquéd surface shells.
            if 'Brow' in part or 'Lower jaw' in part:
                field=(x-.008)+.046*sin(z*12)+.07*sin(y*9)
                if field>.068 and z>.78: rgb=(.72,.50,.90)
                if x<-.065 and z>.99+.07*sin(y*13): rgb=(.52,.44,.79)
            elif y>.015 and z>.22:
                if x>-.035+.10*sin(z*12+y*8): rgb=(.75,.51,.91)
                elif y>.12+.064*sin(z*13): rgb=(.55,.43,.83)
        elif cat=='Sable':
            band=max(0,cos(30*y+1.6*sin(5*z)))**5
            rgb=(.96-.09*band,.94-.11*band,1-.045*band)
    return (*rgb,1)


def barrel(name,sections,material):
    verts,faces=[],[]
    n=32
    for i,(y,z,w,h) in enumerate(sections):
        for j in range(n):
            a=j*2*pi/n
            verts.append((w*cos(a),y,z+h*sin(a)))
            if i:
                q=i*n+j
                f=i*n+(j+1)%n
                faces.append((q-n,q,f,f-n))
    faces.extend([tuple(range(n)),tuple(reversed(range(len(verts)-n,len(verts))))])
    return obj(name,mesh(name,verts,faces,True),material=M[material])


def fur(name,p,r,col,rot=(0,0,0)):
    return orb(name,p,r,M[col],rot,seg=40 if name in ('Brow and cheekbones','Curled body','Sitting pear-shaped flank') else 24)


def line(name,p,r,col):
    return curve(name,p,r,M[col],8)


def pinna(name,center,side,outline,col):
    # Rounded pinnae use three tapered cross-sections and a gently recessed inner surface.
    cx,cy,cz=center
    avg=Vector((sum(p[0] for p in outline)/len(outline),sum(p[1] for p in outline)/len(outline)))
    points=[]
    for idx,b in enumerate(outline):
        a=Vector(outline[idx-1]); b=Vector(b)
        c=Vector(outline[(idx+1)%len(outline)]); d=Vector(outline[(idx+2)%len(outline)])
        for j in range(3):
            t=j/3
            points.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    n=len(points)
    verts=[]
    for scale,depth in ((.57,.057),(.91,.037),(1.0,0),(.94,-.042),(.63,-.066)):
        for p in points:
            q=avg.lerp(p,scale)
            verts.append((cx+side*q.x,cy+depth+.16*(q.y-avg.y),cz+q.y))
    faces=[]
    for i in range(4):
        for j in range(n):
            k=(j+1)%n
            faces.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    faces += [tuple(reversed(range(n))),tuple(range(4*n,5*n))]
    if side>0: faces=[f[::-1] for f in faces]
    return obj(name,mesh(name,verts,faces,True),material=M[col])


def heart_charm(name,p,width,col):
    x,y,z=p
    outline=[]
    for i in range(32):
        a=i*2*pi/32
        outline.append((x+width*.5*sin(a)**3,z+width*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)+2)/32))
    s.panel(name,outline,y,width*.11,M[col])


def bow_clip(name,x,y,z,r,col):
    for side in (-1,1):
        fur(name+' satin loop',(x+side*r*.57,y,z+.025),(.72*r,.29*r,.50*r),col,(0,-side*.39,0))
        line(name+' ribbon fold',[(x+side*r*.31,y-.276*r,z+.022),(x+side*r*.59,y-.30*r,z+.014),
                                (x+side*r*.86,y-.24*r,z-.011)],r*.037,'piping')
    fur(name+' knot',(x,y-.20*r,z+.015),(.37*r,.33*r,.38*r),'frost')
    for side in (-1,1):
        s.panel('Notched silk tail',[(x,z+.009),(x+side*.37*r,z-.65*r),
            (x+side*.69*r,z-.80*r),(x+side*.42*r,z-.40*r),(x+side*.22*r,z+.02)],y+.008,r*.08,M[col])


def head(cat,center,coat,style):
    x,y,z=center
    cat.bone('Head',(x,y+.122,z-.073),'Spine')
    fur('Brow and cheekbones',(x,y,z),(.394,.326,.309),coat)
    fur('Lower jaw',(x,y-.094,z-.099),(.285,.225,.174),coat)
    for side in (-1,1):
        cat.bone('Ear.'+str(side),(x+side*.236,y+.002,z+.18),'Head')
        tip=.414 if style!='ginger' else .381
        outline=[(.100,.190),(.123,.259),(.172,.354),(.242,tip),(.286,tip+.013),
                 (.319,tip-.022),(.350,.238),(.336,.154),(.214,.150)]
        ear_coat='patch' if style=='calico' and side==1 else coat
        pinna('Soft outer pinna',(x,y-.048,z),side,outline,ear_coat)
        inset=[(.162,.211),(.179,.269),(.218,.333),(.267,tip-.036),(.287,tip-.042),
               (.308,.270),(.312,.211),(.269,.186),(.205,.189)]
        pinna('Pink suede inner ear',(x,y-.109,z+.006),side,inset,'ear')
        if style=='calico' and side==1:
            bow_clip('Lilac ear bow',x+side*.263,y-.170,z+.245,.107,'sage')
        cat.owner='Head'
        cheek={'ginger':'gingerlight','miette':'frost','black':'blacklight','calico':'ivory','baker':'frost','sugar':'frost','porter':'frost','florist':'ivory','student':'frost'}[style]
        fur('Petal muzzle',(x+side*.087,y-.272,z-.086),(.139,.100,.091),cheek)
        fur('Rosy cheek',(x+side*.250,y-.251,z-.083),(.068,.022,.035),'blush',(0,-side*.10,side*.35))
        ex,ey,ez=x+side*.160,y-.284,z+.040
        if style=='ginger':
            coords=[(ex-.089,ey+.014,ez+.021),(ex-.043,ey-.034,ez-.018),
                    (ex+.028,ey-.038,ez-.020),(ex+.082,ey-.012,ez+.016)]
            line('Dreaming eye',coords,[.005,.012,.012,.004],'gingershade')
            for j in range(2):
                a=coords[0 if side<0 else -1]
                line('Tiny outer eyelash',[a,(a[0]+side*(.019-j*.013),a[1]+.003,a[2]-.030+j*.014)],[.007,.002],'gingershade')
        else:
            cat.bone('Lid.'+str(side),(ex,ey,ez),'Head')
            tilt=(0,side*.045,side*.18)
            fur('Rounded plum eye',(ex,ey,ez),(.111,.045,.106),'ink',tilt)
            fur('Iris colour',(ex,ey-.032,ez-.004),(.096,.026,.092),'iris' if style=='black' else 'sageeye',tilt)
            fur('Glossy plum pupil',(ex,ey-.055,ez+.003),(.074,.014,.075),'pupil',tilt)
            fur('Large window catchlight',(ex-.029,ey-.067,ez+.035),(.025,.006,.024),'glint')
            fur('Small window catchlight',(ex+.031,ey-.068,ez-.025),(.011,.005,.011),'glint')
            line('Rose reflection in iris',[(ex-.039,ey-.050,ez-.068),(ex-.002,ey-.058,ez-.081),
                    (ex+.034,ey-.050,ez-.065)],[.004,.006,.002],'frost')
            cat.owner='Head'
        for j in range(3):
            z0=z-.093-j*.017
            line('Fine whisker',[(x+side*.157,y-.350,z0),(x+side*.266,y-.354,z0+.006),
                 (x+side*(.392+.026*j),y-.312,z0+.017-j*.021)], [.005,.0036,.0008],
                 'frost' if style=='black' else 'gingershade')
    cat.owner='Head'
    heart_charm('Heart-shaped nose',(x,y-.367,z-.068),.087,'nose')
    for side in (-1,1):
        line('Sweet smile',[(x,y-.374,z-.095),(x+side*.024,y-.362,z-.127),
                            (x+side*.061,y-.352,z-.119),(x+side*.082,y-.344,z-.104)],
                            [.008,.008,.006,.003],'ink')
    if style=='black':
        band=[(x+.202*cos(i*pi/18),y+.082+.22*sin(i*pi/18),z-.225) for i in range(37)]
        sweep('Lavender velvet collar',band,.025,M['cushion'],12)
        heart_charm('Little gold locket',(x,y-.198,z-.279),.110,'brass')
        heart_charm('Pink enamel locket centre',(x,y-.204,z-.274),.075,'pink')
    if style=='ginger':
        curve('Folded nightcap',[(x+.019,y+.001,z+.219),(x+.036,y+.033,z+.329),
                              (x+.162,y+.038,z+.401),(x+.268,y+.025,z+.357),(x+.299,y+.002,z+.289)],
                              [.194,.165,.108,.063,.027],M['cap'],18)
        fur('Nightcap pom-pom',(x+.308,y-.004,z+.286),(.070,.066,.074),'frost')
        for j in range(4):
            fur('Stitched bonnet heart',(x-.09+j*.070,y-.125+j*.019,z+.263+j*.009),(.018,.018,.020),'piping')
    if style=='baker':
        fur('Ruffled chef hat brim',(x,y-.015,z+.278),(.223,.186,.074),'pink')
        for dx,dz in [(-.115,.388),(0,.436),(.115,.388)]:
            fur('Cream toque puff',(x+dx,y+.025,z+dz),(.108,.123,.117),'frost')
    if style=='student':
        for side in (-1,1):
            ex=x+side*.165
            points=[(ex+.137*cos(j*pi/20),y-.357,z+.046+.125*sin(j*pi/20)) for j in range(41)]
            sweep('Rose-gold reading glasses',points,.008,M['bronze'],7)
        line('Spectacle bridge',[(x-.035,y-.354,z+.059),(x,y-.364,z+.081),
             (x+.035,y-.354,z+.059)],.008,'bronze')
        bow_clip('Apprentice gingham bow',x+.247,y-.159,z+.254,.108,'piping')
    if style=='porter':
        fur('Porter pillbox cap',(x,y+.008,z+.284),(.222,.177,.085),'cap',(0,-.09,0))
        fur('Porter cap brim',(x,y-.135,z+.243),(.180,.103,.023),'berrywood')
        heart_charm('Little cap badge',(x,y-.169,z+.303),.077,'brass')
    if style=='florist':
        for i in range(5):
            a=i*2*pi/5
            fur('Camellia petal',(x+.248+.050*cos(a),y-.166,z+.220+.05*sin(a)),(.051,.022,.045),'pink')
        fur('Camellia pearl',(x+.248,y-.191,z+.22),(.028,.016,.034),'brass')
    if style=='sugar':
        bow_clip('Sugared strawberry bow',x-.211,y-.159,z+.252,.115,'cushion')
    if style=='miette':
        fur('Powder pink beret',(x-.115,y+.011,z+.303),(.241,.200,.095),'cushion',(0,-.26,0))
        fur('Velvet beret stem',(x-.104,y+.005,z+.388),(.031,.030,.037),'pink')
        for j in range(5):
            a=j*2*pi/5
            fur('Beret flower petal',(x-.247+.04*cos(a),y-.155,z+.303+.04*sin(a)),(.049,.027,.044),'frost')
        fur('Beret flower pearl',(x-.247,y-.185,z+.307),(.024,.027,.023),'brass')


def legs(cat,style,knee,foot,shoulder,name,coat,toe):
    cat.bone(name,shoulder,'Spine')
    pts=[shoulder,knee,foot]
    curve('Tapered leg',pts,[.115,.079,.059],M[coat],14)
    px,py,pz=foot
    fur('Soft paw',(px,py-.045,pz),(.109,.139,.072),toe)
    for j in range(3):
        fur('Toe',(px+(j-1)*.050,py-.129,pz-.006),(.044,.044,.042),toe)
        if name=='Swat':
            fur('Pink toe bean',(px+(j-1)*.044,py-.127,pz-.042),(.023,.027,.012),'nose')
    if name=='Swat':
        fur('Pink paw pad',(px,py-.052,pz-.071),(.062,.055,.015),'blush')


def tail(cat,pts,radii,col,tip=None):
    for i in range(3):
        cat.bone('Tail.'+str(i),pts[i*2],'Spine' if i==0 else 'Tail.'+str(i-1))
    shape=curve('Continuous tail',pts,radii,M[col],18,steps=6)
    if tip:
        # Pigment is painted on the tip together with the rest of the coat.
        shape['tip_tone']=tip


def walk():
    cat=Cat('Sable',(-.78,.43,2.517),-1.39,1.02)
    cat.bone('Spine',(0,0,.59))
    barrel('Supple torso',[(-.48,.70,.075,.11),(-.425,.692,.165,.20),(-.32,.66,.217,.267),(-.16,.641,.244,.28),(.01,.644,.235,.26),(.17,.656,.214,.229),(.32,.667,.229,.238),(.46,.675,.224,.24),(.57,.686,.172,.205),(.635,.689,.085,.133),(.65,.69,.022,.044)],'black')
    fur('Neck',(0,-.43,.79),(.193,.195,.234),'black',(-.32,0,0))
    head(cat,(0,-.55,.934),'black','black')
    for side in (-1,1):
        sy=.022 if side==1 else -.027
        legs(cat,'black',(side*.157,.47,.32),(side*.16,.33+sy,.07),(side*.157,.43,.63),'Hind.'+str(side),'black','blacklight')
        lift=side==-1
        legs(cat,'black',(side*.165,-.35,.37),(side*.157,-.49 if lift else -.36,.18 if lift else .070),(side*.143,-.34,.65),'Fore.'+str(side),'black','blacklight')
    tail(cat,[(0,.54,.71),(0,.76,.77),(.02,.96,.91),(.055,1.10,1.15),(.10,1.19,1.38),(.14,1.30,1.45),(.155,1.39,1.40)],[.107,.096,.08,.070,.058,.039,.009],'black')
    cat.finish()
    # Turn across the ledge so both eyes read in the opening view.
    cat.rot('Head',[(0,(0,-3,27)),(2,(2,-3,29)),(4.6,(0,-3,25)),(5.6,(15,-5,36)),(7.4,(14,-4,39)),(9,(2,-3,29)),(12,(-2,-2,24)),(16,(0,-3,27))])
    cat.rot('Fore.-1',[(0,(0,0,0)),(3.8,(0,0,0)),(5,(9,0,0)),(8,(9,0,0)),(10,(-13,0,0)),(11,(-13,0,0)),(13,(0,0,0)),(16,(0,0,0))])
    for j in range(3):
        cat.rot('Tail.'+str(j),[(0,(0,0,0)),(3+j*.4,(-3,4,4)),(6+j*.3,(2,-3,-5)),(11+j*.4,(-2,2,2)),(16,(0,0,0))])
    blink(cat,[2.6,8.35,13.7])
    cat.name_clip('Sable_Watch')


def blink(cat,times):
    for side in (-1,1):
        keys=[(0,(1,1,1)),(16,(1,1,1))]
        for t in times:
            keys.extend([(t,(1,1,1)),(t+.10,(1,1,.09)),(t+.23,(1,1,1))])
        cat.animate('Lid.'+str(side),'scale',keys)


def sleep():
    cat=Cat('Marmalade',(1.62,.79,2.816),-.26,1.00)
    cat.bone('Spine',(0,0,.19))
    fur('Curled body',(0,.033,.215),(.645,.356,.231),'ginger')
    fur('Round haunch',(.355,.00,.235),(.342,.326,.238),'ginger')
    head(cat,(-.318,-.152,.349),'ginger','ginger')
    cat.owner='Spine'
    for p in [(-.40,-.344,.113),(-.21,-.366,.097)]:
        fur('Tucked paw',p,(.123,.136,.073),'gingerlight')
    tail(cat,[(.48,.18,.23),(.63,.09,.18),(.68,-.07,.139),(.54,-.25,.112),(.32,-.32,.105),(.12,-.33,.115),(-.015,-.291,.128)],[.14,.132,.127,.116,.103,.085,.025],'ginger','gingerlight')
    cat.finish()
    cat.animate('Spine','scale',[(i*2,(1,1,1.045 if i%2 else 1)) for i in range(13)])
    cat.rot('Ear.-1',[(0,(0,0,0)),(5.5,(0,0,0)),(5.85,(9,6,-14)),(6.12,(1,1,-2)),(6.48,(4,1,-5)),(6.93,(0,0,0)),(7.18,(7,3,-8)),(7.54,(0,0,0)),(24,(0,0,0))])
    cat.name_clip('Marmalade_Sleep')


def sit():
    cat=Cat('Pip',(-.96,-.69,.146),-.44,.98)
    cat.bone('Spine',(0,.09,.39))
    fur('Sitting pear-shaped flank',(0,.115,.412),(.291,.32,.374),'ivory',(-.18,0,0))
    fur('Bib',(0,-.079,.57),(.233,.204,.294),'ivory')

    fur('Ink haunch',(-.166,.145,.291),(.177,.249,.21),'black')
    for side in (-1,1):
        fur('Folded hock',(side*.209,.149,.194),(.159,.22,.152),'patch' if side==1 else 'black')
        fur('Hind toes',(side*.221,-.004,.064),(.119,.158,.063),'ivory')
    head(cat,(0,-.137,.872),'ivory','calico')
    legs(cat,'calico',(.117,-.19,.328),(.14,-.238,.073),(.123,-.106,.565),'Planted','ivory','ivory')
    legs(cat,'calico',(-.226,-.202,.392),(-.28,-.301,.51),(-.14,-.12,.62),'Swat','patch','ivory')
    tail(cat,[(.048,.31,.30),(.17,.45,.19),(.33,.42,.098),(.456,.28,.087),(.465,.09,.084),(.432,-.045,.108),(.385,-.118,.15)],[.105,.095,.087,.077,.071,.052,.016],'patch','black')
    cat.finish()
    cat.rot('Head',[(0,(-4,1,2)),(3.4,(-4,1,2)),(4.3,(-18,-8,-14)),(5,(-24,-8,-18)),(5.6,(-30,0,-14)),(6.25,(-21,7,5)),(7.4,(-12,-3,-13)),(9.3,(-4,1,2)),(16,(-4,1,2))])
    cat.rot('Swat',[(0,(0,0,0)),(4,(0,0,0)),(5,(13,3,-4)),(5.35,(22,0,-8)),(5.60,(-116,14,9)),(5.8,(-87,12,7)),(6.2,(-28,7,1)),(7,(3,1,-2)),(8,(0,0,0)),(16,(0,0,0))])
    cat.rot('Ear.1',[(0,(0,0,0)),(3.4,(0,0,0)),(3.9,(0,7,17)),(6.8,(0,6,12)),(8,(0,0,0)),(16,(0,0,0))])
    # Lift through the shoulder on the reaching frames; resolve the final paw contact precisely.
    cat.animate('Swat','location',[(0,(0,0,0)),(4.5,(0,0,0)),(5.35,(-.012,-.025,.034)),(5.60,(-.06,-.067,.145)),(5.8,(-.06,-.06,.13)),(6.4,(-.01,-.01,.025)),(7,(0,0,0)),(16,(0,0,0))])
    blink(cat,[1.7,8.25,12.3])
    cat.name_clip('Pip_Thread')


def miette():
    cat=Cat('Miette',(-7.43,.26,1.984),.08,.99)
    cat.bone('Spine',(0,.08,.43))
    fur('Lilac pear-shaped flank',(0,.11,.39),(.32,.334,.353),'miette')
    fur('Cream apron',(0,-.124,.49),(.226,.191,.243),'ivory')
    for side in (-1,1):
        fur('Folded hind leg',(side*.194,.146,.194),(.173,.219,.155),'miette')
        fur('Paw tips',(side*.197,-.02,.063),(.117,.139,.063),'ivory')
    head(cat,(0,-.123,.853),'miette','miette')
    for side in (-1,1):
        legs(cat,'miette',(side*.133,-.19,.302),(side*.135,-.36 if side>0 else -.23,.105 if side>0 else .073),(side*.12,-.115,.53),'Front.'+str(side),'miette','ivory')
    tail(cat,[(0,.29,.34),(.14,.44,.216),(.36,.43,.133),(.48,.29,.100),(.47,.13,.095),(.405,.045,.142),(.34,.006,.173)],[.105,.094,.083,.077,.059,.046,.012],'miette')
    cat.owner='Spine'
    fur('Velvet neck ribbon left',(-.125,-.289,.519),(.133,.033,.073),'cushion',(0,.35,0))
    fur('Velvet neck ribbon right',(.125,-.289,.519),(.133,.033,.073),'cushion',(0,-.35,0))
    fur('Ribbon knot',(0,-.318,.521),(.054,.027,.055),'pink')
    cat.finish()
    cat.rot('Head',[(0,(3,-4,-4)),(4.3,(3,-4,-4)),(5.3,(-4,-6,32)),(7,(-5,-3,39)),(8.5,(8,0,10)),(12,(3,-4,-4)),(24,(3,-4,-4))])
    cat.rot('Front.1',[(0,(0,0,0)),(6,(0,0,0)),(7.2,(-19,1,-4)),(9,(-19,1,-4)),(11,(0,0,0)),(24,(0,0,0))])
    cat.rot('Ear.1',[(0,(0,0,0)),(3,(0,0,0)),(3.2,(11,-3,-8)),(3.65,(0,0,0)),(16,(0,0,0))])
    cat.rot('Tail.2',[(0,(0,0,0)),(6,(0,0,0)),(7.5,(-6,10,9)),(9,(6,-8,-6)),(11,(0,0,0)),(16,(0,0,0))])
    blink(cat,[2.15,7.4,11.33])
    cat.name_clip('Miette_Counter_Watch')


def bakery_cat(name,loc,scale,coat,role):
    yaw={'baker':-.16,'student':.39}.get(role,.12)
    cat=Cat(name,loc,yaw,scale)
    cat.bone('Spine',(0,.09,.39))
    fur('Rounded bakery kitten flank',(0,.112,.387),(.287,.297,.354),coat)
    fur('Pale bib',(0,-.128,.512),(.209,.163,.231),'ivory')
    for side in (-1,1):
        fur('Tucked hind foot',(side*.179,.092,.161),(.169,.169,.138),coat)
        fur('Tiny paw marking',(side*.183,-.013,.066),(.095,.105,.055),'frost')
    head(cat,(0,-.132,.849),coat,role)
    for side in (-1,1):
        raised=(role=='baker' and side==1) or role=='student'
        legs(cat,role,(side*.14,-.171,.32),(side*.14,-.309 if raised else -.249,.412 if raised else .065),
            (side*.125,-.112,.559),'Front.'+str(side),coat,'frost')
    cat.owner='Spine'
    heart_charm('Stitched apron pocket',(0,-.279,.481),.119,'nose')
    if role=='student':
        for side in (-1,1):
            tilt=(.66,side*.06,side*.083)
            box('Recipe journal cover',(side*.117,-.334,.405),(.235,.222,.023),M['berrywood'],.011,tilt)
            box('Recipe journal leaves',(side*.117,-.337,.423),(.223,.206,.020),M['flour'],.006,tilt)
            for j in range(3):
                box('Recipe ruling',(side*.117,-.388+j*.038,.402+j*.028),
                    (.144-.018*j,.008,.007),M['sage'],.002,tilt)
    tail(cat,[(.031,.30,.31),(.171,.422,.19),(.326,.372,.099),(.411,.241,.082),
              (.387,.097,.074),(.333,.014,.119),(.300,-.052,.162)],
              [.093,.085,.070,.067,.055,.036,.012],coat,'patch')
    cat.finish()
    if role=='baker':
        cat.rot('Front.1',[(0,(0,0,0)),(2.4,(0,0,0)),(3.5,(12,-7,0)),(4.1,(-7,3,0)),
                           (4.6,(14,-7,0)),(5.05,(-7,2,0)),(5.5,(13,-7,0)),(6.1,(-12,0,0)),(7.3,(0,0,0)),(24,(0,0,0))])
        cat.rot('Head',[(0,(0,0,4)),(2.5,(0,0,4)),(3.4,(13,1,8)),(5.5,(16,-2,4)),(8,(0,0,2)),(16,(0,0,4))])
    elif role=='student':
        cat.rot('Head',[(0,(8,2,-7)),(3,(16,-2,-11)),(5,(14,1,4)),(7,(-9,1,17)),
                        (9,(-7,2,19)),(12,(18,-1,-6)),(16,(8,2,-7))])
        cat.rot('Front.1',[(0,(0,0,0)),(3,(-9,1,-4)),(5,(1,0,6)),(8,(0,0,0)),(16,(0,0,0))])
        cat.rot('Ear.-1',[(0,(0,0,0)),(6.5,(0,0,0)),(6.8,(11,2,-6)),(7.4,(0,0,0)),(16,(0,0,0))])
    else:
        cat.rot('Head',[(0,(15,-5,-7)),(6.2,(15,-5,-7)),(7.15,(-7,-4,-25)),(9,(-8,-4,-28)),
                        (11,(7,-7,-3)),(14,(15,-5,-7)),(24,(15,-5,-7))])
        cat.rot('Tail.2',[(0,(0,0,0)),(4.2,(6,0,9)),(6.7,(-5,-7,1)),(11,(0,0,0)),(16,(0,0,0))])
    blink(cat,[1.6,7.1,12.9] if role=='baker' else [2.3,6.0,11.8])
    if role in ('florist','porter'):
        cat.rot('Head',[(0,(-3,2,-6)),(5,(-5,3,8)),(9,(-1,-2,15)),(12,(8,3,-17)),
                        (15,(4,-3,-24)),(18,(-6,2,5)),(24,(-3,2,-6))])
    cat.name_clip(name+'_Bakery')
    return cat.rig
