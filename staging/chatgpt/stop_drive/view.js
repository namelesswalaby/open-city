// Minimal WebGL renderer. No network, third-party libraries or browser storage.
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const norm=a=>a.map(v=>v/hypot(...a));
const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a];
const dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0);
const mat=(x=0,y=0,z=0,a=0)=>[cos(a),0,-sin(a),0,0,1,0,0,sin(a),0,cos(a),0,x,y,z,1];
function mult(a,b){
  return b.map((_,i)=>a[i%4]*b[i&~3]+a[4+i%4]*b[(i&~3)+1]+a[8+i%4]*b[(i&~3)+2]+a[12+i%4]*b[(i&~3)+3]);
}
function camera(eye,look,scale,ratio,ortho=false){
  const z=norm(sub(eye,look)),x=norm(cross([0,1,0],z)),y=cross(z,x);
  let view=[x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1];
  let f=1/tan(scale/2);
  return mult(ortho?[1/scale/ratio,0,0,0,0,1/scale,0,0,0,0,-1/180,0,0,0,-1,1]:
    [f/ratio,0,0,0,0,f,0,0,0,0,-1.0004,-1,0,0,-.24,0],view);
}
function blockMesh(boxes) {
  const arr=[];
  for(const [x,y,z,w,h,d,r,g,b,code] of boxes){
    for(let a=0;a<3;a++)for(let s of [-1,1]){
      let n=[0,0,0];n[a]=s;
      for(let [u,v] of [[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]]){
        let val=n.slice();val[(a+1)%3]=u;val[(a+2)%3]=v;
        arr.push(x+val[0]*w/2,y+val[1]*h/2,z+val[2]*d/2,...n,r,g,b,code);
      }
    }
  }
  return new Float32Array(arr);
}
async function renderer(canvas){
 const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,premultipliedAlpha:false});
 if(!gl) return null;
 const VS=`#version 300 es
 layout(location=0) in vec3 pos;
 layout(location=1) in vec3 nor;
 layout(location=2) in vec4 material;
 uniform mat4 vp,model;
 uniform vec3 tint;
 uniform float packedData;
 out vec3 pt,N,col;
 flat out int role;
 void main(){
   vec4 p=model*vec4(pos,1.);
   pt=p.xyz; N=normalize(mat3(model)*nor);
   role=int(material.w+.5);
   col=material.rgb/mix(1.,255.,packedData);
   if(role==1) col=tint;
   if(role==8) col=tint;
   gl_Position=vp*p;
 }`;
 const FS=`#version 300 es
 precision highp float;
 in vec3 pt,N,col;
 flat in int role;
 uniform vec3 eye,sun;
 uniform mat4 lightVP;
 uniform highp sampler2DShadow shadowMap;
 uniform int cut;
 uniform float brake;
 out vec4 frag;
 float noise(vec2 p){
   vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
   q+=dot(q,q.yzx+33.33);
   return fract((q.x+q.y)*q.z);
 }
 float shadow(){
   vec3 a=(lightVP*vec4(pt+N*.024,1.)).xyz*.5+.5;
   float fade=smoothstep(.405,.497,max(abs(a.x-.5),abs(a.y-.5)));
   if(fade>=1.)return 1.;
   float sum=0.;
   for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
     sum+=texture(shadowMap,vec3(a.xy+vec2(i,j)/1536.,a.z-.00034));
   }
   return mix(sum/9.,1.,fade);
 }
 void main(){
   if(cut==1 && pt.y>4.94) discard;
   vec3 v=normalize(eye-pt), n=normalize(N);
   float dist=distance(eye,pt), light=max(dot(n,sun),0.), k=shadow();
   vec3 base=col;
   if(role==6){
     float fleck=noise(floor(pt.xz*52.))-.5;
     float tile=noise(floor(pt.xz/8.))-.5;
     base+=.024*tile+.065*fleck*(1.-smoothstep(5.,30.,dist));
     vec2 edge=abs(mod(pt.xz+4.,8.)-4.);
     base*=1.-.15*(1.-smoothstep(.015,.045,min(edge.x,edge.y)))*(1.-smoothstep(12.,50.,dist));
   }
   vec3 rgb=base*(vec3(.62,.7,.82)*(.79+.21*n.y)+vec3(.68,.55,.40)*light*k);
   float fres=pow(1.-abs(dot(n,v)),3.);
   if(role==1 || role==5)rgb+=vec3(.29,.41,.52)*(.05+.55*fres+.12*max(n.y,0.))+k*.82*pow(max(0.,dot(n,normalize(v+sun))),48.);
   if(role==2) rgb=mix(vec3(.07,.14,.18),vec3(.64,.81,.90),.12+fres*.6+.3*max(n.y,0.));
   if(role==3) rgb+=vec3(.39,.32,.2);
   if(role==4) rgb+=vec3(.75,.08,.03)*brake;
   if(role==8) rgb=base;
   rgb=mix(rgb,vec3(.89,.85,.756),smoothstep(42.,310.,dist)*.97);
   frag=vec4(rgb,1.);
 }`;
 function program(vsrc,fsrc){
    function shader(t,source){
      let s=gl.createShader(t);
      gl.shaderSource(s,source);gl.compileShader(s);
      if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
      return s;
    }
    let p=gl.createProgram();
    gl.attachShader(p,shader(gl.VERTEX_SHADER,vsrc));
    gl.attachShader(p,shader(gl.FRAGMENT_SHADER,fsrc));
    gl.linkProgram(p);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
    const u={};
    for(const key of ['model','vp','sun','lightVP','eye','cut','packedData','brake','tint'])u[key]=gl.getUniformLocation(p,key);
    return {p,u};
 }
 const lit=program(VS,FS),depth=program(VS,`#version 300 es
 precision highp float;
 void main(){}`);
 const meshes={};
 function upload(id,arr,packed=false,update=false){
    let mesh=meshes[id]||{vao:gl.createVertexArray(),buffer:gl.createBuffer()};
    gl.bindVertexArray(mesh.vao);gl.bindBuffer(gl.ARRAY_BUFFER,mesh.buffer);
    gl.bufferData(gl.ARRAY_BUFFER,arr,update?gl.DYNAMIC_DRAW:gl.STATIC_DRAW);
    for(let i=0;i<3;i++){
      gl.enableVertexAttribArray(i);
      gl.vertexAttribPointer(i,i===2?4:3,i===2&&packed?gl.UNSIGNED_BYTE:gl.FLOAT,false,packed?28:40,i*12);
    }
    mesh.count=arr.byteLength/(packed?28:40);mesh.packed=+packed;
    meshes[id]=mesh;
 }
 for(let key in D.meshes){
    const bytes=Uint8Array.from(atob(D.meshes[key]),c=>c.charCodeAt(0));
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'));
    upload(key,await new Response(stream).arrayBuffer(),true);
 }
 const terrain=[[800,-.14,5400,500,.28,500,.345,.35,.37,6],
   [800,-.58,5400,1700,.9,1700,.51,.57,.34,0],
   [765,-.01,5075,14,.02,150,.30,.32,.35,6],
   [1190,-.01,5600,14e1*2,.02,14,.30,.32,.35,6]];
 for(const [x,z,w,d] of D.paint)terrain.push([x,.012,z,w,.018,d,.92,.90,.78,0]);
 upload('ground',blockMesh(terrain));
 upload('dash',blockMesh([[0,.032,0,.105,.02,.63,1,1,1,8]]));
 upload('dot',blockMesh([[0,.12,0,.45,.20,.45,1,1,1,8]]));
 upload('tip',blockMesh([[0,.82,0,.12,1.64,.12,1,1,1,8]]));
 const map=gl.createTexture(),fb=gl.createFramebuffer(),size=1536;
 gl.bindTexture(gl.TEXTURE_2D,map);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,size,size,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
 for(const [key,val] of [[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],
    [gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL],
    [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])
   gl.texParameteri(gl.TEXTURE_2D,key,val);
 gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
 gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,map,0);
 gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Shadow buffer');
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
 let u,shadowMode;
 function draw(id,m,tint=[.8,.8,.8],cut=false){
   const a=meshes[id];
   gl.bindVertexArray(a.vao);
   gl.uniformMatrix4fv(u.model,false,m);
   if(!shadowMode){
      gl.uniform1f(u.packedData,a.packed);gl.uniform3fv(u.tint,tint);gl.uniform1i(u.cut,+cut);
   }
   gl.drawArrays(gl.TRIANGLES,0,a.count);
 }
 function vehicle(p,paint,k=0,spin=0){
   let body=mat(p.x,.06,p.z,p.a);
   draw('truck',body,paint);
   let s=sin(spin),c=cos(spin);
   let roll=[1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1];
   for(const name in D.wheels){
     const [x,y,z]=D.wheels[name];
     let local=mult(mat(x,y,z,z>0?k:0),mult(roll,mat(-x,-y,-z)));
     draw(name,mult(body,local));
   }
 }
 function personMesh(p){
   const wave=sin(p.phase)*p.walk, swing=cos(p.phase)*p.walk;
   const base=mat(p.x,.016+.032*abs(wave),p.z,p.a);
   const pivot=(parent,key,a)=>{
     const [x,y,z]=D.joints[key],s=sin(a),c=cos(a);
     return mult(parent,mult(mat(x,y,z),mult([1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1],mat(-x,-y,-z))));
   };
   for(const key of ['hips','torso','head','hair_short'])draw(key,base);
   for(const side of ['l','r']){
     const f=side==='l'?1:-1;
     const leg='thigh_'+side,arm='upper_arm_'+side;
     const thigh=pivot(base,leg,-.48*f*wave-.11*p.walk);
     draw(leg,thigh);
     const shin='shin_'+side;
     draw(shin,pivot(thigh,shin,.12*p.walk+.56*max(0,swing*f)));
     const upper=pivot(base,arm,.36*f*wave+.08);
     draw(arm,upper);
     const elbow='forearm_'+side;
     draw(elbow,pivot(upper,elbow,-.18-.22*p.walk));
   }
 }
 const sun=norm([.67,.96,-.48]);
 const colors=[[.77,.76,.68],[.29,.44,.46],[.35,.38,.46],[.8,.42,.19],[.2,.31,.4],[.62,.16,.15]];
 return function paint(st,eye,aim){
   let p=st.pos;
   let ratio=min(1.65,devicePixelRatio,1700/canvas.clientWidth);
   const w=Math.round(canvas.clientWidth*ratio),h=Math.round(canvas.clientHeight*ratio);
   if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h}
   let lightAim=[p.x,0,p.z],light=camera([p.x+67,96,p.z-48],lightAim,32,1,true);
   let vp=camera(eye,aim,.91,w/h);
   for(let pass of [depth,lit]){
     shadowMode=pass===depth;u=pass.u;gl.useProgram(pass.p);
     gl.bindFramebuffer(gl.FRAMEBUFFER,shadowMode?fb:null);
     gl.viewport(0,0,shadowMode?size:w,shadowMode?size:h);
     gl.bindTexture(gl.TEXTURE_2D,shadowMode?null:map);
     gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
     gl.uniformMatrix4fv(u.vp,false,shadowMode?light:vp);
     if(!shadowMode){
       gl.uniform3fv(u.eye,eye);gl.uniform3fv(u.sun,sun);gl.uniformMatrix4fv(u.lightVP,false,light);
       gl.uniform1f(u.brake,0);
       draw('ground',mat());
     }
     const range=shadowMode?60:315;
     if(hypot(p.x-800,p.z-5500)<range+50)draw('store',mat(800,.03,5500,PI));
     for(let [x,z] of D.sites){
       let dist=hypot(p.x-x,p.z-z);
       if(dist>range)continue;
       // Peel the near roof away where it would hide the pickup or the camera.
       const cut=st.over || (abs(p.x-x)<16&&abs(p.z-z)<9.5) || (abs(eye[0]-x)<14&&abs(eye[2]-z)<12);
       draw('roof',mat(x,0,z),undefined,cut);
       if(dist<110)for(let [a,b,c] of D.pumps)draw('pump',mat(x+a,b,z+c));
     }
     for(let i=0;i<st.env.cars.length;i++){
       const t=st.env.cars[i];
       if(hypot(t.x-p.x,t.z-p.z)<min(range,105))vehicle(t,t.blocked?[.91,.24,.13]:colors[i%colors.length]);
     }
     if(!shadowMode) gl.uniform1f(u.brake,st.v<.1?1:.14);
     vehicle(p,[.055,.17,.19],st.k,st.spin);
     if(st.walker)personMesh(st.walker);
     if(!shadowMode){
       if(st.guides&&!st.walker){
         for(let j=3;j<st.plan.path.length;j+=19){
           let t=st.plan.path[j];
           if(hypot(t.x-p.x,t.z-p.z)>3.1) draw('dash',mat(t.x,0,t.z,t.a),[.19,.91,.80]);
         }
         for(let j=0;j<st.exit.spots.length;j++){
           const t=st.exit.spots[j];
           draw(j===st.exit.pick?'tip':'dot',mat(t.x,.085,t.z,p.a),t.hit?[1,.28,.16]:j===st.exit.pick?[.25,1,.78]:[1,.81,.37]);
         }
       }
     }
   }
 };
}
