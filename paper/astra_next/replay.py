"""Reproduce registered requests and recorded outcomes locally. No live model path."""
import argparse
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from time import monotonic

from .record import ROOT, check

BASE = ROOT.parents[1]
PKG = "paper.astra_next"
SHORT = ("integrity.test_guards","test_session","test_screen","article.test_article")
STANDALONE = ("recount_panel.test_recount",)
# All commands are fixed below. The study uses Python only in this entry point.
CHILD = """import runpy, sys
def offline(event,args):
    if event in ('socket.connect','socket.bind','socket.getaddrinfo','socket.sendto'):
        raise RuntimeError('Unexpected network operation during offline replay')
sys.addaudithook(offline)
_, kind, target, *args = sys.argv
sys.argv = [target,*args]
if kind == 'module':
    runpy.run_module(target,run_name='__main__',alter_sys=True)
else:
    from pathlib import Path
    path=Path(target).resolve()
    sys.path.insert(0,str(path.parent))
    runpy.run_path(str(path),run_name='__main__')
"""


def manifest():
    """Honor the finite file inventory in a distributed copy."""
    path = BASE/'SHA256SUMS'
    if path.is_file():
        from ..astra.replay import check_manifest
        check_manifest(BASE)
    else:
        check((BASE/'paper/c5/verify_feedback.py').is_file(),'missing review bundle SHA256SUMS')


def child(command, *flags, script=False, verbose=False, quiet=False):
    code = str(ROOT.relative_to(BASE)/command) if script else (
        command if command.startswith('paper.') or command=='unittest' else PKG+'.'+command)
    env = {"PYTHONUTF8":"1", "PYTHONNOUSERSITE":"1","LC_ALL":"C","PYTHONHASHSEED":"0"}
    for key in ('SystemRoot','TMPDIR','TEMP','TMP'):
        if key in os.environ:
            env[key] = os.environ[key]
    args = [sys.executable,'-B','-S','-c',CHILD,'script' if script else 'module',code,*map(str,flags)]
    before = monotonic()
    r = subprocess.run(args,cwd=BASE,env=env,capture_output=True,encoding='utf-8')
    if verbose or r.returncode:
        if r.stdout:
            print(r.stdout.rstrip(),flush=True)
        if r.stderr:
            print(r.stderr.rstrip(),file=sys.stderr,flush=True)
    check(r.returncode==0, f"replay failed for {command}, exit {r.returncode}")
    if not quiet:
        detail = [s for s in r.stderr.splitlines() if s.startswith('Ran ') and ' test' in s]
        print(f"  pass  {command:<38} {monotonic()-before:6.1f}s",*detail,flush=True)
    return r.stdout


def tests(quick=False,verbose=False):
    print('Offline controls and corruption tests',flush=True)
    names_file = ROOT/'integrity/test-modules.txt'
    files = names_file.read_text().splitlines()
    check(set(SHORT+STANDALONE)<=set(files) and len(set(files))==len(files)>=31,'test manifest')
    check(all((ROOT/(name.replace('.','/')+'.py')).is_file() for name in files),'missing test')
    names = list(SHORT) if quick else [x for x in files if x not in STANDALONE]
    child('unittest','-q',*[PKG+'.'+name for name in names],verbose=verbose)
    if not quick:
        # The independent recount uses adjacent modules with its own import root.
        for name in STANDALONE:
            child(name.replace('.','/')+'.py','-q',script=True,verbose=verbose)


def article(verbose=False):
    flags = () if (ROOT/'article/authors.txt').is_file() else ('--blind-only',)
    child('anchors.study',verbose=verbose)
    child('demo.build',verbose=verbose)
    child('demo.releases',verbose=verbose)
    child('demo.clients',verbose=verbose)
    child('usage_evidence.value',verbose=verbose)
    child('fieldguide.sheet',verbose=verbose)
    child('article.compose',*flags,verbose=verbose)
    child('supplement.compose',verbose=verbose)
    child('claims',verbose=verbose)


