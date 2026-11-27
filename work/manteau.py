# Dressing is restricted to the torso. The complete scan is kept in the blend.
from mathutils import Matrix
pin_a=-2.39
pivot=Vector((0,-.016,0))
bust_turn=radians(-40)
turn=Matrix.Rotation(bust_turn,3,'Z')
body_tree=BVHTree.FromPolygons([turn@(vv.co-pivot)+pivot for vv in scan.data.vertices],[list(poly.vertices) for poly in scan.data.polygons])
neck=scan.vertex_groups.new(name='Cou et tête • limite sous le vêtement')
for vv in scan.data.vertices:
    if vv.co.z>.098:neck.add([vv.index],1,'REPLACE')
cut=scan.modifiers.new('Présentation en buste • épaules couvertes','MASK');cut.vertex_group=neck.name
# Polylines in the A1 A6 reference crop, expressed in photograph pixels.
# These are centre lines of visible ridges and stop at the last readable point.
fold_lines=[
 [(196,488),(227,499),(272,505),(311,506),(346,501),(363,493),(372,481)],
 [(191,498),(220,514),(260,529),(309,542),(345,547),(376,542),(391,529),(398,513)],
 [(187,507),(215,529),(251,550),(296,569),(344,583),(389,586),(415,580),(424,571)],
 [(185,515),(209,542),(242,569),(284,596),(332,616),(378,623),(411,623),(432,617)],
 [(183,523),(203,558),(233,590),(271,622),(314,647),(361,660),(405,665),(446,662)],
 [(174,530),(189,568),(211,605),(243,642),(282,675),(318,695)],
 [(163,536),(169,578),(179,618),(199,660),(220,696)]]
# Compute a smooth Euclidean distance field around measured ridges at 1 px
# spacing. Only a low-relief interpretation is applied; the photograph supplies no depth.
fy,fx=np.mgrid[0:360,0:540];fx=fx+50;fy=fy+416
relief=np.zeros_like(fx,dtype=float)
for line in fold_lines:
    dist=np.full(fx.shape,1.e6)
    for (x1,y1),(x2,y2) in zip(line,line[1:]):
        dx=x2-x1;dy=y2-y1
        q=np.clip(((fx-x1)*dx+(fy-y1)*dy)/(dx*dx+dy*dy),0,1)
        dist=np.minimum(dist,(fx-x1-q*dx)**2+(fy-y1-q*dy)**2)
    relief+=np.exp(-dist/(7.0**2))
def cross_section(a,z):
    d=Vector((sin(a),-cos(a),0));org=Vector((0,-.016,z))
    p=body_tree.ray_cast(org+d*.40,-d,.6)[0]
    depth=(p-org).dot(d) if p is not None else .050
    back=.5-.5*cos(a-bust_turn)
    # A modest allowance under the neckline keeps the under-tunic against the shoulders.
    depth=max(.05+.023*max(0,min(1,(.123-z)/.09)),depth)
    return org+d*depth,d
def garment(a,t,mantle):
    gathered=(1+cos(a-pin_a))/2
    start=.117+.003*gathered-.018*max(cos(a-bust_turn),0)
    if not mantle:start-=.006
    z=start*(1-t)+.005*t
    p,d=cross_section(a,z)
    # Allowance for cloth; the under-tunic stays behind the mantle.
    p+=d*(.0026 if not mantle else .0064)
    if mantle:
        sx=247.5-1810*p.y;sy=692-1810*z
        ix=int(round(sx))-50;iy=int(round(sy))-416
        value=relief[iy,ix] if 0<=iy<360 and 0<=ix<540 else 0
        side=max(0,min(1,(-p.x+.015)/.055))
        fall=.0014*sin(9*a+2.1*t)*(.12+.88*t)
        p+=d*(.0043*value*side+fall)
        p.x-=.0017*value*side
    return p
def curtain_angle(s,t,mantle):
    if not mantle:return pin_a+s*pi*2
    gap=.026+1.04*(t**.73)
    return pin_a+gap+s*(2*pi-2*gap)
