"""Synthetic-only BAO Gaussian profile control; no observational data or TIM fit.

Run on the authorized TIM workflow: python3 compute/test_bao_profile.py
Known answers predeclared in research/2026-12-25-0315-desi-license-and-correlated-control.md.
This is a reference test, not an observational dispatcher.
"""
import math
import unittest


def finite(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError("Expected finite real scalar")
    return float(value)


def whiten(cov, *vectors):
    n = len(cov)
    if n == 0 or any(len(row) != n for row in cov):
        raise ValueError("Expected square nonempty covariance")
    if any(len(v) != n for v in vectors):
        raise ValueError("Vector dimension mismatch")
    c = [[finite(x) for x in row] for row in cov]
    if any(c[i][j] != c[j][i] for i in range(n) for j in range(i)):
        raise ValueError("Asymmetric covariance; no silent symmetrization")
    l = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = finite(c[i][j] - math.fsum(l[i][k] * l[j][k] for k in range(j)))
            if i == j:
                if s <= 0:
                    raise ValueError("Covariance not positive definite")
                l[i][j] = math.sqrt(s)
            else:
                l[i][j] = finite(s / l[j][j])
    result = []
    for v in vectors:
        y = []
        for i, x in enumerate(v):
            y.append(finite((finite(x) - math.fsum(l[i][k] * y[k] for k in range(i))) / l[i][i]))
        result.append(y)
    return result


def profile(cov, template, data):
    t, d = whiten(cov, template, data)
    tt = finite(math.fsum(x*x for x in t))
    if tt <= 0:
        raise ValueError("Zero template")
    a = finite(math.fsum(x*y for x, y in zip(t, d)) / tt)
    if a <= 0:
        raise ValueError("No positive interior scale minimum")
    chi2 = finite(math.fsum((y-a*x)**2 for x, y in zip(t, d)))
    return a, chi2


class KnownAnswers(unittest.TestCase):
    cov = [[4, 1], [1, 2]]
    t = [1, 2]
    d = [3, 5]

    def close(self, actual, expected):
        self.assertTrue(math.isclose(actual, expected, abs_tol=1e-10, rel_tol=1e-10),
                        (actual, expected))

    def test_correlated(self):
        a, chi2 = profile(self.cov, self.t, self.d)
        self.close(a, 5/2)
        self.close(chi2, 1/14)

    def test_joint_permutation(self):
        a, chi2 = profile([[2, 1], [1, 4]], [2, 1], [5, 3])
        self.close(a, 5/2)
        self.close(chi2, 1/14)

    def test_prediction_only_permutation(self):
        a, chi2 = profile(self.cov, [2, 1], self.d)
        self.close(a, 19/8)
        self.close(chi2, 49/8)

    def test_exact_fit(self):
        a, chi2 = profile(self.cov, self.t, [3, 6])
        self.close(a, 3)
        self.close(chi2, 0)

    def test_asymmetry_rejected(self):
        with self.assertRaises(ValueError):
            profile([[4, 2], [1, 2]], self.t, self.d)

    def test_singular_rejected(self):
        with self.assertRaises(ValueError):
            profile([[1, 1], [1, 1]], self.t, self.d)

    def test_indefinite_rejected(self):
        with self.assertRaises(ValueError):
            profile([[1, 2], [2, 1]], self.t, self.d)

    def test_nonfinite_rejected(self):
        for value in (float("nan"), float("inf"), -float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                profile([[4, value], [value, 2]], self.t, self.d)
            with self.subTest(data=value), self.assertRaises(ValueError):
                profile(self.cov, self.t, [3, value])

    def test_dimensions_rejected(self):
        with self.assertRaises(ValueError):
            profile(self.cov, [1], self.d)
        with self.assertRaises(ValueError):
            profile([[1, 2], [3]], self.t, self.d)

    def test_degenerate_scale_rejected(self):
        with self.assertRaises(ValueError):
            profile(self.cov, [0, 0], self.d)
        with self.assertRaises(ValueError):
            profile(self.cov, self.t, [-3, -5])


if __name__ == "__main__":
    unittest.main(verbosity=2)
