from pathlib import Path
import bpy,json,sys
from mathutils import Vector,Matrix
from math import atan2
W=Path(__file__).resolve().parent;O=W.parent/'outputs'
score,s,x,y=json.loads((W/'calage_capture.json').read_text())
a=complex(176,4)/complex(107,8);b=complex(310,293)-a*complex(292,167)
def wp(xx,yy):
    ref=(complex(x+s*xx-1230,y+s*yy-1170))/2
    m=(ref-b)/a
    return Vector((0,-.013-(m.real-270)*.49/540,.127-(m.imag-270)*.49/540))
right=(wp(1,0)-wp(0,0)).normalized();up=(wp(0,0)-wp(0,1)).normalized()
cam=bpy.context.scene.camera;ctr=wp(515,351)
back=right.cross(up).normalized()
cam.matrix_world=Matrix.Translation(ctr+back*.72)@Matrix([right,up,back]).transposed().to_4x4()
cam.data.type='ORTHO';cam.data.ortho_scale=(wp(1030,0)-wp(0,0)).length
sc=bpy.context.scene;sc.render.resolution_x=1030;sc.render.resolution_y=702
small='rapide' in sys.argv;sc.render.resolution_percentage=50 if small else 100
sc.cycles.samples=5 if small else 28
sc.render.filepath=str(W/'compar_tempe.png' if small else O/'Vues'/'Profil_cale.png')
bpy.ops.render.render(write_still=True)
