import unittest
from kel2.src.stack.stack import Stack


class TestStack(unittest.TestCase):
    def test_lifo(self):
        s = Stack()
        for t in ("TRX-001", "TRX-002", "TRX-003"):
            s.push(t)
        self.assertEqual(s.peek(), "TRX-003")
        self.assertEqual(s.pop(), "TRX-003")
        self.assertEqual(s.pop(), "TRX-002")
        self.assertEqual(s.size(), 1)

    def test_kosong(self):
        s = Stack()
        self.assertTrue(s.is_empty())
        self.assertIsNone(s.pop())
        self.assertIsNone(s.peek())


if __name__ == "__main__":
    unittest.main()

