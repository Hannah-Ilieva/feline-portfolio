import { WebGLRenderer, Scene, PerspectiveCamera, OrthographicCamera, Color, DirectionalLight, HemisphereLight,
  PointLight, Vector2, Vector3, PMREMGenerator,
  RoomEnvironment, OrbitControls, GLTFLoader, DRACOLoader, AnimationMixer, Raycaster, PCFShadowMap,
  ACESFilmicToneMapping, MathUtils } from './vendor/three.js';
import { addAtmosphere } from './atmosphere.js';
import { millWater } from './millwater.js';
import { makeRain } from './rain.js';
import { sections } from './sections.js';
import { panelContent } from './panel.js';
import { gate } from './gate.js';
import { storedTheme, saveTheme } from './render.js';

const canvas = document.querySelector('#world');
const status = document.querySelector('#status');
const button = id => document.getElementById(id);
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const xyz = (x,y,z) => new Vector3(x,y,z);
const views = [
  {target:xyz(-3.36,1.54,1.40), offset:xyz(4.1,11.2,28.6), width:30.6, height:19.7, title:'Overview'},
  {target:xyz(-1.01,3.33,-.53), offset:xyz(-3.08,1.13,7.8), width:4.48, height:3.36,
    title:'Sable on the catwalk', pin:xyz(-1.32,3.93,-.22)},
  {target:xyz(1.51,3.24,-.68), offset:xyz(.56,1.00,7.6), width:3.98, height:2.96,
    title:'Marmalade’s window', pin:xyz(1.75,3.62,-.48)},
  {target:xyz(-1.18,.96,.74), offset:xyz(.82,.99,6.4), width:3.68, height:2.90,
    title:'Pip by the linen', pin:xyz(-.91,1.46,.70)},
  {target:xyz(-7.43,2.71,-.12), offset:xyz(.31,.96,7.7), width:3.72, height:3.39,
    title:'Miette’s patisserie', pin:xyz(-8.73,2.17,.34)},
  {target:xyz(1.67,1.77,-1.48), offset:xyz(.05,.44,8.7), width:3.52, height:2.47,
    title:'Sugar’s tea table', pin:xyz(2.95,1.34,-.66)},
  {target:xyz(-11.16,2.19,1.08), offset:xyz(.89,1.73,10.75), width:4.78, height:5.16,
    title:'Pastry school', pin:xyz(-11.16,3.62,2.06)},
  {target:xyz(-4.46,1.99,-.36), offset:xyz(.25,.73,7.8), width:3.20, height:2.65,
    title:'Biscuit’s bakehouse',pin:xyz(-4.83,1.18,.65)},
  {target:xyz(-4.35,1.66,-.57), offset:xyz(-.72,1.29,7), width:3.82, height:3.10,
    title:'Biscuit at the prep bench'},
  {target:xyz(2.12,1.74,-1.45), offset:xyz(.31,.61,7.8), width:3.81, height:2.87,
    title:'Sugar in the tea room'},
  {target:xyz(-3.08,2.32,1.36), offset:xyz(8.8,4.9,23.4), width:29.8, height:18.6,
    title:'The mill quay'},
  {target:xyz(5.20,1.32,3.22), offset:xyz(-1.04,1.46,8.9), width:3.6,height:3.35,title:'Choux’s blossom salon', pin:xyz(5.20,2.05,3.30)},
  {target:xyz(-7.64,.71,5.90), offset:xyz(.44,1.0,8.2), width:3.30,height:2.63,title:'Praline’s delivery trolley'},
  {target:xyz(-3.82,7.46,-1.54), offset:xyz(.72,.86,9.7), width:4.4,height:5.66,title:'The moon-brioche clock'},
  {target:xyz(-11.70,1.53,1.71), offset:xyz(.54,.53,6.9),width:2.94,height:2.32,title:'Madeleine’s recipe journal'},
  {target:xyz(-4.36,-1.51,7.78), offset:xyz(-2.43,1.68,7.18),width:6.65,height:5.20,title:'At the boat landing'},
  {target:xyz(6.85,-.31,3.10), offset:xyz(2.9,1.21,7.7),width:5.35,height:4.95,title:'Beside the waterwheel'},
  {target:xyz(-5.4,2.31,.46), offset:xyz(4.8,-.32,7.34),width:6.8,height:5.68,title:'Crossing the pastry bridge'},
  {target:xyz(-3.91,3.84,-2.31), offset:xyz(.91,-.63,7.54),width:5.48,height:4.90,title:'Below the oven stair'}
];
const arrival=10;
const walkStops=new Map([['landing',15],['waterwheel',16],['bridge',17],['oven-stair',18]]);
const walk=[...walkStops.values()];
const cameraRoutes=new Map([...walkStops,['delivery',12]]);
const portraitArrival={target:xyz(-4.68,2.22,2.81), offset:xyz(-4.35,5.20,22.2), width:8.7, height:16.0, title:'The mill quay'};
const day = {bg:'#d6b5df', upper:'#ffebf8', lower:'#d4bce5', sun:'#ffe9d9', rim:'#e8d5ff'};
const dusk = {bg:'#4b3469', upper:'#efcef9', lower:'#8f70a8', sun:'#ffd1b4', rim:'#bbbdff'};
const objectViews=new Map([['Sable_Rig',1],['Marmalade_Rig',2],['Pip_Rig',3],['Miette_Rig',4],['Biscuit_Rig',8],['Sugar_Rig',9],['Choux_Rig',11],['Praline_Rig',12],['Porcelain_kitten',13],['Moonclock_Minutes',13],['Madeleine_Rig',14],['Mill_Paddlewheel',16],['Quay_skiff',15]]);
const daylight = {}, moonlight = {};
for (const key of Object.keys(day)) {
  daylight[key] = new Color(day[key]);
  moonlight[key] = new Color(dusk[key]);
}

