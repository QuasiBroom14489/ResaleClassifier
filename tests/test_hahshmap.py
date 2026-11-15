import unittest
from resale_grader.hashmap import HashMap

class TestHashMap(unittest.TestCase):
    def testPut(self):
        m = HashMap()
        m.put("nike", 10)
        m.put("nike", 20)

        self.assertEqual(m.size, 1)
        self.assertEqual(m.values.count(20), 1)