function makeCountryScene(d3, feature, records, texture, world) {
 const width=960,height=540;
 const canvas=document.createElement('canvas');
 canvas.width=width;canvas.height=height;
 canvas.setAttribute('role','img');
 canvas.setAttribute('aria-label','Raised terrain with illustrated infrastructure at tracked locations');
 const ctx=canvas.getContext('2d');
 const center=feature?d3.geoCentroid(feature):[records[0]?.lon||0,records[0]?.lat||0];
 const projection=d3.geoAzimuthalEqualArea().rotate([-center[0],-center[1]]);
 if(feature)projection.fitExtent([[105,45],[855,760]],feature);
 else projection.translate([width/2,390]).scale(7000);
 const outline=new Path2D(feature?d3.geoPath(projection)(feature):undefined);
 const tilt=.59;
 const water=ctx.createLinearGradient(0,0,0,height);
 water.addColorStop(0,'#adcfd6');water.addColorStop(1,'#5e9eb4');
 ctx.fillStyle=water;ctx.fillRect(0,0,width,height);
 ctx.save();ctx.translate(0,26);ctx.scale(1,tilt);
 const scenePath=d3.geoPath(projection.clipAngle(89));
 const land=new Path2D(scenePath(world));
 ctx.save();ctx.clip(land);
 ctx.fillStyle='#879873';ctx.fillRect(0,-50,width,950);
 if(texture){
  const surface=document.createElement('canvas');surface.width=480;surface.height=460;
  const paint=surface.getContext('2d');
  paint.setTransform(.5,0,0,.5,0,20);paint.fill(land);
  const frame=paint.getImageData(0,0,480,460),pixels=frame.data;
  for(let y=0;y<460;y++)for(let x=0;x<480;x++){
   const i=4*(480*y+x);if(!pixels[i+3])continue;
   const [lon,lat]=projection.invert([2*x+1,2*y-39]);
   if(!Number.isFinite(lon+lat)){pixels[i+3]=0;continue}
   const tx=Math.floor(((lon+540)%360)/360*texture.width),ty=Math.min(texture.height-1,Math.max(0,Math.floor((90-lat)/180*texture.height)));
   const t=4*(ty*texture.width+tx);
   const r=texture.data[t],g=texture.data[t+1],b=texture.data[t+2];
   // Keep coarse raster ocean pixels from spilling across vector coastlines.
   const oceanTint=b>r+24&&g>r+12;
   pixels[i]=oceanTint?139:r;pixels[i+1]=oceanTint?152:g;pixels[i+2]=oceanTint?115:b;
  }
  paint.putImageData(frame,0,0);ctx.drawImage(surface,0,-40,960,920);
 }
 ctx.fillStyle='#152e2340';
 const outside=new Path2D();outside.rect(0,-50,width,950);outside.addPath(outline);
 ctx.fill(outside,'evenodd');
 ctx.restore();
 ctx.strokeStyle='#f4edcc';ctx.lineWidth=2.2;ctx.stroke(outline);ctx.restore();
 const projects=records.filter(a=>a.cat==='infra').map(a=>({a,point:projection([a.lon,a.lat])}))
  .filter(({point})=>point.every(Number.isFinite)&&point[0]>=0&&point[0]<=width&&point[1]>=0&&point[1]<=height/tilt).sort((a,b)=>a.point[1]-b.point[1]);
 for(const {a,point:[x,y]} of projects)drawSceneProject(ctx,a.sub,x,26+y*tilt);
 return canvas;
}

function drawSceneProject(ctx,type,x,y) {
 ctx.save();ctx.translate(x,y);
 const poly=(points,fill)=>{
  ctx.beginPath();points.forEach(([px,py],i)=>i?ctx.lineTo(px,py):ctx.moveTo(px,py));
  ctx.closePath();ctx.fillStyle=fill;ctx.fill();
 };
 const line=(points,color,width)=>{
  ctx.beginPath();points.forEach(([px,py],i)=>i?ctx.lineTo(px,py):ctx.moveTo(px,py));
  ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();
 };
 const block=(x,y,w,d,h,color)=>{
  poly([[x,y],[x+w,y],[x+w,y-h],[x,y-h]],color);
  poly([[x+w,y],[x+w+d,y-d/2],[x+w+d,y-d/2-h],[x+w,y-h]],'#4f6060');
  poly([[x,y-h],[x+w,y-h],[x+w+d,y-h-d/2],[x+d,y-h-d/2]],'#d9d0b9');
 };
 ctx.shadowColor='#213b4375';ctx.shadowBlur=6;ctx.shadowOffsetY=3;
 if(/Rail|Metro/i.test(type)){
  poly([[-32,10],[28,-20],[37,-15],[-22,16]],'#665d52');
  for(let i=-28;i<30;i+=6)line([[i,-i*.5-5],[i+8,-i*.5+1]],'#a48a63',2);
  line([[-30,11],[33,-21]],'#e0ddd1',1.5);
  line([[-23,15],[40,-17]],'#e0ddd1',1.5);
  for(let i=-22;i<=20;i+=14)block(i,-i*.5+1,9,6,6,'#b54b30');
 }else if(/Port|Marina|Canal/i.test(type)){
  poly([[-24,4],[12,-14],[26,-7],[-10,11]],'#b4a28a');
  poly([[-13,14],[20,-3],[32,0],[26,9],[-6,24]],'#263f50');
  for(let i=-7;i<17;i+=8)block(i,13-i*.5,6,4,5,'#a95739');
  line([[-9,2],[-9,-17],[10,-25],[10,-12]],'#b27736',3);
 }else if(/Airport/i.test(type)){
  poly([[-33,13],[28,-21],[36,-16],[-24,18]],'#424f53');
  for(let i=-25;i<30;i+=10)line([[i,-i*.55-1],[i+5,-i*.55-4]],'#f3f1dd',1.5);
  block(2,12,17,8,8,'#8aa2a8');
 }else if(/Energy/i.test(type)){
  poly([[-21,2],[4,-15],[20,-8],[6,7]],'#468da1');
  poly([[-14,7],[17,-7],[19,3],[-12,16]],'#bcb7a5');
  line([[-14,7],[17,-7]],'#eee5d2',2);
 }else if(/Road|Bridge|Tunnel/i.test(type)){
  poly([[-26,10],[24,-16],[30,-11],[-19,16]],'#4f5554');
  line([[-21,12],[27,-14]],'#e6d3a1',1.4);
 }else{
  block(-17,8,15,9,9,'#8b978d');block(2,5,15,11,15,'#a4ada4');
 }
 ctx.restore();
}

// Natural Earth 1:50m boundary for Singapore, omitted from the 1:110m globe data.
const singaporeSceneBoundary = {"type":"Feature","id":"702","properties":{"name":"Singapore"},"geometry":{"type":"Polygon","coordinates":[[[103.97083970839708,1.3321417036045489],[103.81963819638196,1.2661735723607421],[103.65043650436508,1.3251976897894053],[103.70443704437048,1.4241498866551296],[103.81963819638196,1.446717931554332],[103.90963909639095,1.4154698693862002],[103.96003960039599,1.3929018244870122],[103.99603996039963,1.3651257692264522],[103.97083970839708,1.3321417036045489]]]}};
