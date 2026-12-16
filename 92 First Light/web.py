"""Make the web encode, poster and standalone soundtrack from the UHD cut."""
from pathlib import Path
import subprocess as sp,imageio_ffmpeg
root=Path(__file__).resolve().parent
a=root.parent/'docs'/'assets'
a.mkdir(exist_ok=True,parents=True)
f=imageio_ffmpeg.get_ffmpeg_exe()
def run(*args):
 sp.run([f,'-y','-loglevel','error','-xerror',*map(str,args)],check=True)
movie=root/'Vesper 200 - First Light 4K.mp4'
run('-i',root/'score.wav','-codec:a','libmp3lame','-b:a','256k','-metadata','title=First Light | Vesper 200','-metadata','artist=Vesper 200',a/'first-light.mp3')
run('-ss',2.7,'-i',movie,'-frames:v',1,'-vf','scale=1920:-1','-quality',94,a/'first-light.webp')
run('-i',movie,'-vf','scale=1920:-2:flags=lanczos','-c:v','libx264','-crf',19,'-preset','fast','-g',48,'-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',a/'first-light.mp4')
print([(p.name,p.stat().st_size) for p in a.glob('first-light*')])
