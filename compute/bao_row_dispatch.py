"""BAO row-keyed prediction reference; synthetic fixtures only.

H(z) in km/s/Mpc, physical angular diameter distance and r_drag in Mpc.
Preserve input row order; no data acquisition, cosmological fit or queue job.
"""
import math
import unittest

C_KM_S = 299792.458
SUPPORTED = frozenset(('DM_over_rs', 'DH_over_rs', 'DV_over_rs'))


def positive(x):
    if type(x) not in (int, float) or not math.isfinite(x) or x <= 0:
        raise ValueError('Expected finite positive real scalar')
    return float(x)


def predict_rows(rows, hubble, angular_diameter_distance, r_drag):
    """Return ordered dimensionless ratios for (redshift, observable) keys."""
    rd = positive(r_drag)
    keys = list(rows)
    if not keys:
        raise ValueError('Empty row list')
    out, seen = [], set()
    for z, quantity in keys:
        z = positive(z)
        if quantity not in SUPPORTED:
            raise ValueError('Unsupported BAO observable')
        key = (z, quantity)
        if key in seen:
            raise ValueError('Duplicate row key in all-tracer contract')
        seen.add(key)
        if quantity in ('DM_over_rs', 'DV_over_rs'):
            dm = positive((1 + z) * positive(angular_diameter_distance(z)) / rd)
        if quantity in ('DH_over_rs', 'DV_over_rs'):
            dh = positive(C_KM_S / positive(hubble(z)) / rd)
        if quantity == 'DM_over_rs':
            value = dm
        elif quantity == 'DH_over_rs':
            value = dh
        else:
            value = math.exp((math.log(z) + 2*math.log(dm) + math.log(dh))/3)
        out.append(positive(value))
    return out


class DispatcherControls(unittest.TestCase):
    def setUp(self):
        self.h0 = C_KM_S / 1000
        self.h = lambda z: self.h0
        self.da = lambda z: 1000*z/(1+z)
        self.rd = 100

    def close(self, actual, expected):
        self.assertEqual(len(actual), len(expected))
        for a, b in zip(actual, expected):
            self.assertTrue(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12), (a,b))

    def test_constant_expansion(self):
        self.close(predict_rows([(2,'DM_over_rs'),(2,'DH_over_rs'),(2,'DV_over_rs')],
                                self.h,self.da,self.rd), [20,10,20])

    def test_reversed_pair_order(self):
        rows = [(1,'DM_over_rs'),(1,'DH_over_rs'),(2,'DH_over_rs'),(2,'DM_over_rs')]
        self.close(predict_rows(rows,self.h,self.da,self.rd), [10,10,10,20])
        self.close(predict_rows(rows[::-1],self.h,self.da,self.rd), [20,10,10,10])

    def test_eds(self):
        h = lambda z: self.h0*(1+z)**1.5
        da = lambda z: 2000*(1-1/math.sqrt(1+z))/(1+z)
        self.close(predict_rows([(3,'DM_over_rs'),(3,'DH_over_rs'),(3,'DV_over_rs')],
                                h,da,self.rd), [10,1.25,10*(3/8)**(1/3)])

    def test_scale(self):
        self.close(predict_rows([(2,'DV_over_rs')],self.h,self.da,2*self.rd), [10])

    def test_bad_rows(self):
        for rows in ([], [(2,'Hz_rs')], [(0,'DM_over_rs')],
                     [(float('nan'),'DH_over_rs')], [(2,'DH_over_rs')]*2):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                predict_rows(rows,self.h,self.da,self.rd)

    def test_bad_provider_values(self):
        for bad in (0,-1,float('inf'),float('nan'),True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    predict_rows([(2,'DH_over_rs')],lambda z:bad,self.da,self.rd)
                with self.assertRaises(ValueError):
                    predict_rows([(2,'DM_over_rs')],self.h,lambda z:bad,self.rd)
                with self.assertRaises(ValueError):
                    predict_rows([(2,'DV_over_rs')],self.h,self.da,bad)

    def test_only_required_provider(self):
        def forbidden(z):
            raise AssertionError('Unneeded provider accessed')
        self.close(predict_rows([(2,'DM_over_rs')],forbidden,self.da,self.rd),[20])
        self.close(predict_rows([(2,'DH_over_rs')],self.h,forbidden,self.rd),[10])


if __name__ == '__main__':
    unittest.main(verbosity=2)
