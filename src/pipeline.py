"""Conservative IDC allocation and audit workbook. Input contracts: docs/schema.md."""
import argparse, csv, hashlib, math, json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

P = ("quarter", "segment", "geo", "pb", "vendor")
K = P + ("brand", "product_brand", "cpu_vendor", "cpu_brand")
F = K + ("form_factor",)
SEGMENTS = ("Consumer", "SMB", "REL")
TOL = 1e-4
OWN=json.loads((Path(__file__).resolve().parents[1]/"config/ownership.json").read_text())
def norm(v):
    return " ".join((v or "").split()).casefold()
BRANDS={norm(b):g for g,bs in OWN["product_brand"].items() for b in bs}
EXCLUDED={norm(v) for v in OWN["excluded_vendors"]}
def ownership(r):
    company,vendor,brand=map(norm,(r.get("company"),r["vendor"],r["product_brand"]))
    if company and company!="lenovo":
        return "Outside Lenovo",0,0
    group="Acquired" if vendor in EXCLUDED else BRANDS.get(brand,"Review")
    if not company:
        return "Unverified: "+group,None,None
    return group,r["units"],r["units"] if group=="BU" else 0


def near(a, b):
    return abs(a-b) <= TOL

def key(r, cols):
    return tuple(r[c] for c in cols)

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for buf in iter(lambda: f.read(1024*1024), b""):
            h.update(buf)
    return h.hexdigest()

def load(path, cols, has_gaming=False):
    found, refs, out = set(), set(), []
    fields = (*cols, "source_ref", "units") + (("gaming_units",) if has_gaming else ())
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            if any(not (row.get(c) or "").strip() for c in fields):
                raise ValueError(f"{path}:{i}: required field missing")
            r = {c: row[c].strip() for c in fields}
            if cols==F:r["company"]=(row.get("company") or "").strip()
            k = key(r, cols)+(r.get("company",""),)
            if k in found or r["source_ref"] in refs:
                raise ValueError(f"{path}:{i}: duplicate grain or source_ref: {k}")
            found.add(k); refs.add(r["source_ref"])
            for c in ("units", "gaming_units") if has_gaming else ("units",):
                r[c] = float(r[c])
                if not math.isfinite(r[c]) or r[c]<0:
                    raise ValueError(f"{path}:{i}: invalid {c}")
            if has_gaming and r["gaming_units"]>r["units"]:
                raise ValueError(f"{path}:{i}: gaming exceeds total")
            out.append(r)
    if not out:
        raise ValueError(f"{path}: no data rows")
    return out

def group(rows, cols):
    g=defaultdict(list)
    for r in rows: g[key(r,cols)].append(r)
    return g

def total(rows, c="units"):
    return math.fsum(r[c] for r in rows)

