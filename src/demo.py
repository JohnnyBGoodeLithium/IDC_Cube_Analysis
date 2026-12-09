"""Generate safe synthetic inputs, workbooks, and a branded editable sample slide."""
import csv,json
from pathlib import Path
from pptx import Presentation
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.dml.color import RGBColor
from pptx.util import Inches,Pt
from pipeline import F,K,load,write,windows

ROOT=Path(__file__).parents[1]
OUT=ROOT/"out"/"demo"
def dump(path,fields,rows):
    with path.open("w",encoding="utf-8-sig",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=fields);w.writeheader();w.writerows(rows)

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    ff=[];gg=[]; trail=[]
    for qi,q in enumerate(sum(windows(),[])):
        for i,s in enumerate(("Consumer","SMB","REL")):
            for j,g in enumerate(("NA","EMEA","Rest of APJ")):
                base=dict(quarter=q,segment=s,geo=g,pb="500–1,199",vendor="Fictional Vendor",brand="Demo",product_brand="Demo Line",cpu_vendor="Intel",cpu_brand="Demo CPU")
                a=50+2*qi+i+j;b=30+qi+i+j;n=len(gg)
                ff.extend([dict(base,source_ref=f"SYN-FF!{2+n*2}",form_factor="Tower DT",units=a),
                           dict(base,source_ref=f"SYN-FF!{3+n*2}",form_factor="Small DT",units=b)])
                gg.append(dict(base,source_ref=f"SYN-GAM!{2+n}",units=a+b,gaming_units=(a+b)*.2))
                if s=="Consumer": trail.append((q,a,b))
    dump(OUT/"synthetic_fact.csv",[*F,"source_ref","units"],ff)
    dump(OUT/"synthetic_gaming.csv",[*K,"source_ref","units","gaming_units"],gg)
    write(load(OUT/"synthetic_fact.csv",F),load(OUT/"synthetic_gaming.csv",K,True),OUT,[("Data","SYNTHETIC"),("Rules","0.1.0")])
    tokens=json.loads((ROOT/"config/design.tokens.json").read_text())
    def rgb(h):return RGBColor.from_string(h.removeprefix("#"))
    p=Presentation();p.slide_width=Inches(13.33333);p.slide_height=Inches(7.5);s=p.slides.add_slide(p.slide_layouts[6])
    col=tokens["color"]
    def txt(x,y,ww,h,label,sz,c="headline",bold=False):
        box=s.shapes.add_textbox(Inches(x/96), Inches(y/96), Inches(ww/96), Inches(h/96))
        tf=box.text_frame;tf.margin_left=tf.margin_right=Pt(0);tf.margin_top=tf.margin_bottom=Pt(0)
        q=tf.paragraphs[0];q.text=label;q.font.name=tokens["font"]["family"];q.font.size=Pt(sz*.75);q.font.bold=bold;q.font.color.rgb=rgb(col[c])
    txt(44,23,1080,25,"TDT ANALYTICS   /   SYNTHETIC EXAMPLE",14,"accent",True)
    txt(44,48,1170,56,"SFF volume rises across the synthetic 8Q window",36,bold=True)
    txt(44,111,1180,25,"Three GEOs, all brands in this sample. Editable charts and an auditable 4Q comparison.",16,"muted")
    c=ChartData(); qs=sum(windows(),[]);c.categories=qs
    allq=[(sum(a for x,a,b in trail if x==q),sum(b for x,a,b in trail if x==q)) for q in qs]
    c.add_series("Tower DT", [a for a,b in allq]);c.add_series("Small DT", [b for a,b in allq])
    ch=s.shapes.add_chart(XL_CHART_TYPE.AREA_STACKED,Inches(.46),Inches(1.62),Inches(12.4),Inches(2.55),c).chart
    ch.has_legend=True
    for series,h in zip(ch.series,["A8C5E4","A9D4C6"]):
        series.format.fill.solid(); series.format.fill.fore_color.rgb=rgb(h)
    tab=s.shapes.add_table(3,4,Inches(.46),Inches(4.44),Inches(12.4),Inches(1.18)).table
    data=[["Form factor","Prior 4Q","Latest 4Q","Δ units"]]
    for i,name in enumerate(["Tower DT","Small DT"]):
        a,b=[sum(q[i] for q in batch) for batch in (allq[:4],allq[4:])]
        data.append([name,str(a),str(b),f"+{b-a}"])
    for j,row in enumerate(data):
        for i,v in enumerate(row):
            cell=tab.cell(j,i);cell.text=v;cell.fill.solid();cell.fill.fore_color.rgb=rgb(col["headline" if j==0 else "row_alt"])
            pp=cell.text_frame.paragraphs[0];pp.font.name=tokens["font"]["family"];pp.font.size=Pt(13);pp.font.color.rgb=rgb("FFFFFF" if j==0 else col["headline"])
    txt(44,640,1180,26,"Source: synthetic_fact.csv and Consumer.xlsx / Windows. No actual market data.",13,"muted")
    s.notes_slide.notes_text_frame.text="Source: Consumer.xlsx / Windows; aggregate metric IDs beginning IDC4Q:Consumer|. Fictional data only."
    p.save(OUT/"Synthetic_TDT_Template.pptx")
    print(OUT)
if __name__=="__main__":run()
