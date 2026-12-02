"""the world size of one rig48 model unit (build.py's UNIT), without bpy, for code that needs it before a build"""
import rig
def UNIT_OF(B=None):
    F, J = rig.frames(rig.ADULT, rig.pose())
    return 2.4 / (J['head'][1] + 4.1)
