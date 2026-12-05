function makeCountryScene(d3, feature, records, texture, world) {
 const width=1200,height=740;
 const tilt=.79, top=46, sampleScale=.75;
 const canvas=document.createElement('canvas');
 canvas.width=width;canvas.height=height;
 canvas.setAttribute('role','img');
 canvas.setAttribute('aria-label','Raised terrain with illustrated infrastructure at tracked locations');
 const ctx=canvas.getContext('2d');
 const center=feature?d3.geoCentroid(feature):[records[0]?.lon||0,records[0]?.lat||0];
 const projection=d3.geoAzimuthalEqualArea().rotate([-center[0],-center[1]]);
 if(feature){
  // Frame mainland Australia and Tasmania while retaining all mapped islands in the scene.
  const framing=feature.properties.name==='Australia'&&feature.geometry.type==='MultiPolygon'
   ?{type:'MultiPolygon',coordinates:feature.geometry.coordinates.filter(coordinates=>d3.geoArea({type:'Polygon',coordinates})>.001)}
   :feature;
  projection.fitExtent([[95,42],[1105,793]],framing);
 }
 else projection.translate([width/2,390]).scale(7000);
 const outline=new Path2D(feature?d3.geoPath(projection)(feature):undefined);

 const water=ctx.createLinearGradient(0,0,0,height);
 water.addColorStop(0,'#adcfd6');water.addColorStop(1,'#5e9eb4');
 ctx.fillStyle=water;ctx.fillRect(0,0,width,height);
 ctx.save();ctx.translate(0,top);ctx.scale(1,tilt);
 const scenePath=d3.geoPath(projection.clipAngle(89));
 const land=new Path2D(scenePath(world));
 ctx.save();
 ctx.shadowColor='#1d506483';ctx.shadowBlur=12;ctx.shadowOffsetY=9;
 ctx.fillStyle='#518c97';ctx.fill(land);ctx.restore();
 ctx.strokeStyle='#abd4d4';ctx.lineWidth=4;ctx.stroke(land);
 ctx.save();ctx.clip(land);
 ctx.fillStyle='#879873';ctx.fillRect(0,-50,width,950);
 if(texture){
  const surface=document.createElement('canvas');
  surface.width=width*sampleScale;surface.height=Math.ceil(950*sampleScale);
  const paint=surface.getContext('2d');
  paint.setTransform(sampleScale,0,0,sampleScale,0,40*sampleScale);paint.fill(land);
  const frame=paint.getImageData(0,0,surface.width,surface.height),pixels=frame.data;
  for(let y=0;y<surface.height;y++)for(let x=0;x<surface.width;x++){
   const i=4*(surface.width*y+x);if(!pixels[i+3])continue;
   const [lon,lat]=projection.invert([(x+.5)/sampleScale,(y+.5)/sampleScale-40]);
   if(!Number.isFinite(lon+lat)){pixels[i+3]=0;continue}
   const tx=Math.floor(((lon+540)%360)/360*texture.width),ty=Math.min(texture.height-1,Math.max(0,Math.floor((90-lat)/180*texture.height)));
   const t=4*(ty*texture.width+tx);
   const r=texture.data[t],g=texture.data[t+1],b=texture.data[t+2];
   // Keep coarse raster ocean pixels from spilling across vector coastlines.
   const oceanTint=b>r+24&&g>r+12;
   const gray=.299*r+.587*g+.114*b;
   pixels[i]=oceanTint?139:gray+(r-gray)*1.22;
   pixels[i+1]=oceanTint?152:gray+(g-gray)*1.22;
   pixels[i+2]=oceanTint?115:gray+(b-gray)*1.22;
  }
  paint.putImageData(frame,0,0);ctx.drawImage(surface,0,-40,width,surface.height/sampleScale);
 }
 ctx.fillStyle='#152e2340';
 const outside=new Path2D();outside.rect(0,-50,width,950);outside.addPath(outline);
 ctx.fill(outside,'evenodd');
 ctx.restore();
 ctx.strokeStyle='#30443a';ctx.lineWidth=4;ctx.stroke(outline);ctx.strokeStyle='#fff1c6';ctx.lineWidth=1.8;ctx.stroke(outline);ctx.restore();
 const projects=records.filter(a=>a.cat==='infra'&&!/global ports sale|Safe Harbor Marinas|tunnel/i.test(a.name)&&a.sub!=='Tunnel').map(a=>({a,point:projection([a.lon,a.lat])}))
  .filter(({point})=>point.every(Number.isFinite)&&point[0]>=0&&point[0]<=width&&point[1]>=0&&point[1]<=height/tilt).sort((a,b)=>a.point[1]-b.point[1]);
 for(const {a,point:[x,y]} of projects){
  const kind=/hydro|dam/i.test(a.name)?'Hydro':/wind/i.test(a.name)?'Wind':/solar/i.test(a.name)?'Solar':a.sub==='Energy'?'Power facility':a.sub;
  drawSceneProject(ctx,kind,x,top+y*tilt);
 }
 return canvas;
}