async function openWorld() {
  const renderer = new WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'high-performance'});
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.00;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.needsUpdate=true;
  renderer.shadowMap.type = PCFShadowMap;
  const scene = new Scene();
  scene.background = moonlight.bg.clone();
  const camera = new OrthographicCamera(-6,6,4,-4,.2,85);
  // Orthographic orbit coordinates keep pinch, keyboard zoom and authored frame heights
  // consistent. The visible camera uses true perspective for foreground parallax.
  const lens=new PerspectiveCamera(34,1,.14,100);
  const panOffset=new Vector3();
  let dirty=true;
  const controls = new OrbitControls(camera,canvas);
  controls.enablePan=true;
  controls.enableDamping=!reduced.matches;
  controls.dampingFactor=.15;
  controls.minPolarAngle=.35;
  controls.minAzimuthAngle=-Math.PI*.32;
  controls.maxAzimuthAngle=Math.PI*.32;
  controls.maxPolarAngle=Math.PI*.483;
  controls.minZoom=.7;
  controls.maxZoom=3.1;
  controls.rotateSpeed=.72;
  controls.zoomSpeed=.81;
  const pmrem = new PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  const env = pmrem.fromScene(room,.065);
  scene.environment=env.texture;
  room.dispose();
  pmrem.dispose();
  const sky = new HemisphereLight(0xffffff,0xab9280,1.55);
  const sun = new DirectionalLight(0xffe3bf,3.0);
  sun.position.set(-6,9,4);
  sun.castShadow=true;
  Object.assign(sun.shadow.camera,{left:-14,right:13,top:12,bottom:-12,near:.2,far:29});
  sun.shadow.mapSize.set(2048,2048);
  sun.shadow.bias=-.00032;
  sun.shadow.normalBias=.008;
  sun.shadow.radius=3.2;
  const edge = new DirectionalLight(0xffffff,1.45);
  edge.position.set(3,7,-4);
  const interior = new PointLight(0xffb578,1,6,2);
  interior.position.set(1.59,3.46,-.63);
  const sconce = new PointLight(0xffb46d,1,5,2);
  sconce.position.set(3.36,3.45,-.61);
  const patisserie = new PointLight(0xffbd93,.4,7.0,2);
  patisserie.position.set(-7.55,3.07,-1.41);
  const cakeFill = new PointLight(0xffcaa9,.4,4.5,2);
  cakeFill.position.set(-8.18,3.95,1.22);
  const gardenLight = new PointLight(0xffbbdb,.2,7.0,2);
  gardenLight.position.set(5.44,4.23,-.34);
  const fountainLight = new PointLight(0xd8afff,.2,5.0,2);
  fountainLight.position.set(1.48,.76,2.08);
  const kitchen = new PointLight(0xffc7a6,1,6.0,2);
  kitchen.position.set(-4.72,2.68,.67);
  const teaRoom = new PointLight(0xffcdb4,1.2,4.7,2);
  teaRoom.position.set(2.67,2.23,-.44);
  const schoolLamp=new PointLight(0xffc796,1,5,2);
  schoolLamp.position.set(-11.43,2.70,1.32);
  const backFill = new DirectionalLight(0xffdcf3,.61);
  backFill.position.set(-2,7,-9);
  scene.add(sky,sun,edge,interior,sconce,patisserie,cakeFill,gardenLight,fountainLight,kitchen,teaRoom,schoolLamp,backFill);
  const decoder=new DRACOLoader().setDecoderPath({
    js:new URL('./vendor/draco/draco_wasm_wrapper.js',import.meta.url).href,
    wasm:new URL('./vendor/draco/draco_decoder.wasm',import.meta.url).href
  });
  decoder.setWorkerLimit(2);
  const asset=await new GLTFLoader().setDRACOLoader(decoder)
    .loadAsync(new URL('../Feline.glb',import.meta.url).href,
      e=>{if(e.lengthComputable)gate.progress(.9*e.loaded/e.total);}).finally(()=>decoder.dispose());
  gate.progress(.93);
  const world = asset.scene;
  scene.add(world);
  const mats = new Map();
  world.traverse(o=>{
    if (!o.isMesh) return;
    o.receiveShadow=true;
    o.castShadow=o.material?.name!=='lamp';
    if(o.isSkinnedMesh){
      o.computeBoundingSphere();
      o.boundingSphere.radius+=.6;
    }
    for(const m of Array.isArray(o.material)?o.material:[o.material]) mats.set(m.name,m);
  });
  world.updateMatrixWorld(true);
  for(const [name,indices,practical] of [['Upper_mill',[7,8,13],kitchen],['School_quay',[6,14],schoolLamp]]){
    const room=world.getObjectByName(name);
    for(const i of indices){
      const view=views[i], length=view.offset.length();
      view.target.applyMatrix4(room.matrixWorld);
      view.pin?.applyMatrix4(room.matrixWorld);
      view.offset.transformDirection(room.matrixWorld).multiplyScalar(length);
    }
    practical.position.applyMatrix4(room.matrixWorld);
  }
  const trolley=world.getObjectByName('Serving_trolley');
  const trolleyFocus=xyz(0,0,0), travelDelta=xyz(0,0,0);
  function trolleyPosition(){
    return trolley.localToWorld(trolleyFocus.set(-.30,1.05,-.03));
  }
  const rain = makeRain(world.getObjectByName('Rain_pool'),scene,lens);
  const canal=millWater(world.getObjectByName('Mill_water'),world.getObjectByName('Mill_wheel_site'),scene,lens);
  const atmosphere = addAtmosphere(scene,world);
  const mixer = new AnimationMixer(world);
  const period=16, batchPeriod=24;
  const actions=asset.animations.map(clip=>({
    action:mixer.clipAction(clip).play(), stand:clip.name==='Patisserie_Turntable',
    mill:['Moonclock_Minutes','Moonkitten_Cradle','School_Balloon_Whisk','Mill_Paddlewheel','Skiff_At_Mooring'].includes(clip.name),
    delivery:['West_awning_Service','East_awning_Service','Macaron_Service','Promenade_Delivery','Salon_Service','Praline_Bakery','Choux_Bakery'].includes(clip.name),
    batch:clip.duration>20
  }));
  let batchTime=.05, serviceTime=.05, standTime=.05, standAdvance=0;
  let time=.05, millTime=.05, night=1, targetNight=1, active=0, transition=null, tier=0;
  let playing=!reduced.matches, previous=0, frames=0, frameCost=0, elapsed=0;
  let lastReplay=-Infinity;
  const viewButtons=[...document.querySelectorAll('[data-view]')];
  const sectionButtons=[...document.querySelectorAll('[data-section]')];
  const panel=button('section-panel');
  const panelTitle=button('section-title');
  const panelAction=button('section-action');
  const picker=button('cat-picker');
  const compact=matchMedia('(max-width: 720px) and (orientation: portrait)');
  let activeSection=null, panelAmount=0, liveHeight=8;
  const heading=button('location');
  const markerLayer=button('markers');
  const markers=[...markerLayer.querySelectorAll('button')];
  const projected=new Vector3();
  const wide=matchMedia('(min-width: 640px) and (min-height: 440px)');

  function positionMarkers() {
    markerLayer.hidden=active!==0||!!transition||!wide.matches;
    if(markerLayer.hidden) return;
    const width=canvas.clientWidth,height=canvas.clientHeight;
    const front=camera.position.z>controls.target.z+3;
    const placed=[];
    markers.forEach(marker=>{
      projected.copy(views[sections[marker.dataset.marker].view].pin).project(lens);
      const x=(projected.x*.5+.5)*width,y=(.5-.5*projected.y)*height;
      const clear=placed.every(([px,py])=>Math.abs(x-px)>98||Math.abs(y-py)>44);
      marker.hidden=!front||!clear||x<53||x>width-53||y<118||y>height-43||Math.abs(projected.z)>1;
      if(!marker.hidden) {
        marker.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`;
        placed.push([x,y]);
      }
    });
  }

  function spherical(offset) {
    const radius=offset.length();
    return { radius, azimuth:Math.atan2(offset.x,offset.z),
      polar:Math.acos(MathUtils.clamp(offset.y/Math.max(radius,.001),-1,1)) };
  }

  function shot(index) {
    return index===arrival && compact.matches?portraitArrival:views[index];
  }
  function fit(index) {
    const v=shot(index);
    const aspect=canvas.clientWidth/Math.max(1,canvas.clientHeight);
    const margin=aspect<.8 ? 1.035 : 1;
    // The school shot includes the full width of the classroom beside its panel.
    const usableWidth=activeSection==='education' && index===sections.education.view && !compact.matches ? .60 : 1;
    return Math.max(v.height,v.width*margin/(aspect*usableWidth));
  }
  function frame(height) {
    const aspect=canvas.clientWidth/Math.max(1,canvas.clientHeight);
    liveHeight=height;dirty=true;
    const x=compact.matches?0:height*aspect*.168*panelAmount;
    const y=compact.matches?-height*.15*panelAmount:0;
    camera.left=-height*aspect/2+x; camera.right=height*aspect/2+x;
    camera.top=height/2+y; camera.bottom=-height/2+y;
    camera.updateProjectionMatrix();
  }
  function syncLens(){
    const width=canvas.clientWidth,height=canvas.clientHeight;
    const aspect=width/Math.max(height,1);
    lens.position.copy(camera.position);
    lens.quaternion.copy(camera.quaternion);
    const radius=camera.position.distanceTo(controls.target);
    // Keep the lens outside the upper rooms when inspecting them from an oblique angle.
    let clearance=0;
    if(lens.position.z<4.4 && lens.position.y<7.5){
      panOffset.copy(camera.position).sub(controls.target).normalize();
      clearance=Math.min((4.4-lens.position.z)/Math.max(.01,panOffset.z),
                         (7.5-lens.position.y)/Math.max(.01,panOffset.y));
      lens.position.addScaledVector(panOffset,clearance);
    }
    lens.fov=MathUtils.radToDeg(2*Math.atan(liveHeight/(2*camera.zoom*(radius+clearance))));
    lens.aspect=aspect;
    const x=compact.matches?0:width*.168*panelAmount;
    const y=compact.matches?height*.15*panelAmount:0;
    lens.setViewOffset(width,height,x,y,width,height);
    lens.updateMatrixWorld();
  }
  function selectView(index, instant=false) {
    active=index; dirty=true;
    controls.maxPolarAngle=walk.includes(index)?Math.PI*.540:Math.PI*.483;
    const nextStop=walk[(walk.indexOf(index)+1)%walk.length];
    button('walk').title='Next stop · '+views[nextStop].title;
    button('walk').setAttribute('aria-label',button('walk').title);
    if(index===12)views[12].target.copy(trolleyPosition());
    const view=shot(index), dest=view.target.clone().add(view.offset);
    const h=fit(index);
    // Fold the current wheel zoom into the frustum so returning home stays smooth.
    const startHeight=(camera.top-camera.bottom)/camera.zoom;
    camera.zoom=1;
    frame(startHeight);
    const from=spherical(camera.position.clone().sub(controls.target)), to=spherical(view.offset);
    const angle=to.azimuth-from.azimuth;
    transition={start:performance.now(), target:controls.target.clone(), from, to,
      azimuthDelta:Math.atan2(Math.sin(angle),Math.cos(angle)),height:startHeight,endHeight:h,endTarget:view.target};
    heading.hidden=index===0;
    heading.textContent=view.title;
    button('overview').setAttribute('aria-pressed',String(index===0));
    viewButtons.forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.view)===index)));
    if(instant||reduced.matches) {
      controls.target.copy(view.target); camera.position.copy(dest); frame(h);
      transition=null; controls.update();
    }
  }
  function sectionURL(key) {
    const url=new URL(location.href);
    url.hash=key||'';
    if(url.href!==location.href) history.pushState(null,'',url);
  }
  function showSection(key, write=true, focus=false) {
    if(write) sectionURL(key);
    activeSection=key;
    panel.hidden=!key;
    if (reduced.matches) panelAmount=Number(!!key);
    sectionButtons.forEach(b=>{
      const selected=b.dataset.section===key;
      b.setAttribute('aria-pressed',String(selected));
      b.setAttribute('aria-expanded',String(selected));
    });
    if(!key) return;
    const section=sections[key];
    button('section-place').textContent=section.place;
    panelTitle.textContent=section.label;
    button('section-intro').textContent=section.intro;
    // Only the portfolio content; the little scene notes from sections.js are no longer shown.
    button('section-notes').replaceChildren(panelContent(key,{night:!!targetNight}));
    panelAction.hidden=!section.action;
    panelAction.textContent=section.action||'';
    panel.scrollTop=0;
    picker.open=false;
    selectView(section.view);
    if(focus) panelTitle.focus({preventScroll:true});
  }
  function visitView(index,write=true) {
    picker.open=false;
    showSection(null,false);
    if(write){
      const stop=[...cameraRoutes].find(([,view])=>view===index);
      sectionURL(stop?.[0]);
    }
    selectView(index);
  }
  function overview() {
    picker.open=false;
    showSection(null);
    selectView(0);
  }
  function fromURL() {
    const key=location.hash.slice(1);
    if(Object.hasOwn(sections,key)) showSection(key,false);
    else if(cameraRoutes.has(key))visitView(cameraRoutes.get(key),false);
    else if(activeSection||walk.includes(active)||active===12){showSection(null,false);selectView(arrival);}
  }
  function closePanel() {
    const focus=sectionButtons.find(b=>b.dataset.section===activeSection);
    showSection(null);
    frame(liveHeight);
    focus?.focus({preventScroll:true});
  }
  function resize() {
    atmosphere.fit(canvas.clientWidth/Math.max(1,canvas.clientHeight));
    renderer.setPixelRatio(Math.min(devicePixelRatio,tier===2?1:1.75));
    renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);
    if(transition) transition.endHeight=fit(active);
    else frame(fit(active));
  }
  function setNight(goNight) {
    targetNight=Number(goNight);dirty=true;
    document.body.classList.toggle('night',goNight);
    document.documentElement.dataset.theme=goNight?'night':'day';
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content',goNight?'#170e20':'#fbf3f9');
    saveTheme(goNight?'night':'day');
    button('mode').textContent=goNight?'Night':'Daylight';
    button('light-icon').textContent=goNight?'☾':'☼';
    button('light').setAttribute('aria-label',goNight?'Switch to daylight':'Switch to night lighting');
    if(reduced.matches) night=targetNight;
  }
  const landscapeDusk=new Color();
  function lighting() {
    const tint=(out,key)=>out.copy(daylight[key]).lerp(moonlight[key],night);
    tint(scene.background,'bg'); tint(sky.color,'upper'); tint(sky.groundColor,'lower');
    tint(sun.color,'sun'); tint(edge.color,'rim');
    sky.intensity=.84-.65*night;
    sun.intensity=1.86-1.40*night;
    edge.intensity=.87+.15*night;
    interior.intensity=.23+1.22*night;
    sconce.intensity=.16+3.85*night;
    const lit=(start)=>MathUtils.smoothstep(night,start,1);
    patisserie.intensity=.85+2.25*lit(.12);
    cakeFill.intensity=1.05+3.15*lit(.24);
    gardenLight.intensity=.64+3.0*lit(.35);
    fountainLight.intensity=.2+1.32*lit(.51);
    kitchen.intensity=.63+1.75*lit(.27);
    schoolLamp.intensity=.32+3.32*lit(.26);
    teaRoom.intensity=.50+1.48*lit(.30);
    backFill.intensity=.72-.48*night;
    scene.environmentIntensity=.38-.23*night;

    for(const [name,dayColour,nightColour] of [
      ['heath',0xb29dc0,0x695879],['hills',0xc3aecb,0x9988ad],['hedge',0x8a779d,0x524165],
      ['grove',0xa49bb5,0x685778],['orchard',0xe8bbd8,0x897297]
    ]){
      const material=mats.get(name);
      if(material)material.color.setHex(dayColour).lerp(landscapeDusk.setHex(nightColour),night);
    }
    mats.get('window').emissiveIntensity=.16+.60*night;
    mats.get('roseglass').emissiveIntensity=.23+.60*night;
    mats.get('lamp').emissiveIntensity=.55+2.35*night;
  }
  function syncPlay() {
    button('play').textContent=playing?'Ⅱ':'▷';
    button('play').setAttribute('aria-label',playing?'Pause animation':'Resume animation');
    button('play').title=button('play').getAttribute('aria-label');
  }
  function replay() {
    if(performance.now()-lastReplay<3600 || (playing && time%period>=1.45 && time%period<8)) return;
    lastReplay=performance.now();
    time=1.45;
    playing=true; syncPlay();
  }
  button('light').onclick=()=>setNight(!targetNight);
  button('play').onclick=()=>{playing=!playing;dirty=true;if(!playing)standAdvance=0;syncPlay();};
  button('replay').onclick=replay;
  viewButtons.forEach(b=>b.onclick=()=>visitView(Number(b.dataset.view)));
  sectionButtons.forEach(b=>b.onclick=()=>showSection(b.dataset.section,true,true));
  markers.forEach(b=>b.onclick=()=>showSection(b.dataset.marker,true,true));
  button('overview').onclick=overview;
  button('walk').onclick=()=>visitView(walk[(walk.indexOf(active)+1)%walk.length]);
  button('home').onclick=()=>{showSection(null);selectView(arrival);};
  button('close-section').onclick=closePanel;
  let bellAudio, lastBell=-Infinity;
  function freshBatch() {
    if(performance.now()-lastBell<900)return;
    lastBell=performance.now();
    batchTime=.75;
    if(serviceTime<5)serviceTime=batchTime;
    playing=true; syncPlay();
    // Only a visitor ringing the bell produces sound. The automatic bakery cycle is silent.
    if(!window.AudioContext)return;
    try {
      bellAudio??=new AudioContext();
      bellAudio.resume().then(()=>{
        const strike=bellAudio.currentTime+.27;
        for(const [pitch,volume,decay] of [[1175,.043,.66],[2823,.016,.38],[3892,.008,.19]]){
          const tone=bellAudio.createOscillator(), envelope=bellAudio.createGain();
          tone.frequency.value=pitch;
          envelope.gain.setValueAtTime(.0001,strike);
          envelope.gain.exponentialRampToValueAtTime(volume,strike+.008);
          envelope.gain.exponentialRampToValueAtTime(.0001,strike+decay);
          tone.connect(envelope).connect(bellAudio.destination);
          tone.onended=()=>{tone.disconnect();envelope.disconnect();};
          tone.start(strike);tone.stop(strike+decay);
        }
      }).catch(()=>{});
    } catch { /* The visual response also works with audio unavailable. */ }
  }
  function turnStand() {
    if(reduced.matches){standTime+=8;dirty=true;return;}
    standAdvance=8;
  }
  panelAction.onclick=()=>{if(activeSection==='experience')freshBatch();else if(activeSection==='projects')turnStand();};
  window.addEventListener('hashchange',fromURL);
  document.addEventListener('keydown',event=>{
    if(event.key==='Escape') {
      if(picker.open){picker.open=false;picker.querySelector('summary').focus();}
      else if(activeSection)closePanel();
    }
  });
  document.addEventListener('pointerdown',event=>{
    if(picker.open&&!picker.contains(event.target))picker.open=false;
  });
  controls.addEventListener('change',()=>{dirty=true;});
  controls.addEventListener('start',()=>{transition=null;});
  const ray=new Raycaster(), hit=new Vector2();
  let down;
  canvas.addEventListener('pointerdown',e=>{down={x:e.clientX,y:e.clientY};});
  canvas.addEventListener('pointerup',e=>{
    if(!down || Math.hypot(e.clientX-down.x,e.clientY-down.y)>5) return;
    const rect=canvas.getBoundingClientRect();
    hit.set((e.clientX-rect.left)/rect.width*2-1,1-(e.clientY-rect.top)/rect.height*2);
    ray.setFromCamera(hit,lens);
    const first=ray.intersectObject(world,true)[0];
    if(!first) return;
    for(let o=first.object;o;o=o.parent) {
      const catView=objectViews.get(o.name);
      if(catView && active!==catView){visitView(catView);break;}
      if(o.name==='Oven_bell'||o.name==='Fresh_batch_tray'){freshBatch();break;}
      if(o.name==='Cake_turntable'){turnStand();break;}
      if(o.name==='Linen'||o.name==='Loose_thread'||o.name==='Pip_Rig'||o.name==='Wind_chime'||o.name==='Garland_breeze'){replay();break;}
    }
  });
  canvas.addEventListener('keydown',e=>{
    if(e.key==='Home') {e.preventDefault();overview();}
    if(e.key==='+'||e.key==='-') {
      camera.zoom=MathUtils.clamp(camera.zoom*(e.key==='+'?1.15:1/1.15),controls.minZoom,controls.maxZoom);
      camera.updateProjectionMatrix();dirty=true;
    }
  });
  reduced.addEventListener('change',e=>{controls.enableDamping=!e.matches;if(e.matches){playing=false;syncPlay();selectView(active,true);}});
  compact.addEventListener('change',()=>{if(active===arrival)selectView(arrival,true);});
  window.addEventListener('resize',resize);
  document.addEventListener('visibilitychange',()=>{previous=0;});
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();status.hidden=false;status.textContent='Graphics paused. Waiting for the display to reconnect…';});
  canvas.addEventListener('webglcontextrestored',()=>location.reload());
  const startNight=storedTheme()!=='day';
  setNight(startNight); if(!reduced.matches){night=targetNight;}
  selectView(arrival,true); resize(); syncPlay(); lighting(); fromURL();
  let draws=0, shadowTime=-Infinity, lastLight=-1;
  function render(now) {
    if(document.hidden) return;
    const delta=previous?(now-previous)/1000:0;
    if(previous && delta<.0155) return;
    previous=now;
    const dt=Math.min(delta,.10);
    if(playing){
      time+=dt;millTime+=dt;batchTime+=dt;standTime+=dt;
      // An order placed in transit waits at the pickup stop for the next batch.
      serviceTime=Math.min(batchPeriod,serviceTime+dt);
      if(serviceTime===batchPeriod && batchTime%batchPeriod<5)serviceTime=batchTime%batchPeriod;
    }
    if(standAdvance>0){
      const step=Math.min(standAdvance,dt*9);
      standTime+=step;standAdvance-=step;
    }
    if(playing || dirty || standAdvance>0){
      for(const {action,stand,batch,delivery,mill} of actions){
        let phase=(mill?millTime:time)%period;
        if(batch)phase=batchTime%batchPeriod;
        if(delivery)phase=serviceTime%batchPeriod;
        if(stand)phase=standTime%batchPeriod;
        action.time=phase+1/24;
      }
      mixer.update(0);
    }
    if(active===12){
      const destination=views[12].target;
      travelDelta.copy(trolleyPosition()).sub(destination);
      destination.copy(trolleyFocus);
      if(!transition){controls.target.add(travelDelta);camera.position.add(travelDelta);}
    }
    const panelGoal=Number(!!activeSection);
    if(panelAmount!==panelGoal) {
      panelAmount=reduced.matches?panelGoal:MathUtils.lerp(panelAmount,panelGoal,Math.min(1,dt*7.4));
      if(Math.abs(panelGoal-panelAmount)<.002)panelAmount=panelGoal;
      if(!transition)frame(liveHeight);
    }
    if(transition) {
      const t=Math.min(1,(now-transition.start)/760), u=t*t*(3-2*t);
      controls.target.lerpVectors(transition.target,transition.endTarget,u);
      const {from,to,azimuthDelta}=transition;
      const azimuth=from.azimuth+azimuthDelta*u, polar=MathUtils.lerp(from.polar,to.polar,u);
      const radius=MathUtils.lerp(from.radius,to.radius,u), span=Math.sin(polar)*radius;
      camera.position.set(span*Math.sin(azimuth),radius*Math.cos(polar),span*Math.cos(azimuth)).add(controls.target);
      frame(MathUtils.lerp(transition.height,transition.endHeight,u));
      if(t===1)transition=null;
    }
    // Keep all freely panned targets within the front-accessible miniature.
    panOffset.copy(controls.target);
    controls.target.x=MathUtils.clamp(controls.target.x,-13.17,6.95);
    controls.target.y=MathUtils.clamp(controls.target.y,-2.65,11.70);
    controls.target.z=MathUtils.clamp(controls.target.z,-6.12,10.21);
    camera.position.sub(panOffset.sub(controls.target));
    controls.update();
    if(!dirty&&!playing&&!transition&&panelAmount===panelGoal&&night===targetNight&&standAdvance===0)return;
    syncLens();
    night=targetNight>night?Math.min(targetNight,night+dt/.95):Math.max(targetNight,night-dt/.95);
    if(night!==lastLight){lighting();lastLight=night;}
    if(now-shadowTime>(tier===2?250:100)){
      renderer.shadowMap.needsUpdate=true;shadowTime=now;
    }
    const wideWater=[0,6,10,12,14,15,16,17].includes(active);
    canal.update(millTime,night,dirty||!playing||!!transition,wideWater);
    rain.update(millTime,night,reduced.matches&&!playing,dirty||!playing||!!transition,wideWater,time);
    atmosphere.update(time,night,reduced.matches&&!playing,tier,lens,canvas.height,trolley.position.x,millTime);
    renderer.render(scene,lens);
    dirty=false;
    positionMarkers();
    draws++;
    if(delta>0 && delta<.6) {frames++; frameCost+=delta; elapsed+=delta;}
    if(elapsed>(tier?6:3)) {
      const average=frameCost/frames;
      const next=average>.028?Math.min(2,tier+1):average<.021?Math.max(0,tier-1):tier;
      if(next!==tier){tier=next;rain.detail(tier);canal.detail(tier);resize();}
      frames=0; frameCost=0; elapsed=0;
    }
  }
  render(performance.now());
  status.hidden=true;
  // Small read-only diagnostics make handoff checks repeatable.
  canvas.dataset.ready='true';
  Object.defineProperty(canvas,'felineStatus',{get:()=>({frames:draws,tier,trolleyX:trolley.position.x,time:time%period,batch:batchTime%batchPeriod,turntable:standTime%batchPeriod,period,night,playing,view:active,section:activeSection,azimuth:controls.getAzimuthalAngle()})});
  renderer.setAnimationLoop(render);
  gate.ready(()=>canvas.focus({preventScroll:true}));
}
openWorld().catch(error=>{
  console.error(error);
  gate.fail();
});
