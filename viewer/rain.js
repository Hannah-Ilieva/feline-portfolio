import { Reflector, Color, SphereGeometry, Mesh, MeshBasicMaterial, BufferGeometry, Float32BufferAttribute, Points, PointsMaterial, CanvasTexture } from './vendor/three.js';

// The irregular GLB surface stays usable on its own. The live view reuses its actual outline.
export function makeRain(pool, scene, camera) {
  const geometry = pool.geometry.clone();
  geometry.translate(0, -.149, 0);
  geometry.rotateX(Math.PI / 2);
  const shader = {
    ...Reflector.ReflectorShader,
    uniforms: { ...Reflector.ReflectorShader.uniforms, phase: {value: 8}, night: {value: 0}, time: {value: 0}, petal: {value: -1} },
    vertexShader: `
      uniform mat4 textureMatrix;
      varying vec4 projected;
      varying vec3 worldPoint;
      void main() {
        projected = textureMatrix * vec4(position,1.);
        worldPoint = (modelMatrix * vec4(position,1.)).xyz;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
      }`,
    fragmentShader: `
      uniform sampler2D tDiffuse;
      uniform float phase, night, time, petal;
      varying vec4 projected;
      varying vec3 worldPoint;
      void main() {
        vec2 radial = worldPoint.xz - vec2(3.25,1.45);
        float r = length(radial);
        float delta = r - phase * .64;
        float ring = sin(delta * 48.) * exp(-delta*delta*36.) * exp(-phase*1.65);
        float streams=0.;
        for(int i=0;i<3;i++) {
          float a=float(i)*2.094395+1.15;
          vec2 delta=worldPoint.xz-(vec2(1.57,2.24)+.90*vec2(cos(a),sin(a)));
          float rad=length(delta);
          streams+=sin(rad*35.-time*7.)*exp(-rad*5.4);
        }
        vec2 petalRadial=worldPoint.xz-vec2(.69,2.74);
        float p=length(petalRadial)-petal*.43;
        float landing=step(0.,petal)*sin(p*51.)*exp(-p*p*90.)*exp(-max(0.,petal)*2.0);
        float sheen=sin(worldPoint.x*9.+worldPoint.z*6.+time*1.5)*
          sin(worldPoint.z*14.+time*.99);
        vec2 uv = projected.xy / projected.w;
        uv+=vec2(sheen*.00077+streams*.0021,streams*.0017)+normalize(petalRadial+vec2(.0001))*landing*.008;
        uv += radial / max(r,.001) * ring * .007;
        vec3 reflected = texture2D(tDiffuse, clamp(uv,.001,.999)).rgb;
        vec3 floorTint = mix(vec3(.27,.16,.33),vec3(.062,.028,.126),night);
        float fountainGlow=exp(-1.9*length(worldPoint.xz-vec2(1.56,2.24)));
        floorTint+=fountainGlow*vec3(.19,.047,.20);
        // The rim lantern casts a broken column toward the viewer across the petal landing.
        vec2 along=normalize((cameraPosition.xz-vec2(.53,1.03))+vec2(.0001));
        vec2 fromLamp=worldPoint.xz-vec2(.53,1.03);
        float reach=dot(along,fromLamp);
        float width=.045+.056*max(0.,reach);
        float lateral=dot(vec2(-along.y,along.x),fromLamp)+.018*sheen+.029*landing;
        float trail=exp(-lateral*lateral/(width*width))*exp(-1.45*max(reach,0.))*smoothstep(0.,.20,reach);
        reflected+=night*vec3(.69,.33,.13)*trail*(.25+.75*pow(.5+.5*sin(reach*42.+sheen*3.+time*1.4),2.));
        float facing = abs(normalize(cameraPosition-worldPoint).y);
        float strength = .48 + .46*pow(1.-facing,2.);
        gl_FragColor=vec4(mix(floorTint,reflected,strength)+max(ring,0.)*.065+(max(streams,0.)+landing*.65)*vec3(.045,.032,.047),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  };
  const mirror = new Reflector(geometry, {textureWidth:640,textureHeight:640,multisample:0,shader});
  mirror.rotation.x = -Math.PI / 2;
  mirror.position.y = .151;
  scene.add(mirror);
  pool.visible = false;
  const drop = new Mesh(new SphereGeometry(.026,10,8), new MeshBasicMaterial({color:new Color('#a4c0c2')}));
  scene.add(drop);
  const sprayTexture = document.createElement('canvas');
  sprayTexture.width=sprayTexture.height=32;
  const ctx=sprayTexture.getContext('2d');
  const sheen=ctx.createRadialGradient(16,16,0,16,16,16);
  sheen.addColorStop(0,'rgba(255,248,253,.95)');
  sheen.addColorStop(.47,'rgba(237,194,255,.62)');
  sheen.addColorStop(1,'rgba(237,194,255,0)');
  ctx.fillStyle=sheen; ctx.fillRect(0,0,32,32);
  const capacity=144, jets=new BufferGeometry();
  jets.setAttribute('position',new Float32BufferAttribute(new Float32Array(capacity*3),3));
  jets.setAttribute('seed',new Float32BufferAttribute(Array.from({length:capacity},(_,i)=>i),1));
  const fountainTime={value:0};
  const sprayMat=new PointsMaterial({map:new CanvasTexture(sprayTexture),color:0xffecff,
    transparent:true,depthWrite:false,size:3.2,sizeAttenuation:false,opacity:.91});
  sprayMat.onBeforeCompile=shader=>{
    shader.uniforms.fountainTime=fountainTime;
    shader.vertexShader='attribute float seed; uniform float fountainTime;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>',`
        float a=mod(seed,3.)*2.0943951+1.15;
        float t=fract(seed/144.+fountainTime*1.24);
        float r=.07+.86*t;
        float flutter=(mod(seed,7.)-3.)*.005*t;
        vec3 transformed=vec3(1.57+r*cos(a)+flutter,1.435+.94*t-2.225*t*t,2.24+r*sin(a)+flutter);
      `);
  };
  const spray=new Points(jets,sprayMat);
  spray.frustumCulled=false;
  scene.add(spray);
  let frames=0, stride=2, force=false, distant=false;
  const reflect = mirror.onBeforeRender;
  mirror.onBeforeRender = function(...args) {
    if(args[2]!==camera)return;
    if (force || frames++ % (distant?12:stride) === 0) reflect.apply(this,args);
  };
  return {
    detail(tier) {
      stride = [2,3,5][tier];
      jets.setDrawRange(0,tier===2?72:capacity);
      const size = [640,384,224][tier];
      mirror.getRenderTarget().setSize(size,size);
    },
    update(time, night, still, refresh, wide, breezeTime) {
      distant=wide;
      force=refresh;
      const phase = (time+1.55) % 6.7;
      drop.visible = !still && phase < .44;
      drop.position.set(3.25,.63-.48*(phase/.44)**2,1.45);
      drop.scale.set(.76,1+phase,.76);
      mirror.material.uniforms.phase.value = still || phase<.44 ? 8 : phase-.44;
      mirror.material.uniforms.night.value = night;
      mirror.material.uniforms.time.value = time;
      mirror.material.uniforms.petal.value = still ? -1 : breezeTime%16-7.62;
      spray.visible=!still;
      fountainTime.value=time;
    }
  };
}
