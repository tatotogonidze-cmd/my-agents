import pathlib,subprocess as sp,sys
d=pathlib.Path(__file__).parent;out=d.parents[1]/'outputs/CombatDirector07'
path=out/'CombatDirector07.mp4'
cmd=['ffmpeg.exe','-nostdin','-loglevel','error','-y','-threads','1','-filter_threads','1','-f','rawvideo','-pix_fmt','bgr0','-s','1280x720','-r','30','-i','pipe:0','-an','-c:v','libx264','-threads','1','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
with sp.Popen(cmd,stdin=sp.PIPE,creationflags=sp.CREATE_NO_WINDOW) as enc:
 for cam,count in [(0,300),(1,144),(2,120),(3,138),(4,240)]:
  with sp.Popen([str(d/'view.exe'),str(cam),'0',str(count)],stdout=sp.PIPE,creationflags=sp.CREATE_NO_WINDOW) as r:
   for i in range(count):
    raw=r.stdout.read(1280*720*4)
    assert len(raw)==1280*720*4
    enc.stdin.write(raw)
   assert r.wait()==0
  print(cam,count,flush=True)
 enc.stdin.close()
 assert enc.wait()==0
print(path.stat().st_size)