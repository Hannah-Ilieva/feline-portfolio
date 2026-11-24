import { Reflector, PlaneGeometry, Points, PointsMaterial, BufferGeometry, Float32BufferAttribute } from './vendor/three.js';

// One planar reflection serves the whole canal. Fine wave normals, not moving meshes,
// break the reflections. The mill race uses a single draw for all the falling droplets.
export function millWater(surface, wheelSite, scene, camera) {
  const shader={
    ...Reflector.ReflectorShader,
    uniforms:{...Reflector.ReflectorShader.uniforms,clock:{value:0},night:{value:1}},
    vertexShader:`
      uniform mat4 textureMatrix;
      varying vec4 projection;
      varying vec3 pos;
      void main(){
        pos=(modelMatrix*vec4(position,1.)).xyz;
        projection=textureMatrix*vec4(position,1.);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      uniform sampler2D tDiffuse;
      uniform float clock,night;
      varying vec4 projection;
      varying vec3 pos;
      void main(){
        vec2 p=pos.xz;
        float a=sin(p.x*2.1+p.y*3.7+clock*1.15+.85*sin(p.x*1.8-clock*.28));
        float b=sin(p.y*6.7-p.x*1.13-clock*1.36+.64*sin(p.y*2.+clock*.54));
        float flow=length(p-vec2(7.44,3.42));
        float wake=cos(flow*16.-clock*5.)*exp(-1.2*flow);
        vec2 wave=vec2(a+.28*b,b+.32*a);
        float nearFactor=1.-smoothstep(22.,58.,distance(cameraPosition,pos));
        vec2 uv=projection.xy/projection.w+nearFactor*(wave*.0019+wake*.0029);
        vec3 reflection=texture2D(tDiffuse,clamp(uv,.001,.999)).rgb;
        vec3 body=mix(vec3(.235,.18,.369),vec3(.073,.050,.136),night);
        float fresnel=pow(1.-clamp(normalize(cameraPosition-pos).y,0.,1.),2.);
        vec3 col=mix(body,reflection,.45+.47*fresnel);
        float ripple=smoothstep(1.04,1.39,a+.44*b)*.13;
        float glitter=ripple*(.25+.75*pow(max(0.,cos(p.x*1.7+.32*p.y)),8.));
        col+=nearFactor*(glitter*mix(vec3(.77,.49,.61),vec3(.53,.36,.64),night)+max(0.,wake)*.10);
        gl_FragColor=vec4(col,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  };
  surface.geometry.computeBoundingBox();
  const box=surface.geometry.boundingBox;
  const mirror=new Reflector(new PlaneGeometry(box.max.x-box.min.x,box.max.z-box.min.z),
    {textureWidth:680,textureHeight:680,multisample:0,clipBias:.002,shader});
  mirror.position.set((box.max.x+box.min.x)/2,box.max.y+.004,(box.max.z+box.min.z)/2);
  mirror.rotation.x=-Math.PI/2;scene.add(mirror);surface.visible=false;
  const splash=new BufferGeometry(), count=108;
  splash.setAttribute('position',new Float32BufferAttribute(new Float32Array(count*3),3));
  splash.setAttribute('seed',new Float32BufferAttribute(Array.from({length:count},(_,i)=>i),1));
  const flowTime={value:0};
  const sprayMat=new PointsMaterial({size:.035,color:0xe2cbe8,transparent:true,opacity:.62,depthWrite:false});
  sprayMat.onBeforeCompile=shader=>{
    shader.uniforms.flowTime=flowTime;
    shader.vertexShader='attribute float seed; uniform float flowTime;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>',`
        float phase=fract(seed*.61803399+flowTime*.78);
        float width=(mod(seed,13.)/12.-.5)*.61;
        vec3 transformed=vec3(7.12+width+.025*sin(seed+phase*5.),.81-3.41*phase*phase,-.20+1.90*phase);
      `);
  };
  const spray=new Points(splash,sprayMat);
  spray.matrixAutoUpdate=false;spray.matrix.copy(wheelSite.matrixWorld);
  spray.frustumCulled=false;scene.add(spray);
  const render=mirror.onBeforeRender;
  let frame=0, immediate=true, visibleWater=true, stride=3;
  mirror.onBeforeRender=function(renderer,scene,eye,...rest){
    if(eye!==camera)return;
    if(immediate||frame++%(visibleWater?stride:26)===0)render.call(this,renderer,scene,eye,...rest);
  };
  return {
    update(time,night,refresh,wide){
      immediate=refresh;visibleWater=wide;
      mirror.material.uniforms.clock.value=time;mirror.material.uniforms.night.value=night;
      flowTime.value=time;
    },
    detail(tier){
      stride=[3,4,6][tier];
      const size=[680,416,256][tier];mirror.getRenderTarget().setSize(size,size);
      splash.setDrawRange(0,tier===2?54:count);
    }
  };
}
