#!/usr/bin/env python3
"""Read-only independent audit of the frozen D3 pack.

No scientific likelihood, sampler, supplied script, or pickle is executed.
Numerical replay is from the *stored* Hessians, not a fresh CLASS Hessian.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import platform
import re
import sys

import numpy as np


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cholesky_status(matrix):
    try:
        np.linalg.cholesky(matrix)
        return True
    except np.linalg.LinAlgError:
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pack', type=Path, default=Path(__file__).resolve().parent.parent/'review-pack')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent/'numeric-audit.json')
    args = parser.parse_args()
    p = args.pack.resolve()
    result = {
        'scope': 'Numerical algebra on preserved scout matrices, point-manifest counts and log consistency. Not fresh likelihood, gate residual, pool byte, or model reproduction.',
        'runtime': {'python': sys.version, 'platform': platform.platform(), 'numpy': np.__version__},
        'pack_manifest_sha256': digest(p/'MANIFEST.sha256'),
        'source_scout_sha256': digest(p/'source/scout.py'),
        'source_scout_md5_for_publisher_comparison_only': hashlib.md5((p/'source/scout.py').read_bytes()).hexdigest(),
        'diagnostic_tolerance_note': 'A relative Frobenius replay threshold of 1e-8 is a numerical audit diagnostic only, not a change to any scientific acceptance gate. Exact deltas are retained and no bitwise equality is claimed.',
        'scouts': {}, 'generation': {}, 'input_manifests': {}, 'first_run': {},
    }
    # The source clips at max(prior width)^2. The filed shared H0 interval
    # [55,85] supplies 900, larger than all other filed parameter widths.
    # Every reproduced raw eigenvalue is already below 900; this upper
    # threshold is inactive for every provided scout.
    cap = 900.0
    publisher_counts = {'cpl': (8258, 8000, 256), 'fwE': (30257, 29999, 256), 'fwM': (30258, 30000, 256)}
    publisher_generation = {'cpl': 8000, 'fwE': 30255, 'fwM': 30256}
    publisher_scout = {'cpl': 285, 'fwE': 337, 'fwM': 0}
    publisher_total = {'cpl': 8285, 'fwE': 30592, 'fwM': 30256}
    for model in ['cpl', 'fwE', 'fwM']:
        scoutpath = p/f'scouts/scout_{model}.json'
        firstpath = p/f'first-run/scout_{model}.json'
        s = json.loads(scoutpath.read_text())
        old = json.loads(firstpath.read_text())
        h = np.array(s['hessian'], dtype=float)
        cov = np.array(s['cov'], dtype=float)
        raw = np.linalg.pinv(h)
        vals, vectors = np.linalg.eigh(raw)
        clipped = np.minimum(vals, cap)
        floored = np.where(clipped < 0, np.abs(clipped), clipped)
        replay = (vectors * floored) @ vectors.T
        replay = 0.5 * (replay + replay.T)
        hvals = np.linalg.eigvalsh(h)
        cvals = np.linalg.eigvalsh(cov)
        windices = [s['names'].index(n) for n in ['w0', 'wa']]
        hblock = h[np.ix_(windices, windices)]
        ratio = hblock[0, 1] / math.sqrt(hblock[0, 0] * hblock[1, 1])
        relative = float(np.linalg.norm(replay-cov) / np.linalg.norm(cov))
        result['scouts'][model] = {
            'source_file': str(scoutpath.relative_to(p)), 'sha256': digest(scoutpath),
            'dimension': len(s['names']), 'parameter_names': s['names'],
            'hessian_symmetry_max_abs': float(np.max(np.abs(h-h.T))),
            'hessian_eigenvalues': hvals.tolist(),
            'hessian_negative_eigenvalue_count': int(np.sum(hvals < 0)),
            'hessian_positive_definite': bool(np.all(hvals > 0)),
            'hessian_condition_2': float(np.linalg.cond(h)),
            'covariance_symmetry_max_abs': float(np.max(np.abs(cov-cov.T))),
            'covariance_eigenvalues': cvals.tolist(),
            'covariance_positive_definite': bool(np.all(cvals > 0)),
            'covariance_cholesky_without_jitter': cholesky_status(cov),
            'covariance_cholesky_with_generator_jitter_1e_minus_14': cholesky_status(cov+1e-14*np.eye(len(cov))),
            'stored_raw_covariance_eigenvalues': s['cov_raw_eigvals'],
            'replayed_raw_covariance_eigenvalues': vals.tolist(),
            'raw_covariance_eigenvalue_deltas_replay_minus_stored': (vals-np.array(s['cov_raw_eigvals'])).tolist(),
            'upper_clipping_cap': cap,
            'eigvals_clipped_publisher': s['eigvals_clipped'],
            'eigvals_clipped_recomputed': bool(np.any(vals > cap)),
            'eigvals_floored_publisher': s['eigvals_floored'],
            'eigvals_floored_recomputed': bool(np.any(clipped < 0)),
            'covariance_replay_bitwise_equal': bool(np.array_equal(replay, cov)),
            'covariance_replay_max_abs_delta': float(np.max(np.abs(replay-cov))),
            'covariance_replay_relative_frobenius_delta': relative,
            'covariance_replay_diagnostic_pass': relative < 1e-8,
            'w0wa_block_eigenvalues': np.linalg.eigvalsh(hblock).tolist(),
            'w0wa_cross_ratio': float(ratio),
            'marginal_sigmas': dict(zip(s['names'], np.sqrt(np.diag(cov)).tolist())),
            'logL_map': s['logL_map'], 'chi2_map': s['chi2_map'],
            'chi2_minus_negative_twice_logL': s['chi2_map'] + 2*s['logL_map'],
            'n_cache_evals_recorded': s['n_cache_evals'], 'n_new_evals_recorded': s['n_new_evals'],
            'recorded_eval_counter_limitation': 'The stored counters are observed; no full scout cache or complete multi-phase call ledger is included, so they are not independently re-counted here.',
        }
        changes = {key: {'first_run': old.get(key), 'final': s.get(key)} for key in sorted(set(old) | set(s)) if old.get(key) != s.get(key)}
        oldcov = np.array(old['cov'], dtype=float)
        result['first_run'][model] = {
            'first_run_sha256': digest(firstpath), 'final_sha256': digest(scoutpath),
            'byte_identical': firstpath.read_bytes() == scoutpath.read_bytes(),
            'changed_keys': list(changes), 'changes': changes,
            'hessian_identical': old['hessian'] == s['hessian'],
            'first_run_covariance_eigenvalues': np.linalg.eigvalsh(oldcov).tolist(),
            'first_run_cholesky_with_jitter': cholesky_status(oldcov + 1e-14*np.eye(len(oldcov))),
            'first_run_log_final_sigma': (p/f'first-run/scout_{model}.log').read_text().split('sigma=')[-1].strip(),
        }
        genpath = p/f'logs/gen_{model}.log'
        gentext = genpath.read_text()
        attempts = [dict(zip(['points_to_compute', 'target_training', 'validation'], map(int, m)))
                    for m in re.findall(r'\[gen:'+model+r'\] (\d+) points to compute \(target train (\d+), valid (\d+);', gentext)]
        failures = [int(x) for x in re.findall(r'\[gen:'+model+r'\] point (\d+) CLASS FAILED', gentext)]
        attempted = sum(x['points_to_compute'] for x in attempts)
        successful = attempted - len(failures)
        done = re.findall(r'\[gen:'+model+r'\] DONE up to train (\d+) \((\d+) new CLASS failures recorded this run, (\d+) total on record\)', gentext)
        result['generation'][model] = {
            'source_file': str(genpath.relative_to(p)), 'sha256': digest(genpath),
            'tranches': attempts,
            'recorded_failure_point_indices': failures,
            'completion_records': [list(map(int, m)) for m in done],
            'publisher_generation_count': publisher_generation[model],
            'logged_points_to_compute_sum': attempted,
            'logged_successes_after_recorded_failures': successful,
            'successes_minus_publisher_generation': successful-publisher_generation[model],
            'publisher_scout_side_count_not_independently_verified': publisher_scout[model],
            'publisher_total': publisher_total[model],
            'conditional_success_total_retaining_publisher_scout_count': successful+publisher_scout[model],
            'conditional_attempt_total_retaining_publisher_scout_count': attempted+publisher_scout[model],
        }
        manpath = p/f'transition/emu_{model}-input-manifest.json'
        manifest = json.loads(manpath.read_text())
        entries = manifest['entries']
        points = [x for x in entries if re.search(r'/point_\d+\.npz$', x['path'])]
        nonpoints = [x for x in entries if not re.search(r'/point_\d+\.npz$', x['path'])]
        indices = [int(re.search(r'point_(\d+)\.npz$', x['path'])[1]) for x in points]
        train = sorted(i for i in indices if i < 30000)
        valid = sorted(i for i in indices if i >= 30000)
        missing_train = sorted(set(range(8000 if model == 'cpl' else 30000)) - set(train))
        gate = json.loads((p/f'gates/emu_{model}.json').read_text())
        result['input_manifests'][model] = {
            'source_file': str(manpath.relative_to(p)), 'sha256': digest(manpath),
            'publisher_total_entries': publisher_counts[model][0], 'observed_total_entries': len(entries),
            'observed_point_entries': len(points), 'unique_point_indices': len(set(indices)),
            'observed_nonpoint_entries': nonpoints,
            'gate_n_train': gate['n_train'], 'manifest_train_count': len(train),
            'gate_n_valid': gate['n_valid'], 'manifest_valid_count': len(valid),
            'missing_training_point_indices': missing_train,
            'validation_index_min': min(valid), 'validation_index_max': max(valid),
            'validation_indices_exact_expected_30000_to_30255': valid == list(range(30000, 30256)),
            'limitation': 'Counts and identities are independently enumerated from the preserved manifest. The named point bytes are absent and their hashes cannot be rechecked here.',
        }
    result['evaluation_accounting'] = {
        'publisher_total': sum(publisher_total.values()),
        'publisher_generation_total': sum(publisher_generation.values()),
        'publisher_scout_side_total_unverified': sum(publisher_scout.values()),
        'log_generation_requests_total': sum(x['logged_points_to_compute_sum'] for x in result['generation'].values()),
        'log_generation_successes_total': sum(x['logged_successes_after_recorded_failures'] for x in result['generation'].values()),
        'conditional_success_total_retaining_publisher_scout_counts': sum(x['conditional_success_total_retaining_publisher_scout_count'] for x in result['generation'].values()),
        'conditional_attempt_total_retaining_publisher_scout_counts': sum(x['conditional_attempt_total_retaining_publisher_scout_count'] for x in result['generation'].values()),
        'conclusion': 'CPL generation has 256 more logged computations than the report states. FW-E generation excludes one recorded failed attempt. The full total needs a consistently scoped call ledger before independent acceptance; conditional totals do not establish the scout counters.',
    }
    result['first_run_file_count'] = len([x for x in (p/'first-run').iterdir() if x.is_file()])
    result['first_run_log_prefix_checks'] = {}
    for path in sorted((p/'first-run').iterdir()):
        candidate = p/'logs'/path.name
        if path.name == 'chain.log.first-run':
            candidate = p/'logs/chain.log'
        if candidate.exists() and not path.name.endswith('.json'):
            result['first_run_log_prefix_checks'][path.name] = {
                'is_exact_prefix_of_current_log': candidate.read_bytes().startswith(path.read_bytes()),
                'first_bytes': path.stat().st_size, 'current_bytes': candidate.stat().st_size,
            }
    chain = (p/'logs/chain.log').read_bytes()
    rerun = (p/'logs/rerun_main.log').read_bytes()
    result['rerun_log_is_exact_chain_suffix'] = chain.endswith(rerun)
    result['notes'] = [
        'Both FW variants have exactly ten named sampled coordinates; CPL has eight.',
        'The stored CPL Hessian is positive definite. FW-E and FW-M remain indefinite before covariance reflection. Repair makes the covariance usable for ellipsoid draws, not the Hessian itself positive definite.',
        'The provided first-run CPL/FW-E scout JSON bytes already equal the repaired final scouts. They do not preserve the broken original matrices quoted in the investigation notes.',
        'FW-M old/final Hessians match exactly; its recovery changes covariance reflection and metadata. A blanket claim that every model was adaptively re-Hessianed needs narrowing to the documented CPL/FW-E work.',
        'No validation prediction residuals were regenerated, so RMS/max gate metrics are not independently reproduced by this audit.',
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps({'result': str(args.output), 'scouts': {k: {a: v[a] for a in ['dimension', 'hessian_negative_eigenvalue_count', 'covariance_positive_definite', 'covariance_replay_max_abs_delta', 'covariance_replay_relative_frobenius_delta', 'w0wa_cross_ratio']} for k, v in result['scouts'].items()}, 'evaluation_accounting': result['evaluation_accounting']}, indent=2))


if __name__ == '__main__':
    main()
