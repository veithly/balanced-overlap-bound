import itertools
import random
import unittest
from dataclasses import replace
from balanced_overlap_bound import certify, verify


def direct(a, lo, hi):
    n = len(a)
    m = len(a[0])
    return min(
        sum(min(sum(a[i][j] for i in subset),
                sum(a[i][j] for i in range(n) if i not in subset)) for j in range(m))
        for k in range(lo, hi + 1)
        for subset in itertools.combinations(range(n), k)
    )


class Testing(unittest.TestCase):
    def test_binary_all(self):
        for data in itertools.product(range(2), repeat=6):
            a = [data[i:i+2] for i in (0, 2, 4)]
            for lo in range(4):
                for hi in range(lo, 4):
                    cert = certify(a, lo, hi)
                    self.assertLessEqual(cert.mismatch_floor, direct(a, lo, hi))
                    self.assertTrue(verify(a, lo, hi, cert))

    def test_seeded(self):
        r = random.Random(2310)
        for _ in range(700):
            n, m = r.randint(1, 8), r.randint(1, 7)
            a = [[r.randrange(21) for _ in range(m)] for _ in range(n)]
            lo = r.randrange(n + 1)
            hi = r.randrange(lo, n+1)
            cert = certify(a, lo, hi)
            self.assertLessEqual(cert.mismatch_floor, direct(a, lo, hi))
            self.assertTrue(verify(a, lo, hi, cert))
            self.assertFalse(verify(a, lo, hi, replace(cert,mismatch_floor=cert.mismatch_floor+1)))

    def test_asymmetric_and_big(self):
        t = 10 ** 200
        a = [(t,t),(t,t),(t,t),(t,t)]
        c = certify(a, 2, 3)
        self.assertEqual(c.mismatch_floor, 3*t//2)
        self.assertTrue(verify(a, 2, 3, c))

    def test_invalid_and_zero(self):
        for a, lo, hi in (([],0,0),([[]],0,0),([[1],[1,2]],0,1),
                          ([[True]],0,0),([[-1]],0,0),([[1]],1,0)):
            self.assertRaises(ValueError,certify,a,lo,hi)
        z = [[0,0],[0,0]]
        self.assertEqual(certify(z,1).mismatch_floor,0)

    def test_arbitrary_valid_threshold(self):
        from balanced_overlap_bound import OverlapCertificate
        a = [[1],[1],[1]]
        self.assertEqual(certify(a,1,1).mismatch_floor,1)
        self.assertTrue(verify(a,1,1,OverlapCertificate(3,3,2,0,0,0)))


if __name__ == "__main__":
    unittest.main()
