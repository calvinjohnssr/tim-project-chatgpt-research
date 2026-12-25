"""Independent, read-only arithmetic and record checks of the frozen D3 pack.

This does not invoke a production likelihood, load a pickle, train a model,
or infer missing predicted likelihood arrays. Outputs identify every scope.
"""
from pathlib import Path
from collections import Counter
import argparse, datetime, difflib, hashlib, json, math, platform, re
import numpy as np

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--pack',type=Path,default=Path(__file__).resolve().parents[1]/'review-pack')
parser.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parent)
args=parser.parse_args()
PACK=args.pack.resolve()
OUT=args.output_dir.resolve()
OUT.mkdir(exist_ok=True)

def sha(data):return hashlib.sha256(data).hexdigest()
def canon(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')
def reject_constant(x):raise ValueError('nonstandard JSON constant: '+x)
def unique_object(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:raise ValueError('duplicate key: '+k)
        obj[k]=v
    return obj
def read_json(path):return json.loads(path.read_bytes(),object_pairs_hook=unique_object,parse_constant=reject_constant)

result={'scope':'Record integrity, independent arithmetic, logs and supplied arrays only; predicted likelihoods unavailable.',
        'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'runtime':{'python':platform.python_version(),'numpy':np.__version__},
        'source_commit':'598ba788bb72b911e32d40fc9690b2380d6cf24f','models':[]}

for stem in ['cpl','fwE','fwM']:
    gate_file=PACK/'gates'/f'emu_{stem}.json'
    gate=read_json(gate_file)
    side_file=PACK/'transition'/f'emu_{stem}.json.provenance.json'
    side=read_json(side_file)
    man_file=PACK/'transition'/f'emu_{stem}-input-manifest.json'
    man=read_json(man_file)
    entries=man['entries']
    points=[e for e in entries if e['path'].endswith('.npz')]
    indices=[int(Path(e['path']).stem.split('_')[1]) for e in points]
    train_indices=[i for i in indices if i<30000]
    validation_indices=[i for i in indices if i>=30000]
    best=min(gate['candidates'],key=lambda c:c['rms'])
    candidates=[]
    for c in gate['candidates']:
        candidates.append(dict(c,independent_gate_from_stored_metrics=c['rms']<=0.1 and c['maxabs']<=0.5,
            rms_limit_ratio=c['rms']/0.1,maxabs_limit_ratio=c['maxabs']/0.5,
            scope='Threshold arithmetic from stored metrics; residual metrics not independently regenerated'))
    predicted_gate=best['rms']<=0.1 and best['maxabs']<=0.5
    arr_file=PACK/'gates'/f'emu_{stem}_lltrue_va.npy'
    arr=np.load(arr_file,allow_pickle=False)
    logged= (PACK/'logs'/f'gen_{stem}.log').read_bytes()
    first=(PACK/'first-run'/f'gen_{stem}.log').read_bytes()
    prefix=logged.startswith(first)
    if not prefix:raise ValueError(f'{stem}: first-run log is not prefix; refuse inferred boundary')
    rerun=logged[len(first):].decode()
    requested=[int(x) for x in re.findall(r'\[gen:[^]]+\] (\d+) points to compute',rerun)]
    failures=[int(x) for x in re.findall(r'\[gen:[^]]+\] point (\d+) CLASS FAILED',rerun)]
    vp=side['verified_provenance']
    chain=(PACK/'logs'/'chain.log').read_text()
    time_matches={}
    for field in ['started_at_utc','completed_at_utc']:
        t=vp[field]['value']
        event='emulator train' if field=='started_at_utc' else 'gate'
        candidates_for_time=[line for line in chain.splitlines() if t[11:19] in line and stem.lower() in line.lower() and event in line.lower()]
        time_matches[field]={'sidecar_value':t,'matching_clock_time_chain_lines':candidates_for_time,
            'clock_time_matched':bool(candidates_for_time),'full_date_not_present_in_chain_log':True,
            'scope':'Clock time and model/event independently matched; calendar date and host mtime not independently observed.'}
    result['models'].append({'model':stem,'gate_file_sha256':sha(gate_file.read_bytes()),
        'sidecar_sha256':sha(side_file.read_bytes()),
        'gate_record':gate,'candidates':candidates,
        'best_from_stored_rms':best['name'],'stored_best_matches':best['name']==gate['best'],
        'gate_recomputed':predicted_gate,'stored_gate_matches':predicted_gate==gate['gate']['passed'],
        'input_manifest':{'entries':len(entries),'point_entries':len(points),
            'other_entries':[e for e in entries if not e['path'].endswith('.npz')],
            'duplicate_paths':[p for p,n in Counter(e['path'] for e in entries).items() if n>1],
            'train_count':len(train_indices),'valid_count':len(validation_indices),
            'train_first':min(train_indices),'train_last':max(train_indices),
            'missing_within_train_range':sorted(set(range(max(train_indices)+1))-set(train_indices)),
            'validation_indices_exact_30000_to_30255':validation_indices==list(range(30000,30256)),
            'counts_match_gate':len(train_indices)==gate['n_train'] and len(validation_indices)==gate['n_valid'],
            'canonical_sha256':sha(canon(man)),
            'sidecar_expected_canonical_sha256':vp['input_manifest_sha256']['value'],
            'canonical_hash_matches':sha(canon(man))==vp['input_manifest_sha256']['value'],
            'pool_bytes_verified':False},
        'true_array':{'bytes':arr_file.stat().st_size,'sha256':sha(arr_file.read_bytes()),
            'shape':list(arr.shape),'dtype':str(arr.dtype),'finite_count':int(np.isfinite(arr).sum()),
            'min':float(arr.min()),'mean':float(arr.mean()),'max':float(arr.max()),'std_ddof0':float(arr.std()),
            'scope':'Supplied true logL array inspected; likelihood values not regenerated'},
        'sidecar_checks':{'original_sha256_matches':side['original']['sha256']==sha(gate_file.read_bytes()),
            'original_bytes_matches':side['original']['bytes']==len(gate_file.read_bytes()),
            'gate_outcome_matches':vp['gate_outcome']=={'passed':gate['gate']['passed'],'best':gate['best'],
                'rms':best['rms'],'maxabs':best['maxabs'],'n_train':gate['n_train'],'n_valid':gate['n_valid']},
            'unresolved_fields':[x['field'] for x in side['unresolved']],
            'chain_timestamp_checks':time_matches},
        'generator_accounting':{'first_run_exact_prefix':prefix,'first_run_prefix_bytes':len(first),
            'rerun_requested_tranches':requested,'requested_total':sum(requested),
            'failure_point_indices':failures,'recorded_failures':len(failures),
            'successful_points_if_logged_requests_completed':sum(requested)-len(failures),
            'matches_manifest_point_count':sum(requested)-len(failures)==len(points)}})

cross=read_json(PACK/'gates/plik_xcheck_cpl.json')
block_sum=sum(cross['fullplik_blocks'].values())
offset=cross['logL_fullplik_at_ref_nuisance']-cross['logL_pliklite_stack']
result['plik_arithmetic']={'reported_full_sum':cross['logL_fullplik_at_ref_nuisance'],
    'computed_sum':block_sum,'difference':block_sum-cross['logL_fullplik_at_ref_nuisance'],
    'reported_offset':cross['offset_fullplik_minus_lite'],'computed_offset':offset,
    'offset_difference':offset-cross['offset_fullplik_minus_lite'],
    'scope':'Arithmetic from supplied block values; no likelihood reevaluation'}
sigma=math.sqrt(0.169**2+0.236**2)
result['lcdm_arithmetic']={'reported_spread':0.417,'reported_errors':[0.169,0.236],
    'combined_standard_error':sigma,'spread_in_combined_standard_errors':0.417/sigma,
    'assumption':'Independent errors; published rounded inputs; original samples not provided'}

before_file=PACK/'transition/registry-before.json'
after_file=PACK/'transition/registry-after.json'
before,after=read_json(before_file),read_json(after_file)
changes=[]
for i,(a,b) in enumerate(zip(before['entries'],after['entries'])):
    if a!=b:
        model=b['model_id'];stem={'cpl':'cpl','fwe':'fwE','fwm':'fwM'}[model]
        side_file=PACK/'transition'/f'emu_{stem}.json.provenance.json'
        side=read_json(side_file);vp=side['verified_provenance']
        checks={k:b['expected_'+k]==vp[k]['value'] for k in ['model_revision','configuration_sha256','acceptance_spec_sha256','input_manifest_sha256']}
        checks.update(artifact_sha=b['legacy']['artifact_sha256']==sha((PACK/'gates'/f'emu_{stem}.json').read_bytes()),
            sidecar_sha=b['legacy']['sidecar_sha256']==sha(side_file.read_bytes()))
        changes.append({'index':i,'model':model,'stage':b['stage_id'],'kind':b['artifact_kind'],
            'changed_fields':sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k)),
            'cross_reference_checks':checks})