for mantle,mat,name in [(False,linen,'Tunique courte • épaule visible'),(True,wool,'Manteau ouvert • pans agrafés à droite')]:
    na=224;nt=112;v=[];f=[];uv=[]
    for j in range(nt+1):
        for i in range(na+1):
            t=j/nt;s=i/na;a=curtain_angle(s,t,mantle);v.append(garment(a,t,mantle));uv.append((15*s,3*t))
    for j in range(nt):
        for i in range(na):
            h=j*(na+1)+i;f.append((h,h+na+1,h+na+2,h+1))
    o=mesh(name,v,f,mat,cloth,uv)
    so=o.modifiers.new('Épaisseur du tissage','SOLIDIFY');so.thickness=.0016
    if mantle:
        # The turned edges follow the two open termini, not a circular collar.
        for s in [0,1]:
            pts=[garment(curtain_angle(s,j/nt,True),j/nt,True) for j in range(nt+1)]
            wire('Lisière du pan',pts,wool,.00074,cloth)
        pts=[garment(curtain_angle(i/na,.003,True),.003,True) for i in range(na+1)]
        wire('Retournement souple au cou',pts,wool,.0015,cloth)
    if not mantle:
        # Close the underside of the cropped display bust.
        vv=[garment(curtain_angle(i/na,1,False),1,False) for i in range(na)]
        mesh('Coupe inférieure de présentation',vv,[tuple(reversed(range(na)))],linen,cloth)
# Shallow irregular rosette, reconstructed from the photographed lobes. Pixel
# coordinates refer to the A1 A6 detail crop 1390,2040 to 1660,2280 at 2x.
p=garment(pin_a,.071,True)
n=Vector((-.92,.19,.30)).normalized()
u=Vector((0,-1,0));u=(u-n*u.dot(n)).normalized();v=n.cross(u).normalized()
p+=n*.0019
def rosepoint(x,y,h):
    return p+(x-250)*.000116*u+(222-y)*.000116*v+n*h
outline=[(81,184),(93,151),(119,131),(145,123),(156,91),(179,61),(203,48),(234,49),(257,59),(275,78),(298,88),(326,82),(354,91),(378,107),(394,133),(407,167),(415,201),(407,224),(389,249),(366,263),(375,281),(373,304),(358,327),(337,346),(307,353),(284,355),(266,374),(244,391),(216,398),(191,392),(171,377),(157,354),(158,333),(166,313),(147,311),(125,298),(106,280),(94,255),(85,225)]
def chaikin(points,it=3):
    arr=np.array(points,dtype=float)
    for j in range(it):
        nex=np.roll(arr,-1,axis=0);arr=np.stack((arr*.75+nex*.25,arr*.25+nex*.75),axis=1).reshape((-1,2))
    return arr
border=chaikin(outline);N=len(border);vv=[];ff=[]
for factor,height in [(0.92,-.0010),(.985,0),(1,.0008),(.995,.0017),(.94,.0023),(.71,.0029),(.39,.0032),(.025,.0033)]:
    for x,y in border:vv.append(rosepoint(247+(x-247)*factor,220+(y-220)*factor,height))
for j in range(7):
    for k in range(N):
        q=(k+1)%N;ff.append((j*N+k,(j+1)*N+k,(j+1)*N+q,j*N+q))
ff.extend((tuple(range(N)),tuple(reversed(range(7*N,8*N)))))
back=mesh('Fibule • contour polylobé relevé sur la cire',vv,ff,gold,jewel)
for lab,x,y,rx,ry,ang,height in [('Bossette principale',318,175,74,86,-.30,.0052),('Lobe supérieur',209,103,48,43,.33,.0023),('Lobe latéral',143,222,44,69,-.2,.0027),('Lobe inférieur',211,335,45,51,-.18,.0024),('Relief au pied de la bossette',316,299,41,34,.45,.0016)]:
    uu=u*cos(ang)+v*sin(ang);vv=-u*sin(ang)+v*cos(ang)
    oval(lab,rosepoint(x,y,0),uu,vv,n,rx*.000116,ry*.000116,[(1,.0023),(.93,.0027+height*.12),(.72,.0031+height*.53),(.43,.0031+height*.86),(.12,.0031+height)],gold,jewel,72)
wire('Ardillon • restitution du revers',[p-u*.012-n*.001,p-u*.006-n*.003,p+u*.013-n*.0014],darkgold,.00065,jewel)
for k in [-1,1]:
    wire('Charnière ou crochet du revers',[p+u*k*.011+v*cos(i*pi/14)*.0018-n*(.001+sin(i*pi/14)*.002) for i in range(15)],gold,.00065,jewel)
