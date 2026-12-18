import unittest
from kel2.src.queue.queue import Queue


class TestQueue(unittest.TestCase):
    def test_fifo(self):
        q = Queue()
        for n in ("Andi", "Budi", "Citra"):
            q.enqueue(n)
        self.assertEqual(q.front(), "Andi")
        self.assertEqual(q.dequeue(), "Andi")
        self.assertEqual(q.dequeue(), "Budi")
        self.assertEqual(q.size(), 1)

    def test_kosong(self):
        q = Queue()
        self.assertTrue(q.is_empty())
        self.assertIsNone(q.dequeue())
        self.assertIsNone(q.front())

    def test_hapus_tengah_dan_ujung(self):
        q = Queue()
        for n in (1, 2, 3):
            q.enqueue(n)
        self.assertEqual(q.hapus(lambda x: x == 2), 2)
        self.assertEqual(q.hapus(lambda x: x == 3), 3)   # elemen rear
        q.enqueue(9)                                      # rear harus benar
        self.assertEqual([x for x in q], [1, 9])


if __name__ == "__main__":
    unittest.main()

