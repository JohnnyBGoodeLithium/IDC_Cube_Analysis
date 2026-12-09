"""Build fictional Excel inputs locally, run the importer and check the result."""
from pathlib import Path
import json,sys,tempfile
from openpyxl import Workbook,load_workbook
from import_idc import run
from pipeline import windows
def demo(base):
    base.mkdir(parents=True,exist_ok=True)
    cfg=json.loads((Path(__file__).resolve().parents[1]/'config/idc.mapping.example.json').read_text())
    for role in ('fact','gaming'):
        c=cfg[role];c.update(release='Synthetic',leaf_only_confirmed=True,control_units=800)
        if role=='gaming':c['control_gaming_units']=240
        w=Workbook();s=w.active;s.title='Detail';s.append(list(c['columns'].values()))
        for q in sum(windows(cfg['end']),[]):
            v=[q,'Consumer','North America','Native A','Demo OEM','Brand','Line','Processor','Series']
            if role=='fact':
                v.insert(4,'Demo Company');s.append(v+['Tower DT',60]);s.append(v+['Small DT',40])
            else:s.append(v+[100,30])
        w.save(base/c['file'])
    path=base/'mapping.json';path.write_text(json.dumps(cfg,indent=2))
    run(path,base/'result')
    w=load_workbook(base/'result/Consumer.xlsx',read_only=True)
    assert [r[-3:] for r in list(w['Analysis'].values)[1:3]]==[(18,42,0),(12,28,0)]
    assert sum(r[-3] for r in list(w['Windows'].values)[1:])==400
    w.close()
if __name__=='__main__':
    demo(Path(sys.argv[1]) if len(sys.argv)>1 else Path(tempfile.mkdtemp()))