function drawSceneProject(ctx,type,x,y) {
 ctx.save();ctx.translate(x,y);ctx.scale(1.6,1.6);
 const poly=(points,fill)=>{
  ctx.beginPath();points.forEach(([px,py],i)=>i?ctx.lineTo(px,py):ctx.moveTo(px,py));
  ctx.closePath();ctx.fillStyle=fill;ctx.fill();
 };
 const line=(points,color,width)=>{
  ctx.beginPath();points.forEach(([px,py],i)=>i?ctx.lineTo(px,py):ctx.moveTo(px,py));
  ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();
 };
 const block=(x,y,w,d,h,color,roof='#d9d0b9')=>{
  poly([[x,y],[x+w,y],[x+w,y-h],[x,y-h]],color);
  poly([[x+w,y],[x+w+d,y-d/2],[x+w+d,y-d/2-h],[x+w,y-h]],'#4f6060');
  poly([[x,y-h],[x+w,y-h],[x+w+d,y-h-d/2],[x+d,y-h-d/2]],roof);
 };
 ctx.shadowColor='#213b4375';ctx.shadowBlur=6;ctx.shadowOffsetY=3;
 if(/Rail|Metro/i.test(type)){
  poly([[-32,10],[28,-20],[37,-15],[-22,16]],'#665d52');
  for(let i=-28;i<30;i+=6)line([[i,-i*.5-5],[i+8,-i*.5+1]],'#a48a63',2);
  line([[-30,11],[33,-21]],'#e0ddd1',1.5);
  line([[-23,15],[40,-17]],'#e0ddd1',1.5);
  for(let i=-23;i<=19;i+=14){
   const y=-i*.5+1;
   block(i,y,12,6,7,'#c5cccb',i===-23?'#e7a44e':'#e4e7dc');
   line([[i+1,y-4],[i+11,y-4]],'#273d4c',2);
   line([[i+2,y-1],[i+10,y-1]],'#8a4234',1);
  }
 }else if(/^(Port|Marina|Canal)/i.test(type)){
  poly([[-24,4],[12,-14],[26,-7],[-10,11]],'#b4a28a');
  poly([[-13,14],[20,-3],[32,0],[26,9],[-6,24]],'#263f50');
  for(let i=-7;i<17;i+=8){
   block(i,13-i*.5,7,5,5,i===1?'#cb9e45':'#a95739');
   block(i,8-i*.5,7,5,3,'#5e7f86');
  }
  block(20,6,5,5,8,'#e6e9df');
  for(const shift of [0,13]){
   line([[-14+shift,2],[-14+shift,-17],[9+shift,-25]],'#b27736',2.4);
   line([[-9+shift,0],[-9+shift,-16],[9+shift,-25],[9+shift,-10]],'#dba85c',1.2);
  }
 }else if(/Airport/i.test(type)){
  poly([[-33,13],[28,-21],[36,-16],[-24,18]],'#424f53');
  for(let i=-25;i<30;i+=10)line([[i,-i*.55-1],[i+5,-i*.55-4]],'#f3f1dd',1.5);
  block(2,12,17,8,8,'#8aa2a8');
  line([[3,8],[16,8]],'#d9e6e4',1.4);
  block(23,3,4,4,13,'#cbd6d4');
  poly([[-12,13],[1,5],[3,5],[1,8],[6,9],[4,10],[-1,9],[-8,15]],'#faf7e9');
 }else if(type==='Wind'){
  for(const [px,py] of [[-17,5],[0,0],[17,-7]]){
   line([[px,py],[px,py-20]],'#e2e9de',2);
   line([[px-8,py-17],[px,py-20],[px+8,py-16]],'#eef0e5',1.3);
   line([[px,py-20],[px+1,py-29]],'#eef0e5',1.3);
  }
 }else if(type==='Solar'){
  for(let i=0;i<4;i++)poly([[-22+i*9,5],[i*9,-7],[i*9+5,-3],[-17+i*9,9]],'#395374');
 }else if(type==='Hydro'){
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

// Natural Earth 1:10m boundary for the Singapore globe and country view.
const singaporeSceneBoundary = {"type":"Feature","id":"702","properties":{"name":"Singapore"},"geometry":{"type":"Polygon","coordinates":[[[103.96004,1.39026],[103.98524,1.38519],[103.99964,1.38012],[104.00324,1.37337],[103.99244,1.3548],[103.97444,1.33453],[103.95284,1.31765],[103.93124,1.31089],[103.90604,1.3092],[103.88804,1.30076],[103.85204,1.27712],[103.84844,1.27206],[103.84484,1.26868],[103.83764,1.26699],[103.82684,1.26361],[103.80164,1.2653],[103.79084,1.26868],[103.78364,1.27374],[103.77644,1.28725],[103.75484,1.29738],[103.72964,1.30245],[103.70804,1.30583],[103.66484,1.30414],[103.64684,1.3092],[103.63964,1.32271],[103.64324,1.33791],[103.67564,1.38012],[103.67924,1.3987],[103.68284,1.41052],[103.69364,1.42065],[103.70804,1.42909],[103.71884,1.43078],[103.74044,1.4274],[103.76204,1.43078],[103.79084,1.44429],[103.80524,1.44936],[103.83044,1.44767],[103.85564,1.43922],[103.93124,1.40039],[103.96004,1.39026]]]}};
