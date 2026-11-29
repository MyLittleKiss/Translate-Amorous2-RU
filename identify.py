import os, pathlib, struct
import UnityPy
p=pathlib.Path(os.environ['APPDATA'])/'Amorous2/game/Amorous2_Win64_v1.1.1/Amorous2_Data'
for filename, ids in [('level3',[63921,64019,64213]),('level16',[66881]),('sharedassets0.assets',[12780,12781])]:
    e=UnityPy.load(str(p/filename))
    for o in e.objects:
        if o.path_id not in ids: continue
        r=o.get_raw_data()
        print(filename,o.path_id,struct.unpack_from('<iq',r,16))
        try:
            f=o.parse_as_object(check_read=False)
            s=f.m_Script.deref_parse_as_object()
            print(s.m_ClassName,s.m_AssemblyName)
        except Exception as x: print(x)