def ledger(name,flags,report,rows,verbose=False):
    """Reproduce trial-level ledgers outside the distributed copy."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'rows.jsonl.gz'
        data = child(name,*flags,'--ledger',path,script=name.endswith('.py'),verbose=verbose)
        check(gzip.decompress(path.read_bytes())==gzip.decompress((ROOT/rows).read_bytes()),
              'independent ledger changed '+rows)
    check(json.loads(data)==json.loads((ROOT/report).read_bytes()),'independent count changed '+report)


def calibration(verbose=False):
    for name in ('calibration_score','screen_score'):
        child(name,verbose=verbose)
    ledger('recount_edges',('--screens',),'recount_edges/screens.json','recount_edges/screens.jsonl.gz',verbose)
    child('integrity.agreement','--screens',verbose=verbose)


def plans(verbose=False):
    print('Frozen designs, source controls and exact comparisons',flush=True)
    child('integrity.check',verbose=verbose)
    child('usage','--plans',verbose=verbose)
    for module in ('corpus','distribution.check','transfer.references','trees.check','module_scope.context',
                   'identification.decks','identification.certify','identification.v2','related.check_design',
                   'balanced_history.schedules','proof_review.check','decision.reference','decision.figure',
                   'decision.verify','shortcuts.features','suite_strength.audit','exposure'):
        child(module,verbose=verbose)
    for module in ('lineage.verify','mechanical.control','mechanical.policies','mechanical.probes','doc_examples'):
        child(module,verbose=verbose)
    child('mech_audit/audit.py',script=True,verbose=verbose)
    child('independent.boundary',verbose=verbose)
    child('call_trace.study',verbose=verbose)
    child('call_trace.reconcile',verbose=verbose)
    child('optin.study',verbose=verbose)
    child('optin.control',verbose=verbose)
    child('optin_audit/features.py',script=True,verbose=verbose)
    child('optin_audit/controls.py','--sealed',script=True,verbose=verbose)
    child('optin_audit/verify.py','--sealed',script=True,verbose=verbose)
    child('option_census/census.py',script=True,verbose=verbose)
    child('upstream/verify.py','--check',script=True,verbose=verbose)
    child('paired_design',verbose=verbose)
    child('caller_test',verbose=verbose)
    child('caller_test.reconcile',verbose=verbose)
    child('layout_vote/independent.py',script=True,verbose=verbose)
    child('layout_vote.compare',verbose=verbose)
    witness = child('caller_test/witness.py',script=True,verbose=verbose)
    check(witness.encode()==(ROOT/'caller_test/witness.json').read_bytes(),"threshold witnesses")
    child('balanced_history.pairing','--design',verbose=verbose)
    child('exchange_check',verbose=verbose)
    child('js_evidence/audit.py',script=True,verbose=verbose)
    child('version_space.controls',verbose=verbose)
    child('usage_evidence.releases',verbose=verbose)
    child('usage_evidence.suites',verbose=verbose)
    child('version_space.queries',verbose=verbose)
    child('observability.study',verbose=verbose)
    child('display_audit/check.py','--all',script=True,verbose=verbose)
    child('retry_audit/verify.py',script=True,verbose=verbose)
    child('release_check/verify.py',script=True,verbose=verbose)
    child('js_compat.score','--check-design',verbose=verbose)
    for name in ('js_handoff.tool','js_handoff.dispatch','js_bound_check'):
        child(name,verbose=verbose)
    child('ninth_check/verify.py','--self-test',script=True,verbose=verbose)
    child('parameter_check/check.py','--self-test',script=True,verbose=verbose)
    child('related_update/verify.py',script=True,verbose=verbose)
    child('first_two/verify.py',script=True,verbose=verbose)
    child('depth/design.py',script=True,verbose=verbose)
    child('depth_check/check.py',script=True,verbose=verbose)
    child('mean_design/verify.py',script=True,verbose=verbose)
    for proof in ('verify','paired','uniform'):
        child('seven/'+proof+'.py',script=True,verbose=verbose)
    for proof in ('single','double'):
        child('fixed_180/'+proof+'.py',script=True,verbose=verbose)
    child('fixed_verify/proof.py',script=True,verbose=verbose)
    for proof in ('witness','critical','middle','audit'):
        child('adaptive_once/'+proof+'.py',script=True,verbose=verbose)
    child('adaptive_verify/verify.py',script=True,verbose=verbose)
    child('adaptive_middle/verify.py',script=True,verbose=verbose)
    child('middle_audit/audit.py',script=True,verbose=verbose)
    for depth in ('six','seven'):
        for root in ('adaptive_middle','middle_audit'):
            child(root+'/'+depth+'.py',script=True,verbose=verbose)
    child('depth_lab.compact',verbose=verbose)
    child('fixed_short/certificate.py',script=True,verbose=verbose)
    child('depth_lab.fixed',verbose=verbose)
    child('forecast_value.study',verbose=verbose)
    child('price_audit/audit.py',script=True,verbose=verbose)
    child('challenge',verbose=verbose)
    child('challenge.witness',verbose=verbose)
    child('challenge_audit/audit.py',script=True,verbose=verbose)
    child('depth_lab','table',verbose=verbose)
    child('independent/verify.py','--check',script=True,verbose=verbose)
    child('human/review.py','--check',script=True,verbose=verbose)
    child('migration_review/review.py','--check',script=True,verbose=verbose)
    child('js_review/review.py','--check',script=True,verbose=verbose)
    for module in ('migrations.sources','migrations.execution','compat_checks.verify','compat_tree.suite',
                   'migrations.design','compat_audit.roster'):
        child(module,verbose=verbose)
    child('compat_audit/controls.py',script=True,verbose=verbose)
    child('migration_usage','--plans',verbose=verbose)
    child('common_bits/verify.py',script=True,verbose=verbose)
    child('shortcuts.menus',verbose=verbose)
    child('retention_audit/verify.py',script=True,verbose=verbose)
    child('card_audit/verify.py',script=True,verbose=verbose)
    child('card_check/check.py',script=True,verbose=verbose)
    shared = child('coupled_check/verify.py',script=True,verbose=verbose)
    check(json.loads(shared)==json.loads((ROOT/'coupled_check/results.json').read_bytes()),
          'independent shared completions')
    child('card_law.study',verbose=verbose)
    child('card_law.report',verbose=verbose)
    child('coherence.study',verbose=verbose)
    child('coherence_audit.verify',verbose=verbose)
    child('shadow_audit/verify.py',script=True,verbose=verbose)
    child('query_recount/verify.py',script=True,verbose=verbose)
    child('retention.study',verbose=verbose)
    child('pivots.leakage',verbose=verbose)
    child('pivots.usage','--plans',verbose=verbose)
    child('pivots.length',verbose=verbose)
    child('pivots.menu',verbose=verbose)
    child('identity.usage','--plans',verbose=verbose)
    child('wording.usage','--plans',verbose=verbose)
    child('wording_audit.audit',verbose=verbose)
    child('full_rows.usage','--plans',verbose=verbose)
    child('rows_check','--plans',verbose=verbose)
    child('compact_design.feasible',verbose=verbose)
    child('compact.usage','--plans',verbose=verbose)
    child('compact_check','--plans',verbose=verbose)
    child('menu_order.usage','--plans',verbose=verbose)
    child('menu_recount/verify.py','--plans',script=True,verbose=verbose)
    child('dual_tally.usage','--plans',verbose=verbose)
    child('dual_audit/verify.py','--plans',script=True,verbose=verbose)
    child('three_cards.usage','--plans',verbose=verbose)
    child('three_check/verify.py',script=True,verbose=verbose)
    child('three_cards.reconcile',verbose=verbose)
    child('identity.reconcile',verbose=verbose)
    child('identity.price',verbose=verbose)
    child('identity_audit/check.py',script=True,verbose=verbose)
    child('pivot_audit/design.py',script=True,verbose=verbose)
    child('pivot_audit/batch.py',script=True,verbose=verbose)
    child('pivot_audit/bpe.py','--self-test',script=True,verbose=verbose)
    child('eight_min/witness.py',script=True,verbose=verbose)
    child('eight_audit/certificate.py',script=True,verbose=verbose)
    child('option_review.review','--check',verbose=verbose)
    child('edit_shape.study',verbose=verbose)
    child('lab_edit','check',verbose=verbose)
    child('lab_js','check',verbose=verbose)
    child('lab_js/verify.py',script=True,verbose=verbose)
    child('carryover/verify.py',script=True,verbose=verbose)
    child('cohort.recount',verbose=verbose)
    if (BASE/'data/c5/trajectories.jsonl').is_file():
        child('cohort.recount','--from-checkout',verbose=verbose)
    child('stopping.frontiers',verbose=verbose)
    child('stopping/verify.py',script=True,verbose=verbose)
    child('lab_more','check',verbose=verbose)
    child('transpositions.study','--design',verbose=verbose)
    child('transposition_audit/verify.py',script=True,verbose=verbose)
    child('query_audit/verify.py',script=True,verbose=verbose)
    child('planning_audit/verify.py','--check',script=True,verbose=verbose)
    child('power_limits.geometry',verbose=verbose)
    child('power_limits.sharp',verbose=verbose)
    child('power_limits.report',verbose=verbose)
    child('registration.known',verbose=verbose)
    child('release_calls/selfcheck.py',script=True,verbose=verbose)
    check(child('order_audit.audit',verbose=verbose)==(ROOT/'order_audit/certificate.tsv').read_text(),
          'realized position rules')
    child('order_check/verify_slots.py',script=True,verbose=verbose)
    for folder,report in [('floor_check','records.json'),('worst_check','certificate.json'),
                          ('triple','certificate.json'),('owner_limit','certificate.json')]:
        actual = child(folder+'/verify.py',script=True,verbose=verbose)
        check(json.loads(actual)==json.loads((ROOT/folder/report).read_bytes()),'power audit '+folder)
    child('recount_panel/recount.py','--plans-only',script=True,verbose=verbose)
    child('recount_transfer/recount.py','--plans-only',script=True,verbose=verbose)
    child('defaults/analyze.py',script=True,verbose=verbose)
    child('bridge.design',verbose=verbose)
    child('bridge_audit/audit.py',script=True,verbose=verbose)
    for name in ('recount_aux','recount_other','recount_edges'):
        child(name,'--preflight',verbose=verbose)
    calibration(verbose)


def panel(verbose=False):
    print('Closed history panel and independent counts',flush=True)
    child('rotation',verbose=verbose)
    child('panel_score',verbose=verbose)
    child('recount_panel/recount.py','--sealed','--compare','paper/astra_next/recount_panel/results.json',
          script=True,verbose=verbose)
    child('shortcuts.study','panel',verbose=verbose)
    child('rule_check','panel',verbose=verbose)
    child('transpositions.study',verbose=verbose)
    child('transposition_audit/verify.py','--sealed',script=True,verbose=verbose)
    child('integrity.agreement',verbose=verbose)
    child('readout.panel',verbose=verbose)
    child('noise_floor',verbose=verbose)
    child('reissue.design',verbose=verbose)
    child('reissue_check/audit.py','--design',script=True,verbose=verbose)
    child('demo.examples',verbose=verbose)


def reissued(verbose=False):
    """Two implementations of the selected-history second measurement."""
    child('reissue.score',verbose=verbose)
    check(json.loads(child('global_read/check.py',script=True,verbose=verbose)) ==
          json.loads((ROOT/'global_read/results.json').read_bytes()),'global reader results')
    alt = json.loads(child('reissue_check/audit.py','--sealed',script=True,verbose=verbose))
    report = json.loads((ROOT/'reissue/results.json').read_bytes())['profiles']
    labels = dict(received='n',valid='valid',distinct_histories='distinct',matches='same_action',
                  exact_text='same_text',disagreements='mismatch',first_utc='first_utc',
                  last_utc='last_utc',input_tokens='input_tokens',output_tokens='output_tokens',
                  service_seconds='seconds')
    check(alt['wire_matches']==130 and set(report)=={'g','t'},'audit roster')
    for key,r in report.items():
        cert = alt['eligibility'][key]
        check(alt['results'][key]=={a:r[b] for a,b in labels.items()},'reissue results '+key)
        check(r['all_match_bound']==cert['all_match_bound'] and r['n']==cert['planned']
              and r['minimum_disagreement']==cert['minimum_rate'], 'reissue bounds '+key)
        check(r['rejects_restricted_class']==(r['n']==r['same_action']), 'reissue event '+key)


def power(verbose=False):
    """Keep the synthetic design separate from its calibration on completed projects."""
    child('order_audit.lottery',verbose=verbose)
    child('planning.power','--check',verbose=verbose)
    with tempfile.TemporaryDirectory() as tmp:
        report,table = Path(tmp)/'sealed.json',Path(tmp)/'sealed.md'
        child('planning.power','--pilot',ROOT/'transfer/results.json',
              '--json',report,'--markdown',table,verbose=verbose)
        for p in (report,table):
            check(p.read_bytes()==(ROOT/'planning'/p.name).read_bytes(),'calibrated power '+p.name)


def results(verbose=False):
    from .retirement.close import gate
    states, _ = gate()
    print('Audited conditional studies',states,flush=True)
    calibration(verbose)
    panel(verbose)
    if states["reissue"] == "complete":
        reissued(verbose)
    print('Program outcomes and auxiliary measurements',flush=True)
    child('release_defaults/report.py',script=True,verbose=verbose)
    child('release_calls.score',verbose=verbose)
    child('release_calls.caller',verbose=verbose)
    child('default_audit/verify.py',script=True,verbose=verbose)
    for name,flags in [('transfer.grade',()),('transfer.score',()),('explorer.build',()),
                       ('extra_checks.study',('transfer',)),
                       ('version_space.replay',('transfer',)),('usage_evidence.deliveries',()),
                       ('deploy.study',()),('reply_law.study',()),('clarify.score',()),('extra_checks.study',('clarify',)),
                       ('version_space.replay',('clarify',)),
                       ('extra_checks.material',()),('extra_checks.examples',()),
                       ('extra_checks.impact',()),('extra_checks.positions',()),
                       ('extra_checks.bounds',()),('extra_checks.reconcile_bounds',()),
                       ('deploy.study',('--tickets',)),('card_law.report',('--sealed',)),('forecast.study',()),
                       ('forecast_value.study',('--sealed',)),('forecast_value.paired',()),
                       ('priors.replay',()),
                       ('balanced_history.study',()),('shortcuts.study',('cycle',)),
                       ('balanced_history.pairing',()),('exchange_check',('--sealed',)),('rule_check',('cycle',)),
                       ('js_transfer.grade',()),('js_transfer.score',()),('js_compat.score',()),
                       ('js_handoff.score',()),('js_bound_check',('--sealed',)),('js_import.study',()),
                       ('crossed.score',())]:
        child(name,*flags,verbose=verbose)
    child('extra_checks/recount_examples.py','--sealed',script=True,verbose=verbose)
    child('extra_checks/storage.py',script=True,verbose=verbose)
    child('caller_test','--sealed',verbose=verbose)
    child('caller_test.reconcile','--sealed',verbose=verbose)
    child('layout_vote.study','--sealed',verbose=verbose)
    child('layout_vote.compare','--sealed',verbose=verbose)
    child('readout.crossing',verbose=verbose)
    child('log_cues.study',verbose=verbose)
    child('demo.callers',verbose=verbose)
    child('ninth_check/verify.py','--sealed',script=True,verbose=verbose)
    child('js_import_audit/verify.py',script=True,verbose=verbose)
    child('visible_gate.study',verbose=verbose)
    child('visible_gate.comparators',verbose=verbose)
    child('visible_gate.memorize',verbose=verbose)
    child('visible_check/verify.py','--compare',ROOT/'visible_gate/results.json',script=True,verbose=verbose)
    child('joint_pairs/verify.py',script=True,verbose=verbose)
    child('coupled_modes.study',verbose=verbose)
    checks = [
        ('attribution.study',('--sealed',),'attribution/results.json'),
        ('alignment.study',('--sealed',),'alignment/results.json'),
        ('source_shift',('--sealed','--json'),'source_shift/results.json'),
        ('sensitivity',('paper/astra_next/transfer/results.json','--json'),'sensitivity/results.json'),
        ('sensitivity.exposure',('--json',),'sensitivity/subsets.json'),
        ('channel_shift',('--json',),'channel_shift/results.json'),
        ('recount_aux',('--sealed',),'recount_aux/results.json'),
        ('recount_other',('--sealed',),'recount_other/results.json')]
    for name,flags,output in checks:
        content = child(name,*flags,script=name.endswith('.py'),verbose=verbose)
        check(json.loads(content)==json.loads((ROOT/output).read_bytes()),'independent replay drift '+name)
    ledger('recount_transfer/recount.py',(),'recount_transfer/counts.json','recount_transfer/ledger.jsonl.gz',verbose)
    child('consistency_edit','transfer','--check',ROOT/'consistency_edit/transfer.json',verbose=verbose)
    child('central.derive',verbose=verbose)
    child('table_check/verify.py',script=True,verbose=verbose)
    mix = json.loads(child('sensitivity.resampling','--sealed',verbose=verbose))
    check(mix==json.loads(child('mix_check/verify.py','--sealed',script=True,verbose=verbose)),
          'paired owner resampling')
    child('paired',verbose=verbose)
    child('file_audit/verify.py','--grades',script=True,verbose=verbose)
    child('file_audit.recover',verbose=verbose)
    child('mailbox_control.study',verbose=verbose)
    child('mailbox_control.prices',verbose=verbose)
    child('client_bit.study',verbose=verbose)
    sizes = child('response_count/recount.py',script=True,verbose=verbose)
    check(sizes.encode()==(ROOT/'response_count/result.json').read_bytes(),'reply groups changed')
    child('demo.orders',verbose=verbose)
    if states["modules"] == "complete":
        child('module_scope.score',verbose=verbose)
        child('readout.locations',verbose=verbose)
        for check_step in ('probes','study','case_test','search','pipeline'):
            child('open_control.'+check_step,verbose=verbose)
        child('open_control/independent.py',script=True,verbose=verbose)
        ledger('recount_edges',('--modules',),'recount_edges/modules.json','recount_edges/modules.jsonl.gz',verbose)
        child('consistency_edit','modules','--check',ROOT/'consistency_edit/modules.json',verbose=verbose)
    child('consistency_aux',verbose=verbose)
    child('parameter_value',verbose=verbose)
    child('role_paths.study',verbose=verbose)
    child('role_paths.reconcile',verbose=verbose)
    child('ticket_audit',verbose=verbose)
    child('coherence.study','--sealed',verbose=verbose)
    child('coherence_audit.panel',verbose=verbose)
    child('consistency_other','--compare',ROOT/'consistency_other/results.json',verbose=verbose)
    child('query_value.study',verbose=verbose)
    child('query_recount/verify.py','--sealed',script=True,verbose=verbose)
    child('fee_value.study',verbose=verbose)
    child('demo.ask',verbose=verbose)
    child('fee_audit/verify.py',script=True,verbose=verbose)
    waived = child('shadow_audit/verify.py','--sealed',script=True,verbose=verbose)
    check(json.loads(waived)==json.loads((ROOT/'shadow_audit/results.json').read_bytes()),
          'independent client worlds')
    child('fee_value.reconcile',verbose=verbose)
    child('fee_value.threshold',verbose=verbose)
    child('fee_value/check_subsets.py',script=True,verbose=verbose)
    child('policy_frontier.study','--sealed',verbose=verbose)
    child('retention.study','--sealed',verbose=verbose)
    child('edit_shape.study','--sealed',verbose=verbose)
    child('mechanical.policies','--sealed',verbose=verbose)
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)/'readout'
        child('defaults/analyze.py','--sealed','--output',dest,script=True,verbose=verbose)
        contents = lambda path: {p.name:p.read_bytes() for p in path.iterdir()}
        check(contents(dest)==contents(ROOT/'defaults/readout'), 'matched defaults drift')
    if states["bridge"] == "complete":
        child('bridge.score',verbose=verbose)
        child('bridge_audit/audit.py','--sealed',script=True,verbose=verbose)
    if states["migrations"] == "complete":
        child('migrations.score',verbose=verbose)
        child('compat_audit.recount',verbose=verbose)
    if states['pivots'] == 'complete':
        child('pivots.score',verbose=verbose)
        child('pivots.length','--sealed',verbose=verbose)
        child('pivots.paired',verbose=verbose)
    if states['identity']=='complete':
        child('identity.score',verbose=verbose)
        child('identity.reconcile','--sealed',verbose=verbose)
        child('identity.price','--sealed',verbose=verbose)
    if states['wording'] != 'absent':
        child('retirement.score',verbose=verbose)
        child('wording_audit.audit','--sealed',verbose=verbose)
    if states['full_rows'] == 'complete':
        child('full_rows.score',verbose=verbose)
        child('rows_check','--sealed',verbose=verbose)
        child('full_rows.shape',verbose=verbose)
        child('full_rows/verify_shape.py',script=True,verbose=verbose)
    if states['compact'] != 'absent':
        child('compact.score',verbose=verbose)
        if states['compact']=='complete':
            child('compact_check','--sealed',verbose=verbose)
    child('referee_checks/history.py',script=True,verbose=verbose)
    child('referee_checks.edit',verbose=verbose)
    child('forecast_value.orientation',verbose=verbose)
    orientation = json.loads((ROOT/'forecast_value/orientation.json').read_bytes())
    two = child('dual_audit/verify.py','--retrospective',script=True,verbose=verbose)
    check(json.loads(two)=={k:z["tables"] for k,z in orientation.items()},'forecast orientation drift')
    child('menu_order.trigger',verbose=verbose)
    if states['menu_order']=='complete':
        child('menu_order.score',verbose=verbose)
        child('menu_recount/verify.py','--sealed',script=True,verbose=verbose)
    if states['dual_tally']=='complete':
        child('dual_tally.score',verbose=verbose)
        child('dual_audit/verify.py','--sealed',script=True,verbose=verbose)
    if states['three_cards']=='complete':
        child('three_cards.score',verbose=verbose)
        child('three_cards.reconcile','--sealed',verbose=verbose)
    article(verbose)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument('--quick',action='store_true',help='fast smoke tests and two interface screens')
    g.add_argument('--tests',action='store_true',help='all local control tests, no live services')
    g.add_argument('--design',action='store_true',help='plans, documented examples and reference checks')
    g.add_argument('--panel',action='store_true',help='sealed 11,040-choice panel alone')
    g.add_argument('--full',action='store_true',help='add historical replay, design proofs, simulations and tests')
    p.add_argument('--verbose',action='store_true')
    options = p.parse_args()
    v = options.verbose
    check(sys.version_info>=(3,11) and __debug__,'use Python 3.11 or newer without -O')
    manifest()
    if options.quick:
        tests(True,v)
        calibration(v)
        article(v)
        message = 'Fast checks only. Use default replay to verify the complete evidence.'
    elif options.tests:
        tests(False,v)
        message = 'Control tests passed.'
    elif options.design:
        plans(v)
        message = 'Design and reference checks passed. Unsealed measurements were not read.'
    elif options.panel:
        panel(v)
        message = 'Reproduced the closed history panel.'
    else:
        if options.full:
            child('paper.astra.replay',verbose=v)
            tests(False,v)
            plans(v)
            child('proof_review.omissions',verbose=v)
            child('shortcuts.verify',verbose=v)
        results(v)
        child("binding.check",verbose=v)
        if options.full:
            power(v)
        message = 'Reproduced the study from sealed model and execution receipts.'
    manifest()
    print(message,flush=True)


if __name__=='__main__':
    main()
