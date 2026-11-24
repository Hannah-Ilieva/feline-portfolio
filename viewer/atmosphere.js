import { AdditiveBlending, CanvasTexture, Color, Mesh, MeshBasicMaterial, PlaneGeometry,
  BufferGeometry, Float32BufferAttribute, Points, ShaderMaterial, Sprite, SpriteMaterial, Vector3 } from './vendor/three.js';

export function addAtmosphere(scene,world) {
  const sky = new Mesh(new PlaneGeometry(2,2),new ShaderMaterial({
    uniforms:{night:{value:1},aspect:{value:1}},
    depthWrite:false,depthTest:false,
    vertexShader:`
      varying vec2 st;
      void main() { st=uv; gl_Position=vec4(position.xy,.999,1.); }`,
    fragmentShader:`
      uniform float night,aspect;
      varying vec2 st;
      float hash(vec2 p) { return fract(sin(dot(p,vec2(65.13,147.37)))*43758.5453); }
      void main() {
        vec2 p=st-.5;
        float haze=exp(-pow((p.y+.054+.13*p.x)/.31,2.)-pow(p.x/.61,2.));
        float rim=smoothstep(.22,.74,length(vec2(p.x*.78,p.y)));
        vec3 day=mix(vec3(.51,.36,.59),vec3(.84,.60,.76),haze*.83);
        vec3 dark=mix(vec3(.008,.005,.030),vec3(.105,.047,.170),haze*.84);
        dark+=vec3(.166,.065,.143)*exp(-length((p-vec2(-.34,.04))*vec2(2.6,4.3))*2.2);
        // Soft layers of apricot light across the violet evening horizon.
        float bank=p.y+.20+.037*sin(p.x*6.)+.018*sin(p.x*13.+.7);
        dark+=vec3(.079,.030,.048)*exp(-bank*bank*88.)*(1.-smoothstep(.10,.65,abs(p.x+.12)));
        vec2 cell=st*vec2(89.*aspect,89.);
        vec2 id=floor(cell);
        float chance=hash(id);
        vec2 point=vec2(hash(id+1.7),hash(id+4.2))*.61+.195;
        float radius=length(fract(cell)-point);
        float stars=(1.-smoothstep(.0,.089+hash(id+7.)*.11,radius))*step(.973,chance)*(.24+chance*.38);
        vec3 col=mix(day,dark,night)*(1.-rim*.38)+stars*night*vec3(.68,.51,.86);
        col+=.0017*(hash(gl_FragCoord.xy)-.5);
        gl_FragColor=vec4(col,1.);
        #include <colorspace_fragment>
      }`
  }));
  sky.frustumCulled=false;
  sky.renderOrder=-100;
  scene.add(sky);

  const glowCanvas=document.createElement('canvas');
  glowCanvas.width=glowCanvas.height=96;
  const g=glowCanvas.getContext('2d');
  const grad=g.createRadialGradient(48,48,0,48,48,48);
  for (const [t,a] of [[0,1],[.13,.51],[.42,.12],[.78,.022],[1,0]]) grad.addColorStop(t,`rgba(255,255,255,${a})`);
  g.fillStyle=grad;g.fillRect(0,0,96,96);
  const halo=new CanvasTexture(glowCanvas);
  // Camera-facing quads keep their physical size in both the main and reflected views.
  const centres=[],corners=[],lamps=[];
  const addGlow=(position,size,index,bridge=0)=>{
    for(const [u,v] of [[0,0],[1,0],[1,1],[0,0],[1,1],[0,1]]){
      centres.push(position.x,position.y,position.z);
      corners.push(u,v);
      lamps.push(size,index,bridge);
    }
  };
  world.updateMatrixWorld(true);
  let i=0;
  world.traverse(o=>{
    if(o.name.startsWith('Glow_')) {
      const p=new Vector3();
      if(o.isMesh){
        o.geometry.computeBoundingBox();
        o.localToWorld(o.geometry.boundingBox.getCenter(p));
      }else{o.getWorldPosition(p);}
      addGlow(p,1.05,i++,Number(o.name.startsWith('Glow_bridge')));
      o.castShadow=false;
    }
  });
  addGlow(new Vector3(-3.82,9.87,-4.57),5.8,1);
  addGlow(new Vector3(1.85,5.48,-1.71),1.54,4);
  addGlow(new Vector3(1.61,3.48,-.93),1.45,4);
  addGlow(new Vector3(3.36,3.47,-.75),1.23,2);
  addGlow(new Vector3(-7.35,2.90,-1.28),2.10,3);

  const glowGeometry=new BufferGeometry();
  glowGeometry.setAttribute('position',new Float32BufferAttribute(centres,3));
  glowGeometry.setAttribute('uv',new Float32BufferAttribute(corners,2));
  glowGeometry.setAttribute('lamp',new Float32BufferAttribute(lamps,3));
  const glowMaterial=new ShaderMaterial({
    uniforms:{halo:{value:halo},night:{value:1},clock:{value:0},trolleyX:{value:0}},
    transparent:true,depthWrite:false,blending:AdditiveBlending,toneMapped:false,
    vertexShader:`
      attribute vec3 lamp;
      uniform float night,clock,trolleyX;
      varying vec2 coord;
      varying float power,passing;
      void main(){
        coord=uv;
        passing=lamp.z*night*(1.-smoothstep(.4,2.6,abs(position.x-trolleyX)));
        power=(.07+.46*clamp(night*1.8-lamp.y*.038,0.,1.))*(.98+.02*sin(clock*2.2+lamp.y));
        vec4 p=modelViewMatrix*vec4(position,1.);
        p.xy+=(uv-.5)*lamp.x*(1.+.58*passing);
        gl_Position=projectionMatrix*p;
      }`,
    fragmentShader:`
      uniform sampler2D halo;
      varying vec2 coord;
      varying float power,passing;
      void main(){
        vec3 colour=mix(vec3(1.,.65,.36),vec3(1.,.42,.62),passing*.65);
        gl_FragColor=vec4(colour,texture2D(halo,coord).a*(power+.50*passing));
        #include <colorspace_fragment>
      }`
  });
  const lampHalos=new Mesh(glowGeometry,glowMaterial);
  lampHalos.renderOrder=3;lampHalos.frustumCulled=false;scene.add(lampHalos);

  const petalCanvas=document.createElement('canvas');
  petalCanvas.width=petalCanvas.height=64;
  const ctx=petalCanvas.getContext('2d');
  const gradient=ctx.createLinearGradient(5,10,48,54);
  gradient.addColorStop(0,'#fff3f6');gradient.addColorStop(.55,'#f5b3e4');gradient.addColorStop(1,'#ac599d');
  ctx.fillStyle=gradient;
  ctx.beginPath();ctx.moveTo(13,35);ctx.bezierCurveTo(7,11,46,3,48,17);
  ctx.bezierCurveTo(47,23,52,25,47,35);ctx.bezierCurveTo(38,52,22,49,13,35);ctx.fill();
  const petal=new CanvasTexture(petalCanvas);
  // Draw each particle family once. All drift, flutter and steam motion runs on the GPU.
  function cloud(count,map,steam){
    const geometry=new BufferGeometry();
    geometry.setAttribute('position',new Float32BufferAttribute(new Float32Array(count*3),3));
    geometry.setAttribute('seed',new Float32BufferAttribute(Array.from({length:count},(_,i)=>i),1));
    const material=new ShaderMaterial({
      transparent:true,depthWrite:false,
      uniforms:{map:{value:map},clock:{value:0},pixels:{value:1},night:{value:1}},
      vertexShader:`
        attribute float seed;
        uniform float clock,pixels,night;
        varying float opacity,angle;
        varying vec3 tint;
        void main(){
          float j=seed;
          vec3 p;
          float scale;
          ${steam?`
            float k=mod(clock*.73+j*.31,2.9),u=k/2.9;
            p=vec3(-4.364+u*.20+.066*sin(k*4.+j),3.91+k*.32,-4.465+.096*sin(k*2.1+j));
            scale=.13+u*.39;angle=0.;opacity=min(1.,9.*u)*pow(1.-u,1.35)*.23;
            tint=vec3(1.,.73,.93);`:`
            float phase=mod(clock+j*1.173,13.)/13.;
            float breeze=exp(-pow(abs((mod(clock,16.)-3.5)/1.64),2.));
            p=vec3(5.4+1.15*sin(j*4.4)-10.8*pow(phase,.82)-breeze*.45,
                   5.20-4.88*phase+.45*cos(j*3.7)+.15*sin(clock*2.+j),
                   -.83+1.28*cos(j*1.211)+1.8*phase+.28*sin(clock*1.8+j*3.));
            scale=.125+.035*pow(abs(sin(j*1.1)),2.);
            angle=sin(clock*1.3+j)*1.7+j;
            opacity=min(1.,min(phase*11.,(1.-phase)*9.))*(.73+.20*night);
            tint=mod(j,3.)<.5?vec3(.76,.55,1.):vec3(1.,.69,.80);`}
          vec4 view=modelViewMatrix*vec4(p,1.);
          gl_Position=projectionMatrix*view;
          gl_PointSize=clamp(pixels*.5*projectionMatrix[1][1]*scale/max(.14,-view.z),1.,110.);
        }`,
      fragmentShader:`
        uniform sampler2D map;
        varying float opacity,angle;
        varying vec3 tint;
        void main(){
          vec2 q=gl_PointCoord-.5;
          vec2 uv=mat2(cos(angle),-sin(angle),sin(angle),cos(angle))*q+.5;
          if(min(uv.x,uv.y)<0.||max(uv.x,uv.y)>1.)discard;
          vec4 ink=texture2D(map,uv);
          gl_FragColor=vec4(ink.rgb*tint,ink.a*opacity);
          #include <colorspace_fragment>
        }`
    });
    const points=new Points(geometry,material);
    points.frustumCulled=false;scene.add(points);
    return points;
  }
  const petals=cloud(54,petal,false);
  const landingPetal=new Sprite(new SpriteMaterial({map:petal,color:0xffcae8,transparent:true,depthWrite:false}));
  landingPetal.scale.set(.16,.105,1);
  scene.add(landingPetal);
  // A warm moth threads the garden lanterns at dusk and circles the cake stand in daylight.
  const moth=new Mesh(new PlaneGeometry(.18,.115),new MeshBasicMaterial({map:petal, color:0xffe4af,
    transparent:true,depthWrite:false,side:2,toneMapped:false}));
  scene.add(moth);
  const steam=cloud(9,halo,true);
  return {
    fit(aspect){sky.material.uniforms.aspect.value=aspect;},
    update(time,night,still,tier,camera,pixels,trolleyX,millTime) {
      sky.material.uniforms.night.value=night;
      glowMaterial.uniforms.night.value=night;
      glowMaterial.uniforms.clock.value=millTime;
      glowMaterial.uniforms.trolleyX.value=trolleyX;
      for(const points of [petals,steam]){
        points.visible=!still;
        const u=points.material.uniforms;
        u.clock.value=points===steam?millTime:time;u.night.value=night;u.pixels.value=pixels;
      }
      petals.geometry.setDrawRange(0,tier===2?17:54);
      steam.geometry.setDrawRange(0,tier===2?4:9);
      const beat=time%16;
      const u=Math.min(1,Math.max(0,(beat-2)/5.62));
      const drift=Math.sin(u*Math.PI);
      landingPetal.visible=!still&&beat>2&&beat<11.2;
      landingPetal.position.set(5.6-4.91*u-.32*drift,
        5.20-5.02*u+.49*drift, -.94+3.68*u+.46*drift);
      landingPetal.material.rotation=Math.min(beat,7.62)*1.68;
      landingPetal.material.opacity=Math.min(1,(beat-2)*2.2,(11.2-beat)*.6);
      moth.visible=!still;
      moth.position.set(-6.74+.59*Math.sin(time*1.1),2.60+.28*Math.sin(time*1.7),.07+.55*Math.cos(time*.83));
      moth.quaternion.copy(camera.quaternion);
      moth.rotateZ(.78*Math.sin(time*2.1));
      moth.scale.x=.22+.72*Math.abs(Math.sin(time*38));
    }
  };
}
