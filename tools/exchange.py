from pathlib import Path
import json,subprocess as sp,tempfile,csv
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
d=json.loads((Path(tempfile.gettempdir())/'Vesper200-review/model.json').read_bytes())
dest=Path(d['paths']['V200']).parent/'80 STEP';dest.mkdir(exist_ok=True)
with (dest/'Exchange check.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Part','SolidCraft volume mm3','Open CASCADE volume mm3','Relative error','Valid BRep'])
 for id in ['C11','C12','C13','C40','T11','T13','T14','T15','B16','S21','S22','S26','C22','E12']:
  p=Path(d['paths'][id]);file=dest/(p.stem+'.step')
  m=json.loads(sp.check_output(['solidcraft-cli','run','--in',str(p),'--out',str(file)]))
  v=m['total']['volume_mm3']
  reader=STEPControl_Reader();assert reader.ReadFile(str(file))==IFSelect_RetDone;reader.TransferRoots();body=reader.OneShape()
  props=GProp_GProps();BRepGProp.VolumeProperties_s(body,props)
  v2=props.Mass();good=BRepCheck_Analyzer(body).IsValid()
  w.writerow([id,v,v2,abs(v-v2)/v,good]);print(id,round(abs(v-v2)/v,7),good)

