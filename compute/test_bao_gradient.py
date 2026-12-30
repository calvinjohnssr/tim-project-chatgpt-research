"""Synthetic profile-gradient controls; no observed data or model fit."""
import math
import unittest
from test_bao_profile import finite, whiten, profile


def profile_gradient(cov, template, derivative, data):
    t, dt, d = whiten(cov, template, derivative, data)
    a, chi2 = profile(cov, template, data)
    grad = finite(-2*a*math.fsum(v*(y-a*x) for v, y, x in zip(dt, d, t)))
    return a, chi2, grad


class GradientControls(unittest.TestCase):
    cov = [[4, 1], [1, 2]]
    data = [3, 5]

    def close(self, a, b, tol=1e-10):
        self.assertTrue(math.isclose(a, b, abs_tol=tol, rel_tol=tol), (a, b))

    def test_exact_gradient(self):
        a, chi2, g = profile_gradient(self.cov, [1, 2], [0, 1], self.data)
        self.close(a, 5/2)
        self.close(chi2, 1/14)
        self.close(g, 5/14)

    def test_finite_differences(self):
        h = 1e-5
        for x in (1.2, 2.0, 2.7):
            with self.subTest(x=x):
                g = profile_gradient(self.cov, [1, x], [0, 1], self.data)[2]
                plus = profile(self.cov, [1, x+h], self.data)[1]
                minus = profile(self.cov, [1, x-h], self.data)[1]
                self.close(g, (plus-minus)/(2*h), 1e-8)

    def test_stationary_exact_fit(self):
        a, chi2, g = profile_gradient(self.cov, [1, 5/3], [0, 1], self.data)
        self.close(a, 3)
        self.close(chi2, 0)
        self.close(g, 0)

    def test_scale_direction_invariant(self):
        self.close(profile_gradient(self.cov, [1, 2], [1, 2], self.data)[2], 0)

    def test_noninterior_and_bad_derivative_rejected(self):
        for derivative, data in (([0, 1], [-3, -5]), ([0], self.data),
                                 ([0, float('nan')], self.data)):
            with self.subTest(derivative=derivative, data=data), self.assertRaises(ValueError):
                profile_gradient(self.cov, [1, 2], derivative, data)


if __name__ == '__main__':
    unittest.main(verbosity=2)
