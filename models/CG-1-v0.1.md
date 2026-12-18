# CG-1 v0.1 — Covariant Gradient Field research candidate
Date: 2026-12-17 Central. Provisional, not a novel fundamental theory or validated unification. Known coupled-quintessence construction; independently selected trajectory and audit implementation.
## Covariant action
Metric signature (−,+,+,+); reduced M_Pl; X=−g^{μν}∂_μφ∂_νφ/2.
S=∫√−g [M_Pl²R/2+X−V(φ)]d⁴x + S_b[g]+S_r[g]−Σ_i∫m(φ)ds_i.
Dust particle number is conserved; varying the mass generates a real exchange. Define β(φ)=M_Pl d ln m/dφ, q=d ln m/d ln a. Then ρ_c'+3ρ_c=qρ_c, ρ_φ'+3(1+w)ρ_φ=−qρ_c, with prime d/d ln a. Canonical scalar has ρ_φ=X+V, p_φ=X−V, intrinsic sound speed squared 1.
## Reconstruction, not prediction
Choose w=−.95, ε=.01, a_c=.676 as illustrative unfit parameters (not derived; a_c and exchange shape inherited from TIM). Let F=exp[−ε(1−exp(−(a/a_c)^3))]; ρ_c=ρ_c,early a^-3 F. Solve scalar continuity with flat present closure. On a positive scalar-density interval choose the increasing branch φ'/M_Pl=√[3(1+w)Ω_φ], V=(1−w)ρ_φ/2 and m=m_early F. Integrating φ and inverting its monotonic trajectory defines m(φ),V(φ) parametrically along that interval. β=q/√[3(1+w)Ω_φ]. This is an existence construction on the background, not a UV completion; extension away from the sampled interval, radiative stability, potential derivatives and effective scalar mass must be checked.
Unlike the original phenomenological exchange, this action supplies a local force and δQ. It adds a separate dust species; it does not solve the unified dark-sector or Standard Model derivation problem. No visible-matter fifth force is introduced at tree level by construction, but radiative and equivalence-principle implications remain open.
## Quasi-static growth pilot
For subhorizon modes with light scalar (k/a much greater than effective scalar mass), neglect radiation, neutrinos, scalar density perturbations in Poisson, mass perturbation contribution to dust density, baryon pressure and relativistic corrections. Evolve dust number-density contrast and baryon contrast:
D_b''+(2+H'/H)D_b'=3/2(Ω_b D_b+Ω_c D_c)
D_c''+(2+H'/H+q)D_c'=3/2[Ω_b D_b+Ω_c(1+2β²)D_c].
H'/H=−3/2[Ω_b+Ω_c+(1+w)Ω_φ]. Matter-weighted D=(ρ_b D_b+ρ_c D_c)/(ρ_b+ρ_c); derivative includes changing weights. Use flat h=.674, ω_b=.02236, early ω_c=.11944, growing-mode initial D_b=D_c=D_b'=D_c'=.01 at a=.01. Normalize all amplitudes by same factor chosen so LCDM σ8(0)=.811. This is not a primordial A_s normalization or a real scale-dependent power-spectrum σ8 integral; values are growth-scaled proxies.
| model | Ω_m0 | σ8 proxy | S8 proxy | fσ8 proxy z=.51 |
|---|---:|---:|---:|---:|
| ΛCDM control | .312145 | .811000 | .827253 | .473336 |
| uncoupled w=−.95 | .312145 | .800348 | .816388 | .461715 |
| CG-1 candidate | .309631 | .803114 | .815904 | .464756 |
The coupling increases σ8 relative to uncoupled w=−.95, while S8 falls slightly because present matter fraction is lower. No fit or evidence improvement is claimed. Numerical RK4 convergence better than 1e-11 on these sampled points is not validation of the approximations.
## Registered next tests (not statistical predictions)
1. Reject the chosen trajectory on any interval where ρ_φ≤0 or scalar reconstruction fails.
2. Compute V_φφ and matter-induced mass, verify light-scalar limit or restore Yukawa k dependence; derive full gauge-consistent perturbation system.
3. Require ε→0 recovery of uncoupled scalar control and w→−1 at ε=0 recovery of LCDM; compare stock CLASS controls before scoring.
4. Derive baryon/dark-matter relative growth as a discriminator; test with matched CMB normalization, RSD, lensing and BAO; compare MF-1, D2 E/M, CPL and LCDM with honest parameter counts and priors. Do not select parameters on the same data used to claim validation.
## Primary literature
Amendola, Coupled quintessence, Phys Rev D 62 043511 (2000): https://doi.org/10.1103/PhysRevD.62.043511
Amendola, Perturbations in a coupled scalar field cosmology: https://doi.org/10.1046/j.1365-8711.2000.03165.x
Scherrer, purely kinetic k-essence: https://arxiv.org/abs/astro-ph/0402316
Planck 2018 VI: https://arxiv.org/abs/1807.06209
DESI DR2 II: https://doi.org/10.1103/tr6y-kpc6
Code ../code/cg1-qs-growth.mjs; outputs ../results/cg1-qs-growth-2026-12-17.json.