def allocate(fact, gaming):
    bk={key(r,K):r for r in gaming}
    ak, ap, bp = group(fact,K), group(fact,P), group(gaming,P)
    params=[]; checks=[]; issues=[]
    for p, aa in sorted(ap.items()):
        bb=bp.get(p,[]); av,bv=total(aa),total(bb)
        goal=total(bb,"gaming_units")
        pending=aa; known=0
        # A parent mismatch can make exact matches incompatible with the supplied parent
        # total. Keep all affected rows unclassified until coverage is reconciled.
        if bb and near(av,bv):
            pending=[]
            for kk in dict.fromkeys(key(r,K) for r in aa):
                rows=ak[kk]; b=bk.get(kk); a=total(rows)
                if b and b["units"] and a and near(a,b["units"]):
                    g=b["gaming_units"]/b["units"]
                    known += a*g
                    params.extend(make(r,"matched_allocation",g,b["gaming_units"],b["units"],kk,[b["source_ref"]]) for r in rows)
                else:
                    pending.extend(rows)
            den=total(pending); rem=goal-known
            if rem < -TOL or rem > den+TOL:
                raise ValueError(f"Matched Gaming vs parent incompatible: {p}")
            if den > TOL:
                n=min(den,max(0,rem))
                params.extend(make(r,"parent_fallback",n/den,n,den,p,[b["source_ref"] for b in bb]) for r in pending)
            else:
                params.extend(make(r,"unclassified") for r in pending)
        else:
            params.extend(make(r,"unclassified") for r in pending)
            issues.append([*p,"Gam_source_absent" if not bb else "Parent_totals_mismatch",av,bv])
        checks.append([*p,av,bv,goal,"matched" if bb and near(av,bv) else "unverified"])
    for p,bb in bp.items():
        if p not in ap: issues.append([*p,"Gaming_only_parent",0,total(bb)])
    for kk,b in bk.items():
        if kk not in ak: issues.append([*key(b,P),"Gaming_only_detail: "+b["source_ref"],0,b["units"]])
    for r in fact:
        if r["segment"] not in SEGMENTS: issues.append([*key(r,P),"Unmapped_segment: "+r["source_ref"],r["units"],None])
    alloc={r["source_ref"]:r for r in params}
    if len(alloc)!=len(fact): raise ValueError("Fact-to-allocation cardinality mismatch")
    for p,aa in ap.items():
        ss=[alloc[r["source_ref"]] for r in aa]
        vals=[total(ss,c) for c in ("gaming","non_gaming","unclassified")]
        if not near(total(aa),math.fsum(vals)): raise ValueError(f"Volume conservation failed {p}")
        if p in bp and near(total(aa),total(bp[p])) and not near(vals[0],total(bp[p],"gaming_units")):
            raise ValueError(f"Gaming conservation failed {p}")
    return alloc, checks, issues

def make(r,method,g=None,num=None,den=None,k=(),refs=()):
    units=r["units"]; gaming=0 if g is None else g*units
    return dict(source_ref=r["source_ref"],method=method,coefficient=g,numerator=num,denominator=den,
                match_key=" | ".join(k),parameter_refs=" | ".join(refs),
                gaming=gaming,non_gaming=0 if g is None else units-gaming,unclassified=units if g is None else 0)

def sheet(wb,title,head,rows):
    s=wb.create_sheet(title); s.append(list(head))
    for j,row in enumerate(rows,2):
        if j>1048576: raise ValueError(f"{title} exceeds the Excel row limit; shard source by period")
        if any(isinstance(v,str) and len(v)>32767 for v in row):
            raise ValueError(f"{title}: cell exceeds Excel text limit; externalize lineage")
        s.append(list(row))
        for c in s[j]:
            if c.data_type=="f": c.data_type="s"
    for c in s[1]:
        c.font=Font(name="Arial",bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="263654")
    s.freeze_panes="B2"; s.auto_filter.ref=s.dimensions
    for i,c in enumerate(s[1],1):
        s.column_dimensions[get_column_letter(i)].width=max(13,min(42,len(str(c.value))+5))

def windows(end=None):
    if end:
        import re
        if not re.fullmatch(r"[0-9]{4}Q[1-4]",end): raise ValueError("Expected YYYYQn")
        last=int(end[:4])*4+int(end[-1])-1
        qs=[f"{i//4}Q{i%4+1}" for i in range(last-7,last+1)]
        return qs[:4],qs[4:]
    cfg=json.loads((Path(__file__).parents[1]/"config/metrics.json").read_text())["idc_2026q3"]
    a,b=cfg["prior_4q"],cfg["latest_4q"]
    def num(q):
        y,k=q.split("Q"); k=int(k)
        if not 1<=k<=4: raise ValueError(f"Invalid quarter {q}")
        return 4*int(y)+k
    ns=[num(q) for q in a+b]
    if len(a)!=4 or len(b)!=4 or ns!=list(range(ns[0],ns[0]+8)):
        raise ValueError("IDC latest and prior 4Q must be eight consecutive quarters")
    return a,b

