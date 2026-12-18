# Scientific acceptance gates
Record source commit, model version, equations, units, parameter domain, code revision, data hashes, dependency freeze, command, seed, results and reviewer. Status: pending, failed, passed, not-applicable (justify). Missing evidence never passes.
- Theory: dimensions, Bianchi identities/conservation, closure, well-posed initial conditions, GR/LCDM limits, applicable kinetic/gradient stability and physical parameter domain.
- Numerics: analytic known answers, finite values, resolution/timestep and k-range convergence, independent solver comparison (predeclare tolerances), checkpoint restart identity.
- Observations: exact release and covariance, positive definite covariance or documented supported treatment, baseline reproduction, likelihood normalization and nuisance parameters, priors and parameter counts, convergence diagnostics (R-hat, ESS), posterior predictive checks and model comparison with consistent data.
- Independence: source-specific derivations and reproducible discrepancy ledger; disagreement remains open until evidence resolves it.
- Publication: report failures and limitations, no claim of validation from control tests, human approval for external archival/publication.
