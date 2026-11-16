import unittest
from resale_grader.hashmap import HashMap

class TestHashMap(unittest.TestCase):
    def testPut(self):
        m = HashMap()
        m.put("nike", 10)
        m.put("nike", 20)

        self.assertEqual(m.size, 1)
        self.assertEqual(m.values.count(20), 1)

    def testGet(self):
        m = HashMap()
        m.put("nike", 100)
        m.put("adidas", 200)

        self.assertEqual(m.get("nike"), 100)
        self.assertEqual(m.get("adidas"), 200)
        self.assertIsNone(m.get("puma"))

    def testCollision(self):
        m = HashMap()
        m.hash = lambda key:0

        m.put("nike", 100)
        m.put("adidas", 200)

        self.assertEqual(m.get("nike"), 100)
        self.assertEqual(m.get("adidas"), 200)

    def testResize(self):
        m = HashMap()

        for i in range(6):
            m.put(str(i), i)

        self.assertEqual(m.capacity, 16)
        self.assertEqual(m.size, 6)
        for i in range(6):
            self.assertEqual(m.get(str(i)), i)

    