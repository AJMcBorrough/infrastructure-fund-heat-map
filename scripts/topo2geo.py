import json,sys
d=json.load(open(sys.argv[1]))
sx,sy=d['transform']['scale'];tx,ty=d['transform']['translate']
arcs=[]
for a in d['arcs']:
    x=y=0;pts=[]
    for dx,dy in a:
        x+=dx;y+=dy;pts.append([round(x*sx+tx,2),round(y*sy+ty,2)])
    arcs.append(pts)
def ring(r):
    pts=[]
    for i in r:
        a=arcs[i] if i>=0 else arcs[~i][::-1]
        pts+= a if not pts else a[1:]
    return pts
fs=[]
for g in d['objects']['countries']['geometries']:
    if g['type']=='Polygon': geom={'type':'Polygon','coordinates':[ring(r) for r in g['arcs']]}
    elif g['type']=='MultiPolygon': geom={'type':'MultiPolygon','coordinates':[[ring(r) for r in p] for p in g['arcs']]}
    else: continue
    fs.append({'type':'Feature','properties':{'name':g['properties']['name']},'geometry':geom})
json.dump({'type':'FeatureCollection','features':fs},open(sys.argv[2],'w'),separators=(',',':'))
