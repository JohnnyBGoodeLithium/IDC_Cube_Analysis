import unittest
from pipeline import ownership
class Ownership(unittest.TestCase):
    def test_scope(self):
        def check(b,v="Lenovo",c="Lenovo"):
            return ownership(dict(company=c,vendor=v,product_brand=b,units=7))
        self.assertEqual(check("ThinkCentre   NEO"),("BU",7,7))
        self.assertEqual(check("Lenovo Pro"),("Review",7,0))
        self.assertEqual(check("KaiTian"),("XC",7,0))
        self.assertEqual(check("GeekPro"),("Gaming",7,0))
        self.assertEqual(check("Lecoo"),("Other entity",7,0))
        self.assertEqual(check("Lenovo","NEC"),("Acquired",7,0))
        self.assertEqual(check("Lenovo",c="Other"),("Outside Lenovo",0,0))
        self.assertEqual(check("Lenovo",c="")[1:],(None,None))
