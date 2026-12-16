"""Verify the extension locally. No live services, code execution from archives or writes."""
from ..replay import child
from ..record import check
from .plan import RUNS


def main():
    check({p.name for p in RUNS.iterdir() if p.is_dir()}==
          {phase+'_'+key for phase in ('dev','release') for key in ('t','g','c','m')} |
          {phase+'_'+key for phase in ('pickdev','pickrelease') for key in ('t','m')},
          'roster inventory')
    child('binding.closure')
    for module in ('release_expansion.verify','release_expansion.owners','release_expansion.context',
                   'source_patch','runtime_pairs.score','paired_audit','binding.score',
                   'binding.crosscheck','binding.diagnostics','binding_sensitivity'):
        child(module)
    child('human_extension/review.py','check',script=True)
    child('human_extension/test_review.py',script=True)
    child('unittest','-q',*['paper.astra_next.'+m for m in (
        'source_patch.test_patch','source_patch.test_replay','runtime_pairs.test_score',
        'release_expansion.test_release_expansion','paired_audit.test_audit',
        'binding.test_plan','binding.test_lab','binding.test_score','binding_sensitivity.test_analysis')])
    from ..article.bindings import profiles
    check(len(list(profiles()))==4,'incomplete display')
    print('Reconciled 60 installations, 4 full release rosters, a separate partial roster and synthetic controls. Human ratings pending.')


if __name__=='__main__':
    main()