provided=(PACK/'transition/registry-diff.txt').read_text()
ours=''.join(difflib.unified_diff(before_file.read_text().splitlines(True),after_file.read_text().splitlines(True),fromfile='A',tofile='B'))
def hunks(s):return s[s.index('@@'):]
fwm=[x for x in after['entries'] if x['model_id']=='fwm' and x['stage_id']=='stageB_gate']
result['registry_checks']={'before_sha256':sha(before_file.read_bytes()),'after_sha256':sha(after_file.read_bytes()),
    'entries_before':len(before['entries']),'entries_after':len(after['entries']),'changes':changes,
    'provided_diff_hunks_exactly_reproduced':hunks(provided)==hunks(ours),
    'fwm_stageB_gate_entries':len(fwm),'duplicate_fwm_entries_equal':len(fwm)==2 and fwm[0]==fwm[1],
    'scope':'Cross-references and diff reproduced; missing artifact_envelope/spec/source manifests prevent full transition replay'}

reported={'cpl':{'generator':8000,'scout_side':285,'total':8285},
          'fwE':{'generator':30255,'scout_side':337,'total':30592},
          'fwM':{'generator':30256,'scout_side':0,'total':30256}}
account=[]
for model in result['models']:
    m=model['model'];g=model['generator_accounting'];p=reported[m]
    success=g['successful_points_if_logged_requests_completed']
    account.append({'model':m,'publisher':p,'generator_requests':g['requested_total'],
        'generator_successes':success,'generator_failures':g['recorded_failures'],
        'conditional_total_successes_plus_reported_scout':success+p['scout_side'],
        'conditional_total_attempts_plus_reported_scout':g['requested_total']+p['scout_side']})
