"""Local importer for flat, leaf-only IDC Excel exports."""
import argparse, csv, json, re
from collections import defaultdict
from pathlib import Path
from openpyxl import load_workbook
import pipeline as p

def scan(path):
    w=load_workbook(path,read_only=True,data_only=True)
    try:
        for s in w:
            print(s.title,s.max_row,s.max_column)
            for i,row in enumerate(s.iter_rows(max_row=8,max_col=min(s.max_column or 25,25),values_only=True),1):
                print(i,str(row)[:450])
    finally:w.close()

def dump(path,fields,rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        d=csv.DictWriter(f,fieldnames=fields);d.writeheader();d.writerows(rows)

def convert(base,c,role,out):
    src=base/c['file'];w=load_workbook(src,read_only=True,data_only=False)
    dims=p.F if role=='fact' else p.K
    measures=['units']+(['gaming_units'] if role=='gaming' else [])
    if role=="fact" and "company" in c["columns"]:dims=(*dims,"company")
    fields=list(dims)+measures
    cols=c['columns']; groups={};trace=[]
    if not c.get('leaf_only_confirmed') or not c.get('release'):raise ValueError(f'{role}: confirm release and leaf-only scope in mapping')
    try:
        s=w[c['sheet']];it=s.iter_rows(min_row=c['header'],values_only=True)
        h=[str(v).strip() for v in next(it)]
        if any(h.count(cols[k])!=1 for k in fields) or len(set(cols[k] for k in fields))!=len(fields):raise ValueError(f'{role}: missing, reused or duplicate mapped header')
        ix={k:h.index(cols[k]) for k in fields}
        for i,row in enumerate(it,c['header']+1):
            if all(v is None for v in row):continue
            ref=f'{src.name}#{s.title}!{i}';r={}
            for k,j in ix.items():
                v='' if row[j] is None else str(row[j]).strip()
                if not v or v.startswith('=') or v.casefold() in ('total','grand total','subtotal','总计','合计','小计'):raise ValueError(f'{ref}: check {k}, use leaf values only')
                m=c.get('aliases',{}).get(k,{})
                v=m.get(v,v)
                if k=='segment':v=next((a for a,b in CFG['segments'].items() if v in b),v)
                if k in measures:
                    v=float(v)
                    if not p.math.isfinite(v) or v<0:raise ValueError(ref)
                r[k]=v
            if r['segment'] not in p.SEGMENTS or r['geo'] not in CFG['row_geos']+['PRC'] or not re.fullmatch(r'\d{4}Q[1-4]',r['quarter']) or r.get('form_factor','Small DT') not in ('Small DT','Tower DT'):raise ValueError(f'{ref}: check segment/GEO/quarter/FF or filter scope')
            if r.get('gaming_units',0)>r['units']:raise ValueError(ref)
            k=p.key(r,dims)
            if k not in groups:groups[k]={**dict(zip(dims,k)),**dict.fromkeys(measures,0),'source_ref':f'{role}:{len(groups)+1}'}
            g=groups[k]
            for m in measures:g[m]+=r[m]
            trace.append(dict(source_ref=g['source_ref'],original=ref,**{m:r[m] for m in measures}))
    finally:w.close()
    dump(out/(role+'.csv'),fields+['source_ref'],groups.values())
    dump(out/(role+'_lineage.csv'),['source_ref','original',*measures],trace)
    if not p.near(p.total(trace),float(c['control_units'])):raise ValueError(f'{role}: independent scope total mismatch')
    if role=='gaming' and not p.near(p.total(trace,'gaming_units'),float(c['control_gaming_units'])):raise ValueError('Gaming control mismatch')
    return p.load(out/(role+'.csv'),dims,role=='gaming')

CFG=json.loads((Path(__file__).resolve().parents[1]/'config/metrics.json').read_text())
def run(mapping,out):
    cfg=json.loads(mapping.read_text(encoding='utf-8-sig'));out.mkdir(parents=True,exist_ok=False)
    (out/'INCOMPLETE').touch()
    if cfg.get('gaming') and cfg['gaming']['release']!=cfg['fact']['release']:raise ValueError('Release mismatch')
    manifest=[('Mapping SHA256',p.sha(mapping)),('Release',cfg['fact']['release']),('End quarter',cfg['end']),('Gaming supplied',bool(cfg.get('gaming')))]
    data={}
    for role in ['fact','gaming']:
        c=cfg.get(role)
        if not c:continue
        data[role]=convert(mapping.parent,c,role,out)
        manifest.append((role+' Excel SHA256',p.sha(mapping.parent/c['file'])))
    (out/'mapping.json').write_bytes(mapping.read_bytes())
    p.write(data['fact'],data.get('gaming',[]),out,manifest,cfg['end'])
    (out/'INCOMPLETE').unlink()
    print('Generated for review. Check Exceptions, coverage and missing quarters before use:',out)
if __name__=='__main__':
    x=argparse.ArgumentParser();sub=x.add_subparsers(dest='cmd',required=True)
    sub.add_parser('inspect').add_argument('file',type=Path)
    r=sub.add_parser('run');r.add_argument('mapping',type=Path);r.add_argument('out',type=Path)
    a=x.parse_args()
    if a.cmd=='inspect':scan(a.file)
    else:run(a.mapping,a.out)
