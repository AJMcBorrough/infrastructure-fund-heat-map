const miniatureElevationTiles=new Map();

function elevationTile(x,y,zoom){
 const key=zoom+'/'+x+'/'+y;
 if(!miniatureElevationTiles.has(key)){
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
 const width=960,height=620,across=14,deep=9.1;
 const [lon,lat]=d3.geoCentroid(feature);
 const framing=feature.properties.name==='Australia'&&feature.geometry.type==='MultiPolygon'
  ?{type:'MultiPolygon',coordinates:feature.geometry.coordinates.filter(coordinates=>d3.geoArea({type:'Polygon',coordinates})>.001)}
  :feature;
 const projection=d3.geoAzimuthalEqualArea().rotate([-lon,-lat]).clipAngle(88)
  .fitExtent([[105,58],[855,562]],framing);
 const graphic=document.createElement('canvas');graphic.width=width;graphic.height=height;
 const brush=graphic.getContext('2d',{willReadFrequently:true});
 const path=d3.geoPath(projection);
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
  const r=data[k],g=data[k+1],b=data[k+2];
  const wet=b>r+28&&g>r+15;
  const shade=area[i+3]?1:.78;
  const grain=(((x*131+y*97)%19)-9)*.58;
  const arid=r>g*1.12&&g>b*1.10;
  const red=arid?r*.97:r*.94;
  const green=arid?g*.84:g*.96;
  const blue=arid?b*.68:b*.89;
  rgba[i]=(wet?128:red)*shade+grain;
  rgba[i+1]=(wet?140:green)*shade+grain;
  rgba[i+2]=(wet?103:blue)*shade+grain;
 }
 brush.putImageData(raster,0,0);
 // Keep the high-contrast outline inside the land mask, including at the coast.
 brush.save();
 brush.clip(land);
 brush.lineJoin='round';
 brush.strokeStyle='#283d36';brush.lineWidth=5;brush.stroke(outline);
 brush.strokeStyle='#fff1c6';brush.lineWidth=2.15;brush.stroke(outline);
 brush.restore();

 const steps=144, grid=steps+1;
 const tilePositions=[];
 const samples=new Array(grid*grid);
 for(let j=0;j<=steps;j++)for(let i=0;i<=steps;i++){
  const x=i*width/steps,y=j*height/steps, offset=j*grid+i;
  const pixel=(Math.min(height-1,Math.floor(y))*width+Math.min(width-1,Math.floor(x)))*4;
  if(!rgba[pixel+3])continue;
  const coordinate=projection.invert([x,y]);
  if(coordinate.every(Number.isFinite)){samples[offset]=coordinate;if(i%6===0&&j%6===0)tilePositions.push(coordinate)}
 }
 let zoom=4;
 let tileKeys;
 function keysAt(level){
  const keys=new Set();
  for(const [lng,lat] of tilePositions){const [x,y]=elevationPixel(lng,lat,level);keys.add((x>>8)+','+(y>>8))}
  return keys;
 }
 for(;zoom>0;zoom--){tileKeys=keysAt(zoom);if(tileKeys.size<=12)break}
 tileKeys=keysAt(zoom);
 const tiles=new Map(await Promise.all([...tileKeys].map(async key=>{
  const [x,y]=key.split(',').map(Number);return [key,await elevationTile(x,y,zoom)];
 })));
 const fallback=await elevationTile(0,0,0);
 function meters(lng,lat){
  let [x,y]=elevationPixel(lng,lat,zoom);
  let tile=tiles.get((x>>8)+','+(y>>8));
  if(!tile){[x,y]=elevationPixel(lng,lat,0);tile=fallback}
  if(!tile)return 0;
  const k=4*((y&255)*256+(x&255));
  return Math.max(0,tile[k]*256+tile[k+1]+tile[k+2]/256-32768);
 }
 const heightAt=(x,y)=>{
  const px=Math.max(0,Math.min(width-1,Math.round(x)));
  const py=Math.max(0,Math.min(height-1,Math.round(y)));
  if(!rgba[(py*width+px)*4+3])return .015;
  const [lng,lat]=projection.invert([x,y]);
  return .055+Math.min(1.42,Math.pow(meters(lng,lat)/4200,.73)*1.32);
 };
 const scene=new T.Scene();
 scene.background=new T.Color(0xb1ccd0);
 const camera=new T.OrthographicCamera(-7.8,7.8,5.05,-5.05,.1,110);
 camera.position.set(.48,14.5,11.9);camera.lookAt(0,0,.16);
 if(feature.properties.name==='Australia'){camera.zoom=1.29;camera.updateProjectionMatrix();}
 scene.add(new T.HemisphereLight(0xf4f2e7,0x9b9e92,1.52));
 const sunlight=new T.DirectionalLight(0xffe8bd,2.45);
 sunlight.position.set(-8,14,-4);sunlight.castShadow=true;
 Object.assign(sunlight.shadow.camera,{left:-10,right:10,top:10,bottom:-10,near:.3,far:40});
 sunlight.shadow.mapSize.set(2048,2048);
 sunlight.shadow.normalBias=.035;sunlight.shadow.bias=-.0003;sunlight.shadow.radius=3;
 scene.add(sunlight);
 const water=new T.Mesh(new T.PlaneGeometry(80,80),new T.MeshStandardMaterial({color:0x51889a,roughness:.51,metalness:.08}));
 water.rotation.x=-Math.PI/2;water.receiveShadow=true;scene.add(water);
 const sheet=new T.PlaneGeometry(across,deep,steps,steps);sheet.rotateX(-Math.PI/2);
 const positions=sheet.attributes.position;
 for(let j=0;j<=steps;j++)for(let i=0;i<=steps;i++){
  const index=j*grid+i;
  positions.setY(index,samples[index]?heightAt(i*width/steps,j*height/steps):.009);
 }
 sheet.computeVertexNormals();
 const materialTexture=new T.CanvasTexture(graphic);materialTexture.colorSpace=T.SRGBColorSpace;
 const terrain=new T.Mesh(sheet,new T.MeshStandardMaterial({map:materialTexture,alphaTest:.43,roughness:.97}));
 terrain.castShadow=true;terrain.receiveShadow=true;scene.add(terrain);

 // Canopy clusters are illustrated and only placed on mapped vegetated land.
 const treeGeometry=new T.IcosahedronGeometry(.048,1);
 const treeMaterial=new T.MeshStandardMaterial({color:0x71854f,roughness:1});
 const trees=new T.InstancedMesh(treeGeometry,treeMaterial,1400);
 trees.castShadow=true;trees.receiveShadow=true;
 const dummy=new T.Object3D(), treeColor=new T.Color();
 let seed=3923;
 const random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
 let count=0;
 for(let i=0;i<7000&&count<1400;i++){
  const x=Math.floor(random()*width),y=Math.floor(random()*height),k=(y*width+x)*4;
  if(area[k+3]<200||rgba[k+3]<240||rgba[k+1]<rgba[k]*1.025||rgba[k+1]<rgba[k+2]*1.07)continue;
  const size=.6+random()*.9;
  dummy.position.set((x/width-.5)*across,heightAt(x,y)+size*.033,(y/height-.5)*deep);
  dummy.scale.set(size,size*(.8+random()*.9),size);dummy.rotation.y=random()*6;dummy.updateMatrix();
  trees.setMatrixAt(count,dummy.matrix);trees.setColorAt(count,treeColor.setHSL(.18+random()*.065,.22+random()*.22,.23+random()*.14));count++;
 }
 trees.count=count;scene.add(trees);

 const projects=records.filter(a=>a.cat==='infra'&&!/global ports sale|Safe Harbor Marinas|tunnel/i.test(a.name)&&a.sub!=='Tunnel');
 const landAt=(x,y)=>{
  if(x<0||y<0||x>=width||y>=height)return false;
  return rgba[(Math.floor(y)*width+Math.floor(x))*4+3]>230;
 };
 for(const asset of projects){
  let [x,y]=projection([asset.lon,asset.lat]);
  if(!(x>=0&&x<width&&y>=0&&y<height))continue;
  const marine=/^(Port|Marina)/i.test(asset.sub);
  if(marine){
   const shore=shorelineAnchor(x,y,landAt);
   if(!shore)continue;
   [x,y]=shore;
  }else if(!landAt(x,y))continue;
  const group=new T.Group();
  buildInfrastructure(T,asset,group);
  const angle=portFacing(x,y,rgba,width,height);
  group.rotation.y=marine?angle:/Airport|Rail|Metro/i.test(asset.sub)?angle+Math.PI/2:0;
  group.position.set((x/width-.5)*across,heightAt(x,y)+.018,(y/height-.5)*deep);
  const pixelsPerKm=projection.scale()/6371;
  let scale=Math.max(.16,Math.min(.47,pixelsPerKm*.42));
  if(!marine){
   const bounds=new T.Box3().setFromObject(group);
   const edgeX=Math.max(group.position.x-bounds.min.x,bounds.max.x-group.position.x)*width/across;
   const edgeY=Math.max(group.position.z-bounds.min.z,bounds.max.z-group.position.z)*height/deep;
   const footprintFits=value=>[-1,0,1].every(dx=>[-1,0,1].every(dy=>landAt(x+dx*edgeX*value,y+dy*edgeY*value)));
   while(scale>=.07&&!footprintFits(scale))scale*=.75;
   if(scale<.07){
    group.traverse(object=>{object.geometry?.dispose();object.material?.dispose();});
    continue;
   }
  }
  group.scale.setScalar(scale);
  scene.add(group);
 }
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:false});
 try{
  renderer.setSize(1440,932,false);
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
  renderer.outputColorSpace=T.SRGBColorSpace;
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.96;
  renderer.render(scene,camera);
  const frame=new Image();frame.src=renderer.domElement.toDataURL('image/webp',.92);
  frame.alt=feature.properties.name+' terrain and illustrative miniature infrastructure';
  return frame;
 }finally{
  scene.traverse(object=>{object.geometry?.dispose();object.material?.dispose();});
  materialTexture.dispose();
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
 for(let radius=0;radius<=18;radius+=2){
  for(const [dx,dy] of directions){
   const px=x+dx*radius,py=y+dy*radius;
   if(!landAt(px,py))continue;
   if(directions.some(([sx,sy])=>!landAt(px+sx*4,py+sy*4)))return [px,py];
  }
 }
 return null;
}
