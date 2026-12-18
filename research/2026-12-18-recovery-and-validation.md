# Research recovery and independent analytic validation — 2026-12-18

Status: working checkpoint; not peer reviewed. Source repository strictly read-only. Publication target: calvinjohnssr/tim-project-chatgpt-research.

## Recovery
The Library working paper TIM-Independent-Review.md (Dec 17) was recovered. It identifies source revision 0e3f1cf2c84734de4b8d18a232cb6c4787663fbb and reports checking 175 manifest entries (169 unique byte sequences). These counts are recovered, not freshly hashed. CG-001 was retrieved from this repository; other earlier claimed commits are not yet verified. Preserve original files rather than overwriting.

## Source records fetched today
- [AI index](https://github.com/calvinjohnssr/tim-project/blob/main/ai/README.md), blob a01289911925e4dc1f7a4609a614c7370b22ae2c.
- [Manifest](https://github.com/calvinjohnssr/tim-project/blob/main/ai/manifest.json), blob b924685f66aae20ce004050be79fba5888700ff4. Its area-qualified paths resolve where the flattened index paths returned 404.
- [D2 report](https://github.com/calvinjohnssr/tim-project/blob/main/ai/runs/growth-run/report.md), blob 3d8de67bae7594f9ad852721937069f7228d5eb9.
- [Transfer derivation](https://github.com/calvinjohnssr/tim-project/blob/main/ai/runs/growth-run/deltaQ-derivation.md), blob d011f5130feb284910c9eb23d55edc756784c161.
- [MF-1](https://github.com/calvinjohnssr/tim-project/blob/main/ai/models/model-mf1.md), blob 9da5832a99dc6b91fa073b5a6ba8ba04c07f217d.
- [Tim v23.1](https://github.com/calvinjohnssr/tim-project/blob/main/ai/tim-documents/udo-eft-v23-1-groundwork-specification.txt).
These are selective source reads, not a completed literature audit.

## Fresh computation: D2 background
Let u=(a/0.676)^3, epsilon=0.08, F=exp[-epsilon(1-exp(-u))], rho_A=C a^-3 F. Differentiation gives Q/(H rho_A)=-3 epsilon u exp(-u), w_eff=epsilon u exp(-u). Direct numerical evaluation:
| a | F | w_eff |
|---|---:|---:|
| 0.3 | 0.99332702 | 0.00640701 |
| 0.676 | 0.95068772 | 0.02943036 |
| 1 | 0.92602145 | 0.01017145 |
Asymptote F=0.92311635; maximum w_eff=0.02943036. Confirms D2 background values, not the full growth likelihood.

## Fresh analytic check: exchange ambiguity
For Q=-Gamma rho_A, linear variation is delta Q=Q delta_A-rho_A delta Gamma. A homogeneous Gamma(a) does not specify its covariant clock or delta Gamma. Under a time-slicing change the latter transforms with the background derivative. Consequently D2 E/M are conditional completions, not an exhaustive proof of unique perturbations. This independently confirms the reasoning in the recovered working paper. A covariant generating action or explicit clock and consistent gauge transformation is required.

## Fresh analytic check: MF-1
For P=-Lambda+A X^n on X>0, rho=Lambda+(2n-1)A X^n, c_s^2=1/(2n-1). For A>0,n>1 the kinetic and gradient coefficients are positive at finite X. They vanish as X tends to zero, so this local check is not proof of future weak coupling. The n->infinity limit is classical and not a quantum completion. The single-scale approximation to sigma8 is not an identity: sigma8^2=integral dlnk k^3 P(k) W(8k)^2/(2 pi^2). A scale-dependent transfer requires window integration.

## Recovered numerical findings (not rerun today)
Independent reduced D2 growth sigma8: LCDM .82330, CPL .80408, E .80745, M .81927, anchored to Muse's LCDM .8233. MF-1 n=10^6: proxy .789 vs integrated .725 under a common early transfer approximation; full Boltzmann transfer and refit needed. Conditional corrected optical trajectory: rotation .482 degrees from last scattering vs .265 reached near z=.5; normalization and calibration unresolved. Preserve original predictions. Previous temporary-pressure fluid trial eta=10^-6 gives sigma8 .7963 and S8 .8157 in its own anchor family; no likelihood superiority established.

## Evidence limits and next gates
Muse D2 reported delta ln Z +6.33 vs LCDM and +0.22 vs CPL on compressed late-time data, not full CMB. No independent full evidence rerun today. D3 manifest status is in progress, no final evidence in the retrieved index. Next recover solver archive and exact versions, independently reproduce window integration, derive clock-specific perturbations in two gauges, verify matched Boltzmann controls and nuisance/prior treatment, then compare evidence. Full citation audit, complete claim grading, full unification and website deployment remain incomplete. No new empirical claims made.
