"""Audit the observed hierarchical internal Export layout; never add controls to leaves."""
import argparse
from pathlib import Path
from openpyxl import load_workbook, Workbook
from pipeline import sheet, sha

EXPECTED=("FY24/25 Q4","FY25/26 Q1","FY25/26 Q2","FY25/26 Q3","FY25/26 Q4","FY26/27 Q1","FY26/27 Q2","FY26/27 Q3")
def run(source,output):
    w=load_workbook(source,read_only=True,data_only=True)
    try: rows=list(w["Export"].values)
    finally: w.close()
    h=rows[1]; q=(h[3:10]+(h[11],))
    if q!=EXPECTED or rows[2][:3]!=("GEO","FORM FACTOR","PRODUCT") or rows[0][3:10]!=("Shipment",)*7 or rows[0][11]!="Short-Term Fcst":
        raise ValueError("Unrecognized period, schema or measure layout.")
    values=[]; controls={}; leaves={}; known=set()
    for i,r in enumerate(rows[3:],4):
        if len(r)<12 or not r[0]: continue
        geo,ff,model=r[:3]
        units=[*r[3:10],r[11]]
        if any(v is not None and not isinstance(v,(int,float)) for v in units): continue
        nums=[v if v is not None else 0 for v in units]
        if (r[10] or 0)!=sum(nums[:7]) or (r[12] or 0)!=nums[7] or (r[13] or 0)!=sum(nums):
            raise ValueError(f"Printed total mismatch on Export row {i}")
        if geo=="Total": k=("grand",None,None)
        elif ff=="Total": k=("geo",geo,None)
        elif model=="Total" and ff in ("SFF","TWR"): k=("ff",geo,ff)
        elif ff in ("SFF","TWR") and model:
            if (geo,ff,model) in known: raise ValueError(f"Duplicate leaf row {i}")
            known.add((geo,ff,model))
            leaves.setdefault((geo,ff),[]).append(nums)
            values.extend((geo,ff,model,q[j],"Actual" if j<7 else "Forecast",v,f"Export!{i}") for j,v in enumerate(units))
            continue
        else: raise ValueError(f"Unmapped row {i}: {r[:3]}")
        if k in controls: raise ValueError(f"Duplicate control {k}")
        controls[k]=(i,nums)
    def add(ss):return [sum(s[j] for s in ss) for j in range(8)]
    def test(label,v,b):
        if v!=b: raise ValueError(f"{label} mismatch: {v} != {b}")
        return [label,"PASS",sum(v[:7]),v[7]]
    checks=[]; aggs=[]
    for (g,f),ll in sorted(leaves.items()):
        checks.append(test(f"{g}/{f}",add(ll),controls[("ff",g,f)][1]))
    for (kind,g,f),(i,v) in controls.items():
        if kind!="geo":continue
        groups=[add(ll) for (gg,ff),ll in leaves.items() if gg==g]
        if groups: checks.append(test(g,add(groups),v))
        else: aggs.append([g,*v,f"Export!{i}"])
    grand=controls[("grand",None,None)][1]
    checks.append(test("Grand (GEO controls)",add([v for k,(_,v) in controls.items() if k[0]=="geo"]),grand))
    wb=Workbook();wb.remove(wb.active)
    sheet(wb,"Manifest",("Key","Value"),[("File",Path(source).name),("SHA256",sha(source)),("Grain","GEO / FF / Model / Fiscal quarter / Data type"),("Window","7 actual quarters plus forecast; not a 4Q YoY comparison")])
    sheet(wb,"Model fact",("GEO","FF","Model","Fiscal quarter","Type","Units","Source ref"),values)
    sheet(wb,"GEO aggregate only",("GEO",*q,"Source ref"),aggs)
    sheet(wb,"Controls",("Level","GEO","FF",*q,"Source ref"),([*k,*v,f"Export!{i}"] for k,(i,v) in controls.items()))
    sheet(wb,"Checks",("Scope","Result","Actual sum","Forecast sum"),checks)
    Path(output).parent.mkdir(parents=True,exist_ok=True);wb.save(output)
    print(f"PASS: {len(checks)} controls, actual={sum(grand[:7])}, forecast={grand[7]}")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input");p.add_argument("output");a=p.parse_args();run(a.input,a.output)