def write(fact,gaming,output,manifest,end=None):
    a,checks,issues=allocate(fact,gaming); output=Path(output); output.mkdir(parents=True,exist_ok=True)
    ph=("source_ref","method","coefficient","numerator","denominator","match_key","parameter_refs","gaming","non_gaming","unclassified")
    def emit(rows, name, full=False):
        wb=Workbook(); wb.remove(wb.active)
        sheet(wb,"Manifest",["Key","Value"],[*manifest,("Ownership rules",OWN["version"]),("Scope",name),("Base units",total(rows)),("Allocation policy","Unverified source coverage is unclassified")])
        sheet(wb,"Fact",[*F,"company","source_ref","units"],((*key(r,F),r.get("company",""),r["source_ref"],r["units"]) for r in rows))
        sheet(wb,"Coefficients",ph,(key(a[r["source_ref"]],ph) for r in rows))
        sheet(wb,"Analysis",[*F,"company","ownership","lenovo_group_units","bu_units","source_ref","units","method","coefficient","gaming","non_gaming","unclassified"],
              ((*key(r,F),r.get("company",""),*ownership(r),r["source_ref"],r["units"],*key(a[r["source_ref"]],("method","coefficient","gaming","non_gaming","unclassified"))) for r in rows))
        summary=defaultdict(float)
        for r in rows:
            bucket=ownership(r)[0]
            summary[(*key(r,("quarter","segment","geo","form_factor")),bucket,r["vendor"],r["product_brand"])]+=r["units"]
        sheet(wb,"Ownership",["quarter","segment","geo","form_factor","ownership","vendor","product_brand","units"],
              ((*k,v) for k,v in sorted(summary.items())))
        pkeys=set(group(rows,P))
        sheet(wb,"Checks",[*P,"fact_units","gaming_source_units","gaming_target","coverage"],(r for r in checks if full or tuple(r[:len(P)]) in pkeys))
        sheet(wb,"Exceptions",[*P,"issue","fact_units","gaming_source_units"],(r for r in issues if full or tuple(r[:len(P)]) in pkeys))
        gh=("segment","quarter","geo","form_factor","pb")
        ms=[]
        for g, rr in sorted(group(rows,gh).items()):
            aa=[a[r["source_ref"]] for r in rr]
            vals=[total(aa,c) for c in ("gaming","non_gaming","unclassified")]
            ms.append(["IDC:"+"|".join(g),*g,total(rr),*vals])
        sheet(wb,"Metrics",["metric_id",*gh,"all_units","gaming_units","non_gaming_units","unclassified_units"],ms)
        earlier,latest=windows(end)
        qs=earlier+latest
        roll=[]
        slice_cols=("segment","geo","form_factor","pb")
        for g, rr in sorted(group(rows,slice_cols).items()):
            by=group(rr,("quarter",))
            # Absence in a sparse normalized file is not proof of zero units.
            trend=[total(by[(q,)]) if (q,) in by else None for q in qs]
            old=sum(trend[:4]) if None not in trend[:4] else None
            new=sum(trend[4:]) if None not in trend[4:] else None
            delta=None if old is None or new is None else new-old
            roll.append(["IDC4Q:"+"|".join(g),*g,*trend,old,new,delta,delta/old if delta is not None and old else None])
        sheet(wb,"Windows",["metric_id",*slice_cols,*qs,"prior_4q","latest_4q","delta_units","yoy_fraction"],roll)
        wb.save(output/f"{name}.xlsx")
    emit(fact,"IDC_Master",True)
    for segment in SEGMENTS:
        emit([r for r in fact if r["segment"]==segment],segment)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fact",type=Path);p.add_argument("gaming",type=Path);p.add_argument("output",type=Path)
    ns=p.parse_args()
    facts=load(ns.fact,F); gaming=load(ns.gaming,K,True)
    write(facts,gaming,ns.output,[("Run timestamp UTC",datetime.now(timezone.utc).isoformat()),("Rules","0.1.0"),
        ("Fact file",ns.fact.name),("Fact SHA256",sha(ns.fact)),("Gaming file",ns.gaming.name),("Gaming SHA256",sha(ns.gaming))])

if __name__=="__main__": main()
