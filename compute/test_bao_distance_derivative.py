"""Radiation-free flat matter+Lambda known answers; synthetic only.
No observational data, no TIM fit. Run only on tim-compute.yml standard runner.
"""
import math
import unittest
from bao_row_dispatch import positive, SUPPORTED, predict_rows, C_KM_S
from test_bao_profile import finite, profile
from test_bao_gradient import profile_gradient


def simpson(f, z, n):
    if type(n) is not int or n < 2 or n % 2:
        raise ValueError('Expected positive even subdivision count')
    h = z / n
    return h / 3 * math.fsum((f(0), f(z),
        4 * math.fsum(f(h*i) for i in range(1, n, 2)),
        2 * math.fsum(f(h*i) for i in range(2, n, 2))))


def templates(rows, m, n=4096):
    m = finite(m)
    if not 0 <= m <= 1:
        raise ValueError('Omega_m outside reference domain')
    def q(z):
        return z * (3 + z * (3 + z))
    def H(z):
        return (1 + m*q(z))**(-0.5)
    def Hm(z):
        return -0.5*q(z)*H(z)**3
    t, dt, seen = [], [], set()
    for z, obs in rows:
        z = positive(z)
        if obs not in SUPPORTED or (z, obs) in seen:
            raise ValueError('Invalid or duplicate row')
        seen.add((z, obs))
        h, dh = H(z), Hm(z)
        if obs == 'DH_over_rs':
            v, dv = h, dh
        else:
            M, dM = simpson(H, z, n), simpson(Hm, z, n)
            if obs == 'DM_over_rs':
                v, dv = M, dM
            else:
                v = (z*M*M*h)**(1/3)
                dv = v*(2*dM/M + dh/h)/3
        t.append(positive(v))
        dt.append(finite(dv))
    if not t:
        raise ValueError('Empty rows')
    return t, dt


class DistanceDerivativeControls(unittest.TestCase):
    def close(self, a, b, tol=1e-10):
        self.assertTrue(math.isclose(a,b,rel_tol=tol,abs_tol=tol),(a,b))

    def test_constant_endpoint(self):
        t,d = templates([(1,'DH_over_rs'),(1,'DM_over_rs'),(1,'DV_over_rs')],0)
        for a,b in zip(t+d,[1,1,1,-7/2,-11/8,-25/12]):
            self.close(a,b)

    def test_eds_endpoint(self):
        v = (3/8)**(1/3)
        t,d = templates([(3,'DH_over_rs'),(3,'DM_over_rs'),(3,'DV_over_rs')],1)
        for a,b in zip(t+d,[1/8,1,v,-63/1024,-321/896,-361/896*v]):
            self.close(a,b)

    def test_interior_finite_differences_and_convergence(self):
        rows = [(z,o) for z in (0.295,0.93,2.33) for o in sorted(SUPPORTED)]
        for m in (0.2,0.3,0.8):
            t,d = templates(rows,m)
            tc,dc = templates(rows,m,2048)
            for a,b in zip(t+d,tc+dc): self.close(a,b)
            for h in (1e-5,5e-6):
                p = templates(rows,m+h)[0]
                n = templates(rows,m-h)[0]
                for a,b,c in zip(d,p,n):
                    self.assertLess(a,0)
                    self.close(a,(b-c)/(2*h),1e-7)

    def test_order_and_dispatch(self):
        rows = [(0.93,'DM_over_rs'),(0.93,'DH_over_rs'),
                (2.33,'DH_over_rs'),(2.33,'DM_over_rs'),(0.295,'DV_over_rs')]
        t,d = templates(rows,0.3)
        tr,dr = templates(rows[::-1],0.3)
        self.assertEqual(t,tr[::-1]); self.assertEqual(d,dr[::-1])
        E = lambda z: math.sqrt(0.3*(1+z)**3+0.7)
        hubble = lambda z: C_KM_S*E(z)/1000
        da = lambda z: 1000*simpson(lambda u: 1/E(u),z,4096)/(1+z)
        for a,b in zip(predict_rows(rows,hubble,da,100),t): self.close(a,10*b)

    def test_profile_composition(self):
        rows = [(0.5,'DM_over_rs'),(0.5,'DH_over_rs'),(1.2,'DV_over_rs')]
        cov = [[4,1,0],[1,3,0.5],[0,0.5,2]]
        data = [3,5,8]
        for m in (0.2,0.3,0.8):
            t,d = templates(rows,m)
            a,chi,g = profile_gradient(cov,t,d,data)
            self.assertGreater(a,0); self.assertGreaterEqual(chi,0)
            for h in (1e-5,5e-6):
                p = profile(cov,templates(rows,m+h)[0],data)[1]
                n = profile(cov,templates(rows,m-h)[0],data)[1]
                self.close(g,(p-n)/(2*h),1e-7)

    def test_invalid_inputs(self):
        row = [(1,'DH_over_rs')]
        for m in (-1,1.1,float('nan'),float('inf'),True):
            with self.assertRaises(ValueError): templates(row,m)
        for rows in ([],[(0,'DH_over_rs')],[(1,'bad')],row*2):
            with self.assertRaises(ValueError): templates(rows,0.3)
        with self.assertRaises(ValueError): templates([(1,'DM_over_rs')],0.3,3)


if __name__ == '__main__':
    unittest.main(verbosity=2)
