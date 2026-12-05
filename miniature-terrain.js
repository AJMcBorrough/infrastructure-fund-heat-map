const miniatureElevationTiles=new Map();
const miniatureSurfaceTiles=new Map();

function surfaceTile(x,y,zoom){
 const key=zoom+'/'+y+'/'+x;
 if(!miniatureSurfaceTiles.has(key)){
  if(miniatureSurfaceTiles.size>=48)miniatureSurfaceTiles.delete(miniatureSurfaceTiles.keys().next().value);
  miniatureSurfaceTiles.set(key,(async()=>{
   try{
    const response=await fetch('https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/'+key+'.jpg',{signal:AbortSignal.timeout(5800)});
    if(!response.ok)return null;
    const image=await createImageBitmap(await response.blob());
    const canvas=document.createElement('canvas');canvas.width=256;canvas.height=256;
    const context=canvas.getContext('2d');context.drawImage(image,0,0);image.close();
    return context.getImageData(0,0,256,256).data;
   }catch{return null}
  })());
 }
 return miniatureSurfaceTiles.get(key);
}

// Bound request counts and sample the whole viewport before making a tile selection.
function sceneTileKeys(projection,width,height,level,bounds=[[0,0],[width,height]]){
 const [[left,top],[right,bottom]]=bounds;
 const keys=new Set();
 for(let y=0;y<=18;y++)for(let x=0;x<=22;x++){
  const [lon,lat]=projection.invert([left+x*(right-left)/22,top+y*(bottom-top)/18]);
  if(Number.isFinite(lon+lat)){
   const [u,v]=elevationPixel(lon,lat,level);
   keys.add((u>>8)+','+(v>>8));
  }
 }
 return keys;
}

function surfaceRipples(T){
 const side=256,data=new Uint8Array(side*side*4);
 for(let y=0;y<side;y++)for(let x=0;x<side;x++){
  const u=x/side*Math.PI*2,v=y/side*Math.PI*2;
  const warp=1.6*Math.sin(2*u-v)+.9*Math.sin(3*v-u);
  const value=128+32*Math.sin(6*u+11*v+warp)
   +19*Math.sin(13*u-9*v+1.7*Math.cos(v+3*u))
   +13*Math.sin(23*u+18*v+warp*1.3)+8*Math.cos(31*u-14*v+Math.sin(u+v));
  const i=4*(y*side+x);data[i]=data[i+1]=data[i+2]=value;data[i+3]=255;
 }
 const map=new T.DataTexture(data,side,side,T.RGBAFormat);
 map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(13,19);
 map.magFilter=T.LinearFilter;map.minFilter=T.LinearMipmapLinearFilter;
 map.generateMipmaps=true;map.needsUpdate=true;
 return map;
}

function elevationTile(x,y,zoom){
 const key=zoom+'/'+x+'/'+y;
 if(!miniatureElevationTiles.has(key)){
  if(miniatureElevationTiles.size>=48)miniatureElevationTiles.delete(miniatureElevationTiles.keys().next().value);
  miniatureElevationTiles.set(key,(async()=>{
   try{
    const response=await fetch('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/'+key+'.png',{signal:AbortSignal.timeout(5500)});
    if(!response.ok)return null;
    const image=await createImageBitmap(await response.blob(),{colorSpaceConversion:'none'});
    const canvas=document.createElement('canvas');canvas.width=256;canvas.height=256;
    const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);image.close();
    return ctx.getImageData(0,0,256,256).data;
   }catch{return null}
  })());
 }
 return miniatureElevationTiles.get(key);
}

function elevationPixel(lon,lat,zoom){
 const n=256*2**zoom;
 const l=Math.max(-85.0511,Math.min(85.0511,lat))*Math.PI/180;
 return [Math.floor((((lon+540)%360)/360)*n),Math.min(n-1,Math.max(0,Math.floor((1-Math.asinh(Math.tan(l))/Math.PI)*n/2)))];
}