result['accounting_comparison']={'rows':account,'publisher_total':69133,
    'reported_subtotals_sum':sum(v['total'] for v in reported.values()),
    'generator_successes_sum':sum(x['generator_successes'] for x in account),
    'generator_requests_sum':sum(x['generator_requests'] for x in account),
    'conditional_total_successes_plus_reported_scout':sum(x['conditional_total_successes_plus_reported_scout'] for x in account),
    'conditional_total_attempts_plus_reported_scout':sum(x['conditional_total_attempts_plus_reported_scout'] for x in account),
    'scout_subtotals_independently_closed':False,
    'disposition':'DISAGREE with 8000 CPL generation and 69133 as full evaluation accounting; conditional replacements need a scoped call ledger'}

result['generated_files']=[{'path':str(p.relative_to(PACK)),'generated_label_present':'GENERATED' in p.read_text()} for p in
    [PACK/'transition/registry-diff.txt',PACK/'transition/run-record-diff.txt',PACK/'checkpoints/completed-stageC-inventory.txt']]
result['first_run_file_count']=len(list((PACK/'first-run').iterdir()))
result['checkpoint_inventory']={'reported_files':3,'reported_bytes':[539224533,536700315,536718941],
    'sum_reported_bytes':539224533+536700315+536718941,'binaries_available':False,'binaries_hash_verified':False}
result['remaining_inputs']=['per-point predicted likelihood/residual arrays (never persisted)',
    'persisted CPL fitted emulator with full hash and exact validation inputs',
    'failed FW-E/FW-M fitted states (never persisted)',
    'likelihood data/configuration and exact historical runtime identity',
    'artifact_envelope.py, atomic_write.py, transition-matching d3_status.py, acceptance spec and source/environment manifests',
    'full before/after run-record files for independent diff reproduction',
    'original pre-repair CPL/FW-E scout bytes and cached stencil values for old-vs-new Hessian replay']
(OUT/'independent-pack-results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
print(json.dumps({'models':[{'model':m['model'],'gate_match':m['stored_gate_matches'],'manifest_counts_match':m['input_manifest']['counts_match_gate'],'manifest_hash_match':m['input_manifest']['canonical_hash_matches'],'unresolved':m['sidecar_checks']['unresolved_fields']} for m in result['models']],
    'plik':result['plik_arithmetic'],'lcdm':result['lcdm_arithmetic'],
    'registry_diff_matches':result['registry_checks']['provided_diff_hunks_exactly_reproduced'],
    'registry_changed_entries':len(changes),'accounting':result['accounting_comparison']},indent=2))
