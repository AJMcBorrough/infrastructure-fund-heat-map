function buildInfrastructure(T, asset, group) {
 const color={steel:0x64777c,dark:0x283237,sand:0xb5a388,white:0xf6e8cc,red:0xb26042,blue:0x497481,yellow:0xe5ab53,glass:0x476576};
 const materials=new Map();
 function material(value){
  if(!materials.has(value))materials.set(value,new T.MeshStandardMaterial({color:value,roughness:.76}));
  return materials.get(value);
 }
 function mesh(geometry,value,x,y,z){
  const object=new T.Mesh(geometry,material(value));object.position.set(x,y,z);
  object.castShadow=true;object.receiveShadow=true;group.add(object);return object;
 }
 const box=(x,y,z,w,h,d,value)=>mesh(new T.BoxGeometry(w,h,d),value,x,y,z);
 const cylinder=(x,y,z,r,h,value,sides=12)=>mesh(new T.CylinderGeometry(r,r,h,sides),value,x,y,z);
 function beam(a,b,width,value){
  const p=new T.Vector3(...a),q=new T.Vector3(...b),mid=p.clone().add(q).multiplyScalar(.5);
  const bar=box(mid.x,mid.y,mid.z,width,p.distanceTo(q),width,value);
  bar.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),q.sub(p).normalize());
 }
 function train(){
  const curve=new T.CatmullRomCurve3([[-.96,0,-.35],[-.38,0,.02],[.25,0,.17],[.98,0,.06]].map(p=>new T.Vector3(...p)));
  for(let i=0;i<34;i++){
   const t=i/33,p=curve.getPoint(t),v=curve.getTangent(t);
   const angle=Math.atan2(-v.z,v.x);
   box(p.x,.012,p.z,.087,.024,.27,color.sand).rotation.y=angle;
   box(p.x,.041,p.z,.032,.022,.21,0x685144).rotation.y=angle;
  }
  for(const side of [-.072,.072]){
   const pts=curve.getPoints(54).map((p,i)=>{
    const v=curve.getTangent(i/54);return new T.Vector3(p.x-v.z*side,.056,p.z+v.x*side);
   });
   mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),54,.008,6,false),0xc4c7bd,0,0,0);
  }
  for(let i=0;i<6;i++){
   const t=.12+i*.145,p=curve.getPoint(t),v=curve.getTangent(t);
   const car=new T.Group();car.position.copy(p);car.rotation.y=Math.atan2(-v.z,v.x);
   const before=group.children.length;
   box(0,.075,0,.24,.045,.13,color.dark);
   box(0,.13,0,.235,.085,.12,i===0?color.yellow:0xaebfbd);
   box(0,.179,0,.212,.022,.108,0xdcd9c8);
   for(const side of [-1,1]){
    for(let k=0;k<4;k++)box(-.078+k*.052,.144,side*.061,.035,.025,.005,color.glass);
    for(const end of [-.075,.075]){
     const wheel=cylinder(end,.07,side*.062,.024,.014,color.dark,12);wheel.rotation.x=Math.PI/2;
    }
   }
   if(i===0){box(-.123,.12,0,.012,.029,.074,color.glass);box(-.128,.096,0,.01,.012,.05,0xffe9a3);}
   while(group.children.length>before)car.add(group.children[before]);
   group.add(car);
  }
 }
 function port(){
  box(0,.035,.08,1.18,.07,.41,0x9c9786);
  const hullShape=new T.Shape();
  hullShape.moveTo(-.49,-.12);hullShape.lineTo(.34,-.12);hullShape.lineTo(.53,0);
  hullShape.lineTo(.34,.12);hullShape.lineTo(-.49,.12);hullShape.closePath();
  const hull=mesh(new T.ExtrudeGeometry(hullShape,{depth:.07,bevelEnabled:true,bevelSize:.018,bevelThickness:.018,bevelSegments:2,steps:1}),0x253b49,.07,.075,.46);
  hull.rotation.x=-Math.PI/2;
  box(.05,.105,.46,.76,.025,.2,0xa24d35);
  box(-.32,.16,.46,.14,.15,.19,color.white);
  box(-.34,.219,.46,.062,.035,.195,color.glass);
  cylinder(-.37,.26,.46,.024,.075,color.dark);
  for(let i=0;i<6;i++)for(let j=0;j<2;j++){
   const v=[0xaf583c,0x456a76,0xe2a354,0x72887a][(i+j)%4];
   box(-.2+i*.105,.146,.414+j*.087,.088,.064,.069,v);
   if(i%3!==0)box(-.2+i*.105,.209,.414+j*.087,.087,.053,.068,v);
  }
  for(const x of [-.33,.29]){
   for(const dx of [-.08,.08])for(const z of [-.08,.22])beam([x+dx,.07,z],[x+dx,.43,z],.018,color.yellow);
   for(const dx of [-.08,.08])beam([x+dx,.43,-.14],[x+dx,.45,.58],.018,color.yellow);
   beam([x,.46,-.12],[x,.46,.57],.021,color.steel);
   beam([x,.45,.43],[x,.27,.43],.005,color.dark);
   box(x,.26,.43,.061,.012,.058,color.yellow);
   beam([x-.08,.1,.22],[x+.08,.43,.22],.012,color.yellow);
  }
  for(let i=0;i<7;i++)box(-.49+i*.145,.093,.23,.026,.046,.026,color.dark);
 }
 function airport(){
  box(0,.016,0,1.85,.033,.27,0x565c59);
  for(let i=0;i<13;i++)box(-.83+i*.137,.034,0,.073,.003,.012,color.white);
  for(const end of [-1,1])for(let i=0;i<5;i++)box(end*.85,.035,-.084+i*.042,.074,.003,.009,color.white);
  box(.25,.022,.29,1.05,.034,.30,0xb09d82);
  box(.29,.121,.40,.56,.18,.20,color.white);
  box(.29,.137,.291,.53,.09,.019,color.glass);
  box(.29,.224,.40,.60,.023,.24,0xb9b9a6);
  cylinder(.65,.156,.39,.032,.31,color.white);
  cylinder(.65,.32,.39,.058,.047,color.glass,8);
  const body=cylinder(-.2,.09,.24,.042,.37,color.white,14);body.rotation.z=Math.PI/2;
  const nose=mesh(new T.SphereGeometry(.043,12,8),color.white,-.378,.09,.24);nose.scale.x=1.8;
  const wing=box(-.19,.085,.24,.119,.018,.35,color.white);wing.rotation.y=.27;
  box(-.046,.13,.24,.068,.086,.017,color.red);
  for(const z of [.128,.349]){
   const jet=cylinder(-.205,.065,z,.022,.085,color.steel);jet.rotation.z=Math.PI/2;
  }
 }
 function hydro(){
  box(0,.022,-.18,.68,.044,.45,0x3d899b);
  for(let i=-3;i<=3;i++){
   const x=i*.086,z=.011+x*x*.35;
   box(x,.106,z,.087,.23,.066,0xb9ab89);
   box(x,.222,z,.086,.014,.072,color.white);
   if(i%2===0)box(x,.072,z+.05,.044,.099,.092,0xd4c7a5);
  }
  box(.28,.073,.21,.17,.146,.17,color.white);
  box(0,.02,.25,.23,.04,.45,0x65aabb);
 }
 function energy(){
  if(/wind/i.test(asset.name)){
   for(const [x,z] of [[-.29,0],[.04,-.18],[.34,.13]]){
    cylinder(x,.23,z,.015,.46,color.white);
    box(x,.47,z,.065,.035,.035,color.white);
    for(let a=0;a<3;a++){
     const angle=a*Math.PI*2/3;
     beam([x,.47,z+.026],[x+.145*Math.cos(angle),.47+.145*Math.sin(angle),z+.026],.012,color.white);
    }
   }
  }else if(/solar/i.test(asset.name)){
   for(let i=0;i<5;i++)for(let j=0;j<3;j++){
    const x=(i-2)*.125,z=(j-1)*.16;
    box(x,.039,z,.10,.012,.129,0x264a67).rotation.x=.29;
    box(x,.017,z,.014,.037,.015,color.steel);
   }
  }else{
   box(0,.095,0,.50,.19,.31,color.sand);
   box(0,.201,0,.53,.025,.34,color.steel);
   for(const x of [-.18,.18])cylinder(x,.19,-.16,.027,.38,color.white);
   for(let i=0;i<4;i++)box(-.17+i*.11,.11,.162,.064,.06,.012,color.glass);
  }
 }
 function road(){
  for(let i=0;i<9;i++){
   const x=-.58+i*.145;
   box(x,.085+x*x*.06,0,.148,.056,.26,color.dark);
   box(x,.115+x*x*.06,0,.074,.003,.012,color.white);
   if(i%2===0)for(const z of [-.092,.092])box(x,.045,z,.026,.09,.026,color.sand);
  }
  box(-.17,.143,.061,.093,.052,.05,color.red);
  box(.22,.151,-.067,.13,.061,.053,color.white);
 }
 function buildings(){
  for(const [x,z,w,h] of [[-.25,.02,.21,.21],[.02,-.09,.19,.31],[.25,.10,.20,.14]]){
   box(x,h/2,z,w,h,.17,color.white);
   box(x,h+.008,z,w+.016,.016,.184,color.steel);
   for(let y=.055;y<h;y+=.05)box(x,y,z+.087,w*.77,.023,.005,color.glass);
  }
 }
 function skyline(){
  box(0,.012,0,1.1,.024,.8,0x9a9a8e);
  const towers=[[-.36,-.18,.16,.62],[-.12,-.22,.18,.95],[.14,-.16,.15,.74],[.36,-.2,.14,.5],[-.3,.16,.18,.38],[-.02,.14,.2,.55],[.27,.16,.17,.42]];
  for(const [x,z,w,h] of towers){
   box(x,h/2+.024,z,w,h,w,h>.6?0xc9d3d6:color.white);
   for(let y=.07;y<h;y+=.07)box(x,y+.024,z+w/2+.003,w*.8,.03,.006,color.glass);
   box(x,h+.03,z,w*.7,.02,w*.7,color.steel);
  }
 }
 function gallery(){
  box(0,.012,0,.9,.024,.6,0xd8cfbd);
  box(0,.13,0,.62,.22,.36,0xf2ece0);
  box(0,.25,0,.68,.03,.42,0x2d3a40);
  for(const [x,c] of [[-.2,0xb8452e],[0,0xe0a83c],[.2,0x3f6e8c]])box(x,.13,.183,.13,.12,.008,c);
 }
 if(asset.cat==='re')skyline();
 else if(asset.cat==='art')gallery();
 else if(/Airport/i.test(asset.sub))airport();
 else if(/Rail|Metro/i.test(asset.sub))train();
 else if(/^(Port|Marina)/i.test(asset.sub))port();
 else if(/Hydro|Dam|Canal/i.test(asset.name+' '+asset.sub))hydro();
 else if(/Energy/i.test(asset.sub))energy();
 else if(/Road|Bridge|Tunnel/i.test(asset.sub))road();
 else buildings();
}