async function makeCountryMiniature(d3, feature, records, texture, world){
 const T=window.THREE;
 if(!T||!feature||!texture)return null;
 const width=1440,height=960,across=22,deep=14.65;
 const [lon,lat]=d3.geoCentroid(feature);
 // Frame the main landmasses; far-flung small islands stay in the picture but do not shrink it.
 let framing=feature;
 if(feature.geometry.type==='MultiPolygon'){
  const parts=feature.geometry.coordinates.map(coordinates=>[coordinates,d3.geoArea({type:'Polygon',coordinates})]);
  const largest=Math.max(...parts.map(p=>p[1]));
  framing={type:'MultiPolygon',coordinates:parts.filter(p=>p[1]>=largest*.06).map(p=>p[0])};
 }
 // Keep every tracked project in view too, such as a port on reclaimed land past the mapped coast.
 const sites=records.filter(a=>Number.isFinite(+a.lon+ +a.lat)).map(a=>[+a.lon,+a.lat]);
 const frameTarget=sites.length?{type:'GeometryCollection',geometries:[framing.geometry||framing,{type:'MultiPoint',coordinates:sites}]}:framing;
 const projection=d3.geoAzimuthalEqualArea().rotate([-lon,-lat]).clipAngle(88)
  .fitExtent([[300,230],[1140,740]],frameTarget);
 const geoPath=d3.geoPath(projection);
 const [[left,top],[right,bottom]]=geoPath.bounds(framing);
 const surfaceBounds=[[Math.max(0,left-76),Math.max(0,top-76)],[Math.min(width,right+76),Math.min(height,bottom+76)]];
 let surfaceZoom=8;
 let surfaceKeys=sceneTileKeys(projection,width,height,surfaceZoom,surfaceBounds);
 while(surfaceZoom>1&&surfaceKeys.size>18){
  surfaceZoom--;surfaceKeys=sceneTileKeys(projection,width,height,surfaceZoom,surfaceBounds);
 }
 const surfaceTask=Promise.all([...surfaceKeys].map(async key=>{
  const [x,y]=key.split(',').map(Number);
  return [key,await surfaceTile(x,y,surfaceZoom)];
 })).then(entries=>new Map(entries));
 let elevationZoom=Math.min(6,surfaceZoom),elevationKeys=sceneTileKeys(projection,width,height,elevationZoom);
 while(elevationZoom>0&&elevationKeys.size>13){
  elevationZoom--;elevationKeys=sceneTileKeys(projection,width,height,elevationZoom);
 }
 const elevationTask=Promise.all([...elevationKeys].map(async key=>{
  const [x,y]=key.split(',').map(Number);
  return [key,await elevationTile(x,y,elevationZoom)];
 })).then(entries=>new Map(entries));
 const [surface,tiles,fallback]=await Promise.all([surfaceTask,elevationTask,elevationTile(0,0,0)]);
 const graphic=document.createElement('canvas');graphic.width=width;graphic.height=height;
 const brush=graphic.getContext('2d',{willReadFrequently:true});
 const path=geoPath;
 const outline=new Path2D(path(feature));
 const land=new Path2D(path(world));
 brush.fill(land);
 const raster=brush.getImageData(0,0,width,height), rgba=raster.data;
 const selected=document.createElement('canvas');selected.width=width;selected.height=height;
 const selectBrush=selected.getContext('2d',{willReadFrequently:true});
 selectBrush.fill(outline);
 const area=selectBrush.getImageData(0,0,width,height).data;
 const {data, width:texW,height:texH}=texture;
 for(let y=0;y<height;y++)for(let x=0;x<width;x++){
  const i=(y*width+x)*4;
  if(!rgba[i+3])continue;
  const [lng,lat]=projection.invert([x+.5,y+.5]);
  if(!Number.isFinite(lng+lat)){rgba[i+3]=0;continue}
  const u=Math.floor(((lng+540)%360)/360*texW);
  const v=Math.max(0,Math.min(texH-1,Math.floor((90-lat)/180*texH)));
  const k=(v*texW+u)*4;
  const n=256*2**surfaceZoom;
  const radians=Math.max(-85.0511,Math.min(85.0511,lat))*Math.PI/180;
  const tx=((lng+540)%360)/360*n;
  const ty=Math.max(0,Math.min(n-1,(1-Math.asinh(Math.tan(radians))/Math.PI)*n/2));
  const satellite=surface.get((tx>>8)+','+(ty>>8));
  const fx=tx%1,fy=ty%1;
  const x0=tx&255,y0=ty&255,x1=Math.min(255,x0+1),y1=Math.min(255,y0+1);
  const index=4*(y0*256+x0);
  const valid=satellite&&!(satellite[index+2]>satellite[index]+38&&satellite[index+2]>satellite[index+1]+14);
  const channel=c=>{
   if(!valid)return data[k+c];
   const a=satellite[index+c]*(1-fx)+satellite[4*(y0*256+x1)+c]*fx;
   const b=satellite[4*(y1*256+x0)+c]*(1-fx)+satellite[4*(y1*256+x1)+c]*fx;
   return a*(1-fy)+b*fy;
  };
  const r=channel(0),g=channel(1),b=channel(2);
  const wet=b>r+38&&b>g+14;
  const shade=area[i+3]?1:.85;
  const grain=(Math.sin(x*1.127+y*1.831)+Math.sin(x*.617-y*.529)*.7)*3;
  rgba[i]=(wet?128:Math.sqrt(r*255)*.78+r*.22)*shade+grain;
  rgba[i+1]=(wet?135:Math.sqrt(g*255)*.72+g*.28)*shade+grain;
  rgba[i+2]=(wet?102:Math.sqrt(b*255)*.64+b*.32)*shade+grain;
 }
 brush.putImageData(raster,0,0);
 // Keep the high-contrast outline inside the land mask, including at the coast.
 brush.save();
 brush.clip(land);
 brush.lineJoin='round';
 brush.strokeStyle='#283d36';brush.lineWidth=5;brush.stroke(outline);
 brush.strokeStyle='#fff1c6';brush.lineWidth=2.15;brush.stroke(outline);
 brush.restore();

 const steps=208, grid=steps+1;
 // Use a single resolution for the frame when a tile is missing to avoid elevation seams.
 const useDetail=[...tiles.values()].every(Boolean)&&tiles.size>0;
 function meters(lng,lat){
  let [x,y]=elevationPixel(lng,lat,elevationZoom);
  let tile=useDetail?tiles.get((x>>8)+','+(y>>8)):null;
  if(!tile){[x,y]=elevationPixel(lng,lat,0);tile=fallback}
  if(!tile)return 0;
  const k=4*((y&255)*256+(x&255));
  return Math.max(0,tile[k]*256+tile[k+1]+tile[k+2]/256-32768);
 }
 const rawHeight=(x,y)=>{
  const px=Math.max(0,Math.min(width-1,Math.round(x)));
  const py=Math.max(0,Math.min(height-1,Math.round(y)));
  if(!rgba[(py*width+px)*4+3])return .015;
  const [lng,lat]=projection.invert([x,y]);
  const elevation=meters(lng,lat);
  const shore=[[-6,0],[6,0],[0,-6],[0,6]].some(([dx,dy])=>{
   const xx=Math.max(0,Math.min(width-1,px+dx)), yy=Math.max(0,Math.min(height-1,py+dy));
   return rgba[(yy*width+xx)*4+3]<128;
  });
  // A subdued vertical scale plus shoreline taper avoids the artificial cliff wall.
  return .021+(shore?.55:1)*.9*(1-Math.exp(-elevation/3200));
 };
 const heights=new Float32Array(grid*grid);
 for(let y=0;y<=steps;y++)for(let x=0;x<=steps;x++)heights[y*grid+x]=rawHeight(x*width/steps,y*height/steps);
 // Smooth within connected land only so the DEM neither makes spikes nor bridges across water.
 const softened=heights.slice();
 for(let y=1;y<steps;y++)for(let x=1;x<steps;x++){
  const i=y*grid+x;
  if(heights[i]<=.015)continue;
  let total=heights[i]*4,weight=4;
  for(const j of [i-1,i+1,i-grid,i+grid]){
   if(heights[j]>.015){total+=heights[j];weight++}
  }
  softened[i]=total/weight;
 }
 const heightAt=(x,y)=>{
  const u=Math.max(0,Math.min(steps-.0001,x/width*steps));
  const v=Math.max(0,Math.min(steps-.0001,y/height*steps));
  const a=u|0,b=v|0,fx=u-a,fy=v-b,i=b*grid+a;
  return (softened[i]*(1-fx)+softened[i+1]*fx)*(1-fy)+(softened[i+grid]*(1-fx)+softened[i+grid+1]*fx)*fy;
 };
 const scene=new T.Scene();
 scene.background=new T.Color(0xb1ccd0);
 const camera=new T.OrthographicCamera(-7.8,7.8,5.05,-5.05,.1,110);
 camera.position.set(.3,10.6,14.2);camera.lookAt(0,0,.45);
 camera.zoom=1.06;camera.updateProjectionMatrix();
 scene.add(new T.HemisphereLight(0xeaf4ff,0xb3a48d,1.48));
 const sunlight=new T.DirectionalLight(0xffe4b9,2.05);
 sunlight.position.set(-10,14,-7);sunlight.castShadow=true;
 Object.assign(sunlight.shadow.camera,{left:-10,right:10,top:10,bottom:-10,near:.3,far:40});
 sunlight.shadow.mapSize.set(2048,2048);
 sunlight.shadow.normalBias=.035;sunlight.shadow.bias=-.0003;sunlight.shadow.radius=3;
 scene.add(sunlight);
 const rippleMap=surfaceRipples(T);
 const water=new T.Mesh(new T.PlaneGeometry(65,65),new T.MeshStandardMaterial({
  color:0x1b5063,roughness:.35,metalness:.10,bumpMap:rippleMap,bumpScale:.036
 }));
 const glint=new T.DirectionalLight(0xd4e9f3,.7);
 glint.position.set(.5,9,-9);scene.add(glint);
 water.rotation.x=-Math.PI/2;water.receiveShadow=true;scene.add(water);
 const sheet=new T.PlaneGeometry(across,deep,steps,steps);sheet.rotateX(-Math.PI/2);
 const positions=sheet.attributes.position;
 for(let j=0;j<=steps;j++)for(let i=0;i<=steps;i++){
  const index=j*grid+i;
  positions.setY(index,softened[index]);
 }
 sheet.computeVertexNormals();
 const materialTexture=new T.CanvasTexture(graphic);materialTexture.colorSpace=T.SRGBColorSpace;
 const terrain=new T.Mesh(sheet,new T.MeshStandardMaterial({map:materialTexture,alphaTest:.43,roughness:.97}));
 terrain.castShadow=true;terrain.receiveShadow=true;scene.add(terrain);

 const projects=records.filter(a=>!/global ports sale|Safe Harbor Marinas|tunnel/i.test(a.name)&&a.sub!=='Tunnel');
 const labels=[];
 const landAt=(x,y)=>{
  if(x<0||y<0||x>=width||y>=height)return false;
  return rgba[(Math.floor(y)*width+Math.floor(x))*4+3]>230;
 };
 for(const asset of projects){
  let [x,y]=projection([asset.lon,asset.lat]);
  if(!(x>=0&&x<width&&y>=0&&y<height))continue;
  const marine=/^(Port|Marina)/i.test(asset.sub);
  if(marine||!landAt(x,y)){
   const shore=shorelineAnchor(x,y,landAt);
   // A port on reclaimed land the border map lacks stays at its own spot, at the water's edge.
   if(shore)[x,y]=shore;else if(!marine)continue;
  }
  const group=new T.Group();
  buildInfrastructure(T,asset,group);
  const angle=portFacing(x,y,rgba,width,height);
  group.rotation.y=marine?angle:/Airport|Rail|Metro/i.test(asset.sub)?angle+Math.PI/2:0;
  group.position.set((x/width-.5)*across,heightAt(x,y)+.018,(y/height-.5)*deep);
  const scale=projects.length>8?.55:projects.length>4?.7:.85;
  group.scale.setScalar(scale);
  scene.add(group);
  labels.push({name:asset.name,heat:asset.heat,point:new T.Vector3(group.position.x,group.position.y+.42*scale+.05,group.position.z)});
 }
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:false});
 try{
  renderer.setSize(1440,932,false);
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
  renderer.outputColorSpace=T.SRGBColorSpace;
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.96;
  renderer.render(scene,camera);
  const frame=new Image();frame.src=labelScene(renderer.domElement,camera,labels).toDataURL('image/webp',.92);
  frame.alt=feature.properties.name+' terrain and illustrative miniature infrastructure';
  return frame;
 }finally{
  scene.traverse(object=>{object.geometry?.dispose();object.material?.dispose();});
  materialTexture.dispose();
  rippleMap.dispose();
  renderer.dispose();renderer.forceContextLoss();
 }
}

