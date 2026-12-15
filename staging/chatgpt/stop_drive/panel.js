const $=s=>document.getElementById(s), state={k:0,v:0,spin:0,over:false,auto:false,guides:true};
const keys=new Set();
let yaw=-.38,zoom=1,tilt=.45,draw3d,dirty=true,drag=null,notified=0,lastFrame=0,planIndex=0,manual=false;
const controls=['w','a','s','d',' '];
function message(text,duration=2){
  $('notice').textContent=text;$('notice').hidden=false;notified=performance.now()+duration*1000;
}
function toggleFoot(){
  const s=state;
  if(s.walker){s.walker=null}
  else{
    if(s.exit.pick<0||s.auto||abs(s.v)>.05){message('Stop at a clear exit first');return}
    const spot=s.exit.spots[s.exit.pick];
    s.walker={x:spot.x,z:spot.z,a:s.pos.a+(s.exit.pick===3?PI:0),phase:0,walk:0};
    s.v=s.k=0;
  }
  keys.clear();highlight();$('notice').hidden=true;yaw=-.24;tilt=.56;zoom=1;recalc();
}
function recalc(){
  state.exit=exits(state.pos,state.env.boxes,$('tight').checked?1.5:1.9);
  let n=state.exit.pick;
  const walk=state.walker;
  $('foot').setAttribute('aria-pressed',String(!!walk));
  $('foot').disabled=state.auto||abs(state.v)>.05||n<0;
  $('tight').disabled=!!walk;
  $('moveLabel').textContent=walk?'Walk':'Drive';
  $('foot').textContent=walk?'Return to pickup · E':'Test exit on foot · E';
  $('place').textContent=state.env.spec.name+(walk?' · On foot':'');
  if(walk){
    const d=selfGap(walk,state.pos);
    $('door').textContent=d<-.001?'Body overlap':'Clear of truck';
    $('offset').textContent=(abs(d)*100).toFixed(0)+' cm';
    $('desc').textContent=d<-.001?'The exit test skips your own truck. Walk forward to clear its body box.':'W / S walk. A / D turn. Distance is from the player radius to your truck’s body box.';
    $('signal').style.background=d<-.001?'#b33e2a':'#088672';
    dirty=true;return;
  }
  $('door').textContent=['Driver side','Passenger side','In front','Behind','No clear exit'][n<0?4:n];
  $('signal').style.background=n<0?'#bd4432':n>=2?'#d18a00':'#088672';
  $('offset').textContent=$('tight').checked?'1.50 m · trial':'1.90 m · live';
  $('desc').textContent=n<0?'All four ground positions are blocked. The exceptional roof fallback is outside this test.':
   n===0?(state.exit.spots[1].hit?'Only the driver side is open.':'Both side positions are clear. The driver side is checked first.'):
   n===1?'The driver side is blocked by a '+state.exit.spots[0].hit.toLowerCase()+'. The opposite side is clear.':
   'Both side exits are blocked. The next clear point is 3.20 m '+(n===2?'ahead.':'behind.');
  dirty=true;
}
function setAuto(on){
  state.auto=on;
  $('run').setAttribute('aria-pressed',String(on));
  $('run').textContent=on?'Ⅱ   Take over':manual||state.step>0?'▶   Replay route':'▶   Drive route';
}
function reset(){
  const i=+$('scenario').value, parking=i===3;
  $('blk').hidden=parking;
  $('nbText').textContent=parking?'Fill both adjacent spaces':'Park a truck beside me';
  state.env=setup(i,!parking&&$('block').checked,$('neighbor').checked);
  state.pos={...state.env.start};
  state.walker=null;
  state.plan=solve(state.env);
  Object.assign(state,{v:0,k:0,spin:0,step:0,guides:$('guides').checked});
  yaw=-.38;tilt=.45;zoom=1;manual=false;planIndex=0;
  $('place').textContent=state.env.spec.name;
  $('route').textContent=!state.plan.path.length?'Lane closed':state.plan.dx?'Detour · '+abs(state.plan.dx).toFixed(1)+' m '+(state.plan.dx>0?'left':'right'):'Straight approach';
  $('length').textContent=state.plan.distance.toFixed(1)+' m';
  $('notice').hidden=true;
  keys.clear(); highlight();
  setAuto(false); recalc();
}
function go(){
  if(state.auto){setAuto(false);state.v=0;dirty=true;return}
  reset();
  if(!state.plan.path.length){message('No clear approach');return}
  setAuto(true);yaw=-.22;
}
function step(dt){
  let s=state,p=s.pos;
  if(s.auto){
    let {path,distance}=s.plan;
    s.v=min(s.v+3.2*dt,5.0,Math.sqrt(max(.04,6.8*(distance-s.step))));
    s.step=min(distance,s.step+s.v*dt);
    while(planIndex<path.length-1 && (path[planIndex].distance||0)<s.step)planIndex++;
    let pt=path[planIndex];
    s.pos=pt;s.k=pt.k||0;s.spin=s.step/D.car.wheel_radius;
    if(s.step>=distance){
      s.v=s.k=0;setAuto(false);recalc();
      message(s.env.parking?'In the bay · compare exit distances':s.plan.dx?'Next lane reached':'At the pump',2.5);
    }
    dirty=true;
    return;
  }
  let drive=+keys.has('w')-keys.has('s'), steer=+keys.has('a')-keys.has('d');
  if(s.walker){
    const w=s.walker;
    if(!drive&&!steer&&!w.walk)return;
    w.a+=steer*2.28*dt;
    const amount=keys.has(' ')?0:drive*1.8*dt;
    let hit=walkStep(w,s.pos,s.env.boxes,amount);
    if(hit)message(hit,.6);
    w.walk=amount&&!hit?1:0;dirty=true;return;
  }
  if(!drive&&!steer&&s.k===0&&s.v===0)return;
  s.k+=clamp(steer*maxSteer-s.k,-1.35*dt,1.35*dt);
  const f=drive?(drive*s.v<0?8.4:3.7):0;
  if(keys.has(' ')||!drive)s.v-=sign(s.v)*min(abs(s.v),dt*(keys.has(' ')?14:2.1));
  else s.v=clamp(s.v+drive*f*dt,-5,13.8);
  if(s.v!==0){
    const dist=s.v*dt, n=Math.ceil(abs(dist)/.055);
    for(let j=0;j<n;j++){
      let next=advance(p,dist/n,s.k),hit=collision(next,s.env.boxes);
      if(hit){
        s.v=0;message(hit+' · path blocked',.8);break;
      }
      s.pos=p=next;s.spin+=dist/n/D.car.wheel_radius;
    }
  }
  dirty=true;
}
function radar(canvas,large){
 const s=state,p=s.walker||s.pos,W=canvas.clientWidth,H=canvas.clientHeight;
 const dpr=min(devicePixelRatio,2);
 if(canvas.width!==Math.round(W*dpr)||canvas.height!==Math.round(H*dpr)){
   canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);
 }
 const ctx=canvas.getContext('2d');
 const sc=large?min(W/37,H/51)/zoom:min(W/49,H/42);
 const y0=H*(large?.69:.76);
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.fillStyle='#153332';ctx.fillRect(0,0,W,H);
 ctx.save();
 ctx.translate(W*.5,y0);ctx.scale(-sc,-sc);ctx.rotate(p.a);ctx.translate(-p.x,-p.z);
 ctx.fillStyle='#234544';ctx.fillRect(550,5150,500,500);
 ctx.lineWidth=.8/sc;ctx.strokeStyle='#335553';ctx.beginPath();
 for(let x=550;x<=1050;x+=5){ctx.moveTo(x,5150);ctx.lineTo(x,5650)}
 for(let z=5150;z<=5650;z+=5){ctx.moveTo(550,z);ctx.lineTo(1050,z)}
 ctx.stroke();ctx.fillStyle='#7e8f80';
 for(let [x,z,w,d] of D.paint)ctx.fillRect(x-w/2,z-d/2,w,d);
 for(let b of fixed){
   ctx.fillStyle=b.name==='Kerb'?'#8f9f91':b.name==='Pump'?'#f5bc68':b.name==='Store'?'#abb5a7':'#566862';
   ctx.fillRect(b.x-b.w,b.z-b.d,b.w*2,b.d*2);
 }
 function car(t,clr,self){
   ctx.save();ctx.translate(t.x,t.z);ctx.rotate(-t.a);
   ctx.fillStyle=clr;ctx.strokeStyle='#152c2d';ctx.lineWidth=.12;
   ctx.fillRect(-hw,-hl,hw*2,hl*2);ctx.strokeRect(-hw,-hl,hw*2,hl*2);
   ctx.fillStyle='#233c3a';ctx.fillRect(-.8,.77,1.6,.46);ctx.fillRect(-.79,-2.64,1.58,1.68);
   ctx.fillStyle=self?'#fff1ad':'#f1f6df';ctx.fillRect(-.92,2.61,.47,.21);ctx.fillRect(.45,2.61,.47,.21);
   ctx.restore();
 }
 for(let other of s.env.cars)car(other,other.blocked?'#ff7652':'#9fada8',false);
 if(s.guides){
    ctx.strokeStyle='#6cf2d1';ctx.lineWidth=2/sc;ctx.setLineDash([.86,.6]);ctx.beginPath();
    for(let pt of s.plan.path)ctx.lineTo(pt.x,pt.z);
    ctx.stroke();ctx.setLineDash([]);
 }
 car(s.pos,'#ffce5d',true);
 if(s.walker){
   ctx.fillStyle='#6cf2d1';ctx.beginPath();ctx.arc(p.x,p.z,max(.35,3.3/sc),0,2*PI);ctx.fill();
 }
 if(s.guides&&!s.walker) s.exit.spots.forEach((t,i)=>{
   ctx.fillStyle=t.hit?'#ff694d':i===s.exit.pick?'#55ffce':'#ffdc86';
   ctx.beginPath();ctx.arc(t.x,t.z,max(1.7/sc,i===s.exit.pick?.49:.35),0,2*PI);ctx.fill();
 });
 ctx.restore();
 ctx.fillStyle='#c7dbca';ctx.font='bold 10px Consolas, monospace';ctx.textAlign='left';
 ctx.fillText(large?'PLAN VIEW':'APPROACH',12,18);
 ctx.fillRect(12,H-14,5*sc,1);ctx.fillText('5 m',17+5*sc,H-11);
 ctx.textAlign='right';ctx.fillStyle='#ffd574';ctx.fillText('▲  YOU',W-12,H-11);
}
function frame(now){
 const dt=min(.08,(now-lastFrame)/1000);lastFrame=now;
 if(now>notified)$('notice').hidden=true;
 if(!$('about').open)step(dt);
 if(dirty){
   recalc();
   const s=state,p=s.walker||s.pos;
   let target=place(p,0,s.walker?.85:s.over?3:4.25),dist=zoom*(s.walker?(s.over?12:6.7):s.over?32:14.8),pitch=s.over?1.556:tilt;
   let eye=[p.x-dist*cos(pitch)*sin(p.a+yaw),dist*sin(pitch)+.8,p.z-dist*cos(pitch)*cos(p.a+yaw)];
   if(s.over){eye[0]=target.x-.1*sin(p.a);eye[2]=target.z-.1*cos(p.a)}
   if(draw3d) draw3d(s,eye,[target.x,s.over?0:1.1,target.z]);
   else radar($('fallback'),true);
   radar($('radar'),false);
   $('coords').textContent='X '+p.x.toFixed(1)+'   Z '+p.z.toFixed(1);
   $('speed').textContent=Math.round(abs(s.v)*3.6);
   $('bar').firstElementChild.style.width=min(100,abs(s.v)*7.2)+'%';
   $('gear').textContent=s.v===0?'P':s.v>0?'D':'R';
   $('steer').textContent=abs(s.k)<.005?'Straight':(s.k>0?'Left ':'Right ')+Math.round(abs(s.k)*180/PI)+'°';
   if(s.walker){
     $('speed').textContent=s.walker.walk?'6':'0';$('gear').textContent='E';$('steer').textContent='On foot';
   }
   dirty=false;
 }
 requestAnimationFrame(frame);
}
function highlight(){
 for(let el of document.querySelectorAll('[data-key]'))el.classList.toggle('held',keys.has(el.dataset.key));
}
function press(k,down){
 if(down){
   manual=true;
   setAuto(false);keys.add(k);
   if(k===' ')state.v=0;
   dirty=true;
 }else keys.delete(k);
 highlight();
}
function changeView(){
 state.over=!state.over;
 $('changeView').textContent=state.over?'Chase view   C':'Overhead   C';
 zoom=1;dirty=true;
}
const keyMap={arrowup:'w',arrowleft:'a',arrowdown:'s',arrowright:'d'};
function keyEvent(e){
 if($('about').open || e.ctrlKey||e.metaKey||e.altKey)return;
 let k=e.key.toLowerCase();k=keyMap[k]||k;
 if(e.target.tagName==='SELECT'&&e.key.startsWith('Arrow'))return;
 if(controls.includes(k)){e.preventDefault();press(k,e.type==='keydown');return}
 if(e.repeat||e.type==='keyup')return;
 if(k==='e')toggleFoot();
 if(k==='r')reset();
 if(k==='c'&&draw3d)changeView();
}
window.addEventListener('keydown',keyEvent);window.addEventListener('keyup',keyEvent);
window.addEventListener('blur',()=>{keys.clear();highlight();state.v=0;dirty=true});
window.addEventListener('resize',()=>dirty=true);
for(let el of document.querySelectorAll('[data-key]')){
 el.onpointerdown=e=>{e.preventDefault();el.setPointerCapture(e.pointerId);press(el.dataset.key,true)};
 el.onlostpointercapture=()=>press(el.dataset.key,false);
 el.oncontextmenu=e=>e.preventDefault();
}
for(let id of ['view','fallback']){
 let el=$(id);
 el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,tilt]};
 el.onpointermove=e=>{
   if(!drag||state.over)return;
   yaw=drag[2]+(e.clientX-drag[0])*.009;
   tilt=clamp(drag[3]+(e.clientY-drag[1])*.006,.12,1.4);
   dirty=true;
 };
 el.onlostpointercapture=()=>drag=null;
 el.onwheel=e=>{e.preventDefault();zoom=clamp(zoom*Math.exp(e.deltaY*.001),.55,2.6);dirty=true};
}
$('run').onclick=go;$('reset').onclick=reset;$('changeView').onclick=changeView;
$('foot').onclick=toggleFoot;
$('info').onclick=()=>{keys.clear();highlight();$('about').showModal()};
$('close').onclick=()=>$('about').close();
for(let id of ['scenario','neighbor','block'])$(id).onchange=()=>{reset();$(id).blur()};
$('tight').onchange=recalc;
$('guides').onchange=()=>{state.guides=$('guides').checked;dirty=true};
(async()=>{
 const n=checks();
 document.body.dataset.checks=String(n);
 reset();
 try{draw3d=await renderer($('view'))}catch(e){console.error(e);document.body.dataset.failure=e.message}
 if(!draw3d){
   $('view').hidden=true;$('fallback').hidden=false;$('changeView').hidden=true;
 }
 $('engine').textContent=draw3d?'3D / local':'Plan / local';
 $('loading').hidden=true;dirty=true;
 document.body.dataset.ready=draw3d?'3D':'2D';
 requestAnimationFrame(frame);
})().catch(e=>{$('loading').textContent='Check failed · '+e.message;console.error(e)});
