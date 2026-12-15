// Positions are map metres. Forward is local +Z, the driver's side is +X.
const {sin,cos,atan,tan,PI,abs,min,max,hypot,sign}=Math;
const clamp=(v,l,h)=>min(h,max(l,v)), sq=x=>x*x;
const wb=D.car.wheel_base, hw=D.car.body[0]/2, hl=D.car.body[2]/2;
const maxSteer=D.car.max_steer, rad=.35;
const box=(x,z,w,d,y0,y1,name)=>({x,z,w:w/2,d:d/2,y0,y1,name});
const place=(p,x,z)=>({x:p.x+x*cos(p.a)+z*sin(p.a),z:p.z-x*sin(p.a)+z*cos(p.a)});
const pose=(x,z,a=0)=>({x,z,a});
const truckBody=p=>box(p.x,p.z,hw*2,hl*2,.25,1.9,'Pickup');
const fixed=[];
function solids(key,x,z,turn){
  for(const [x0,y0,z0,x1,y1,z1] of D.solids[key]){
    if(y0>2 || y1<.12) continue;
    let title=key==='store'?'Store':y1<.2?'Kerb':y1<1.1?'Bollard':y1<3?'Pump':'Post';
    fixed.push(box(x+turn*(x0+x1)/2,z+turn*(z0+z1)/2,x1-x0,z1-z0,y0,y1,title));
  }
}
for(const [x,z] of D.sites) solids('roof',x,z,1);
solids('store',800,5500,-1);
// Four separating-axis tests. Positive is a separating gap along at least one axis.
function gap(p,b,w=hw,d=hl) {
  let c=cos(p.a),s=sin(p.a),u=p.x-b.x,v=p.z-b.z,C=abs(c),S=abs(s);
  return max(abs(u)-b.w-w*C-d*S,abs(v)-b.d-w*S-d*C,
             abs(u*c-v*s)-w-b.w*C-b.d*S,abs(u*s+v*c)-d-b.w*S-b.d*C);
}
function collision(p,boxes){
  if(p.x<554 || p.x>1046 || p.z<5154 || p.z>5646) return 'Lot edge';
  for(const b of boxes){
    if(abs(p.x-b.x)>b.w+3.2||abs(p.z-b.z)>b.d+3.2)continue;
    if(gap(p,b)<-.00001)return b.name;
  }
  return '';
}
function capsule(p,boxes){
  // Exit query from player.gd, 1.70 m high at y=1.00 on the flat pad.
  for(const b of boxes){
    let x=max(0,abs(p.x-b.x)-b.w),z=max(0,abs(p.z-b.z)-b.d);
    if(x*x+z*z+sq(max(.50-b.y1,b.y0-1.50,0))<sq(rad)-1e-8)return b.name;
  }
  return '';
}
function exits(p,boxes,side=1.9){
  const spots=[[side,0,'Driver'],[-side,0,'Passenger'],[0,3.2,'Front'],[0,-3.2,'Rear']].map(([x,z,name])=>{
    const pt=place(p,x,z);return {...pt,name,hit:capsule(pt,boxes)};
  });
  const pick=spots.findIndex(q=>!q.hit);
  return {spots,pick};
}
function selfGap(person,p){
  const dx=person.x-p.x,dz=person.z-p.z;
  const x=abs(dx*cos(p.a)-dz*sin(p.a))-hw;
  const z=abs(dx*sin(p.a)+dz*cos(p.a))-hl;
  return hypot(max(0,x),max(0,z))+min(0,max(x,z))-rad;
}
function walkStep(person,p,boxes,dist){
  const n=Math.ceil(abs(dist)/.04);
  for(let i=0;i<n;i++){
    const target=place(person,0,dist/n);
    const d=selfGap(target,p);
    // A pre-existing overlap may shrink as we leave. Never move farther into it.
    if(d<-.0001 && d<selfGap(person,p)-.00001)return 'Your pickup';
    if(hypot(target.x-p.x,target.z-p.z)>28)return '28 m test limit';
    const hit=capsule(target,boxes);
    if(hit)return hit;
    Object.assign(person,target);
    person.phase+=dist/n*PI/.75;
  }
  return '';
}
function advance(p,dist,angle){
  // Exact constant-curvature step about the rear axle.
  const k=tan(angle)/wb, a=p.a+dist*k, rear=place(p,0,-wb/2);
  const dx=abs(k)<1e-8 ? dist*sin(p.a):(cos(p.a)-cos(a))/k;
  const dz=abs(k)<1e-8 ? dist*cos(p.a):(sin(a)-sin(p.a))/k;
  return pose(rear.x+dx+wb*.5*sin(a),rear.z+dz+wb*.5*cos(a),a);
}
const scenes=[
  {name:'South pumps',x:800,z:5300,a:0,local:0},
  {name:'North pumps',x:800,z:5200,a:PI,local:0},
  {name:'West end',x:670,z:5300,a:0,local:-5.6},
  {name:'Store parking',x:800,z:5442,a:0,local:1.5}
];
function setup(i,block,full){
  const spec=scenes[i], q=i===3, side=cos(spec.a);
  const start=pose(spec.x+spec.local,spec.z-side*(q?19:25),spec.a);
  const target=pose(start.x,q?5442:spec.z-2.4*side,spec.a);
  const cars=[];
  if(!q){
    if(full) cars.push(pose(start.x+5.6*side,target.z,spec.a+PI));
    if(block) cars.push({...target,blocked:true});
    for(const [x,z] of D.sites){
      if(x===spec.x && z===spec.z)continue;
      cars.push(pose(x-5.6,z+2.4,PI),pose(x+5.6,z-2.4,0));
    }
  }
  for(let j=0;j<8;j++){
    if(q&&(j===4 || (!full&&(j===3||j===5))))continue;
    cars.push(pose(789.5+j*3,5442,j%2?0:PI));
  }
  return {start,target,cars,boxes:fixed.concat(cars.map(truckBody)),spec,parking:q};
}
// Each candidate contains a straight lead, two equal opposing arcs, then a straight finish.
function solve(scene){
  let r=12, start=scene.start, limit=abs(scene.target.z-start.z), attempts=[];
  for(let dx of scene.parking?[0]:[0,-5.6,5.6,-11.2,11.2]){
    if(abs(scene.spec.local+dx*cos(start.a))>11.21)continue;
    let bend=Math.acos(1-abs(dx)/(2*r)), length=bend*r, angle=atan(wb/r)*sign(dx);
    const lead=1.2, tail=limit-lead-2*r*sin(bend);
    if(tail<0)continue;
    let path=[start],p=start,hit='',distance=0;
    for(const [l,k] of [[lead,0],[length,angle],[length,-angle],[tail,0]]){
      let n=Math.ceil(l/.06);
      for(let i=0;i<n&&!hit;i++){
        p=advance(p,l/n,k);
        hit=collision(p,scene.boxes);
        distance+=l/n;
        path.push({...p,k,distance});
      }
    }
    attempts.push({dx,hit});
    if(!hit) return {path,dx,distance,attempts};
  }
  return {path:[],dx:0,distance:0,attempts};
}
function checks(){
  let count=0;
  function ok(test,name){if(!test)throw Error(name);count++}
  for(let i=0;i<4;i++){
    for(let full of [true,false])for(let block of [false,true]){
      if(i===3 && block)continue;
      let s=setup(i,block,full),plan=solve(s);
      ok(plan.path.length>0,'failed route '+i);
      let last=plan.path.at(-1);
      ok(abs(last.z-s.target.z)<.001&&abs(last.a-s.target.a)<.001,'end');
      ok(plan.path.every(p=>abs(p.k||0)<=maxSteer&&!collision(p,s.boxes)),'sweep');
      ok(block ? plan.attempts[0].hit==='Pickup' && abs(plan.dx)>0 : plan.dx===0,'negative control');
    }
  }
  let park=setup(3,false,true);
  ok(exits(park.target,park.boxes).pick===2,'front fallback');
  ok(exits(park.target,park.boxes,1.5).pick===0,'side probe');
  ok(exits(setup(0,false,true).target, fixed).pick===0,'pump side exit');
  ok(!!collision(pose(802.8,5300),fixed),'island collision');
  ok(!!collision(pose(800,5464),fixed),'wall collision');
  let back=advance(advance(pose(800,5290),9,.4),-9,.4);
  ok(hypot(back.x-800,back.z-5290)<1e-7,'reverse');
  let p=park.target;
  let person={...exits(p,park.boxes).spots[2],a:0,phase:0};
  ok(abs(selfGap(person,p)+.1)<.0001,'initial body overlap');
  ok(walkStep(person,p,park.boxes,-.2)==='Your pickup','prevent walking through the truck');
  ok(!walkStep(person,p,park.boxes,1)&&selfGap(person,p)>.8,'walk clear');
  let side={...exits(p,park.boxes,1.5).spots[0],a:0,phase:0};
  ok(abs(selfGap(side,p)-.16)<.0001,'side margin');
  ok(!walkStep(side,p,park.boxes,5),'walk between both bodies');
  return count;
}
