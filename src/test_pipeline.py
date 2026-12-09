import unittest
from pipeline import allocate,F
class Allocation(unittest.TestCase):
    def row(self,ref,units,ff="Tow",cpu="AMD",region="NA",**extra):
        r=dict.fromkeys(F,"example");r.update(form_factor=ff,cpu_vendor=cpu,geo=region,segment="Consumer",source_ref=ref,units=units);r.update(extra);return r
    def test_exact_and_fallback_conserve(self):
        a=[self.row("a",30),self.row("b",20,"SFF"),self.row("c",50,cpu="Intel")]
        b=[self.row("e",50,gaming_units=10),self.row("f",50,cpu="Other",gaming_units=15)]
        z,_,e=allocate(a,b)
        self.assertAlmostEqual(sum(x["gaming"] for x in z.values()),25)
        self.assertAlmostEqual(z["a"]["gaming"],6)
        self.assertEqual(z["c"]["method"],"parent_fallback")
        self.assertTrue(any("Gaming_only_detail" in str(x) for x in e))
    def test_unmatched_is_not_non_gaming(self):
        a=[self.row("a",100)]
        z,_,_=allocate(a,[self.row("b",90,gaming_units=18)])
        self.assertEqual((z["a"]["non_gaming"],z["a"]["unclassified"]),(0,100))
if __name__=="__main__":unittest.main()