function portFacing(x,y,rgba,width,height){
 let closest=Infinity, angle=0;
 for(let step=0;step<16;step++){
  const direction=step*Math.PI/8;
  for(let distance=3;distance<Math.min(closest,90);distance+=3){
   const px=Math.round(x+Math.sin(direction)*distance),py=Math.round(y+Math.cos(direction)*distance);
   if(px<0||py<0||px>=width||py>=height)break;
   if(!rgba[(py*width+px)*4+3]){angle=direction;closest=distance;break}
  }
 }
 return angle;
}

// Use a nearby mapped quay or coast for port artwork, without moving the tracked coordinates.
function shorelineAnchor(x,y,landAt){
 const directions=Array.from({length:16},(_,i)=>[Math.cos(i*Math.PI/8),Math.sin(i*Math.PI/8)]);
 for(let radius=0;radius<=72;radius+=2){
  for(const [dx,dy] of directions){
   const px=x+dx*radius,py=y+dy*radius;
   if(!landAt(px,py))continue;
   if(directions.some(([sx,sy])=>!landAt(px+sx*4,py+sy*4)))return [px,py];
  }
 }
 return null;
}

// Name each project on the finished picture, so a reader can match models to the report.
function labelScene(source,camera,labels){
 const W=source.width,H=source.height;
 const out=document.createElement('canvas');out.width=W;out.height=H;
 const ctx=out.getContext('2d');ctx.drawImage(source,0,0);
 const heat={hot:'#e0502b',neutral:'#a9b4b1',cold:'#2c74c9'};
 ctx.font='600 22px system-ui,-apple-system,Segoe UI,sans-serif';ctx.textBaseline='middle';
 const placed=[];
 const items=labels.map(l=>{const v=l.point.clone().project(camera);return {...l,x:(v.x+1)/2*W,y:(1-v.y)/2*H}})
  .filter(l=>l.x>0&&l.x<W&&l.y>0&&l.y<H).sort((a,b)=>a.y-b.y);
 for(const l of items){
  let text=l.name.length>34?l.name.slice(0,33)+'…':l.name;
  const w=ctx.measureText(text).width+38,h=36;
  let bx=Math.max(8,Math.min(W-w-8,l.x-w/2)),by=l.y-h-46;
  for(let tries=0;tries<12&&placed.some(p=>bx<p.x+p.w+6&&bx+w+6>p.x&&by<p.y+p.h+6&&by+h+6>p.y);tries++)by-=h+8;
  by=Math.max(8,by);
  placed.push({x:bx,y:by,w,h});
  ctx.strokeStyle='rgba(255,255,255,.95)';ctx.lineWidth=2.5;
  ctx.beginPath();ctx.moveTo(l.x,l.y);ctx.lineTo(Math.max(bx+12,Math.min(bx+w-12,l.x)),by+h);ctx.stroke();
  ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(l.x,l.y,6,0,Math.PI*2);ctx.fill();
  ctx.fillStyle=heat[l.heat]||heat.neutral;ctx.beginPath();ctx.arc(l.x,l.y,4,0,Math.PI*2);ctx.fill();
  ctx.shadowColor='rgba(0,0,0,.35)';ctx.shadowBlur=8;ctx.shadowOffsetY=2;
  ctx.fillStyle='rgba(18,34,40,.88)';ctx.beginPath();ctx.roundRect(bx,by,w,h,h/2);ctx.fill();
  ctx.shadowColor='transparent';
  ctx.fillStyle=heat[l.heat]||heat.neutral;ctx.beginPath();ctx.arc(bx+18,by+h/2,6,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#fff';ctx.fillText(text,bx+30,by+h/2+1);
 }
 return out;
}
