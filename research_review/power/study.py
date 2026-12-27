"""SYNTHETIC DATA only. Reproduce the planning study using Python 3.11 and C++17."""
from dataclasses import dataclass, replace
from functools import cache
from math import atan, comb, cos, pi, sin, sqrt
from pathlib import Path
from statistics import NormalDist
import argparse
import csv
import io
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
N = (10, 15, 20, 30, 40, 50, 75, 100)
DELTA = (-20., -15., -10., -5., -2.5, 0., 2.5, 5., 10., 15., 20.)
REPS = 10000
SEED = 48106712
TAG = 'SYNTHETIC DATA'


@dataclass(frozen=True)
class Scenario:
    name: str = 'reference'
    q: float = .70       # probability the files differ on this check
    f: float = .06       # both fail
    p: float = .50       # pre-invalid conditional withheld loss given different verdicts
    d: float = .35       # conditional pre-invalid paired discordance
    h: float = .04       # task variation in conditional gain
    copy: float = .50    # probability of a common latent pair across all layouts
    v: float = .02       # invalid decision rate in each arm
    mode: int = 0
    invalid_only: bool = False


SCENARIOS = (
    Scenario(),
    Scenario('independent_layout_draws', copy=0),
    Scenario('repeated_pair', copy=1),
    Scenario('lower_baseline', p=.35),
    Scenario('higher_baseline', p=.65),
    Scenario('high_discordance', d=.60),
    Scenario('high_heterogeneity', d=.50, h=.20),
    Scenario('frequent_invalid', v=.15, d=.40),
    Scenario('invalid_only', v=.20, invalid_only=True),
    Scenario('sparse_signals', q=.25, d=.16, h=.02, copy=.90, v=.005),
    Scenario('related_pairs', mode=1),
    Scenario('asymmetric', mode=2),
)
MASKS = ('uid_stop_05', 'uid_stop_20', 'file_05', 'file_informative', 'whole_task_10',
         'v2_stop_05', 'v2_stop_20')


@cache
def critical(n):
    """95% Student t cutoff via t = sqrt(df)*tan(theta) and cosine recurrence."""
    def area(x):
        a, b = x, sin(x)
        for i in range(2, n-1):
            a, b = b, (sin(x)*cos(x)**(i-1)+(i-1)*a)/i
        return b
    left, right = 0., 20.
    for _ in range(63):
        mid = (left+right)/2
        if area(atan(mid/sqrt(n-1))) < .95*area(pi/2):
            left = mid
        else:
            right = mid
    return (left+right)/2


def parameters(s, delta):
    if s.mode == 2:
        return 0., 0., 0.
    b = s.q*s.p+s.f
    if s.invalid_only:
        return s.v+delta/(2*(1-b)), s.v-delta/(2*(1-b)), 0.
    return s.v, s.v, delta/(s.q*(1-s.v))


def moments(s, delta):
    """Analytic check on the simulator. Sum conditional moments over latent task classes."""
    if s.mode == 2:
        helpful = (delta+.25)/1.25
        w, z = helpful, (1-helpful)/4
        disc = w+z
        var_g = helpful*(1-helpful)*1.25**2
    else:
        vw, vs, g = parameters(s, delta)
        assert 0 <= min(vw, vs) <= max(vw, vs) <= 1 and s.q+s.f <= 1
        w = z = disc = cross = 0.
        types = [(1-s.q-s.f, [(0,0,1)]), (s.f, [(1,1,1)])]
        for rate in (g+s.h, g-s.h):
            help_, harm = (s.d+rate)/2, (s.d-rate)/2
            joint = [(1,0,help_), (0,1,harm), (1,1,s.p-help_), (0,0,1-s.p-harm)]
            if min(p for _,_,p in joint) < 0:
                return None
            types.append((s.q/2, joint))
        for weight, atoms in types:
            mu = second = 0.
            for a, b, prob in atoms:
                x, y = a or vw, b or vs
                w += weight*prob*x
                z += weight*prob*y
                disc += weight*prob*(x+y-2*x*y)
                mu += prob*(x-y)
                second += prob*(x-y)**2
            cross += weight*(s.copy*second+(1-s.copy)*mu*mu)
        var_g = (disc+3*cross)/4 - delta**2
    assert abs(w-z-delta) < 1e-12
    var_x = disc-delta**2
    rho = ((w+z-disc)/2-w*z)/sqrt(w*(1-w)*z*(1-z))
    return dict(true_w_pp=100*w, true_s_pp=100*z, discordance=disc, paired_corr=rho,
                layout_icc=(4*var_g/var_x-1)/3, repo_sd_pp=100*sqrt(var_g))


def compile_worker(directory):
    exe = Path(directory)/'simulate'
    flags = ['-std=c++17', '-pthread', '-ffp-contract=off', '-O3', '-Wall', '-Wextra']
    if sys.platform == 'darwin':
        sdk = subprocess.check_output(['xcrun', '--show-sdk-path'], text=True).strip()
        flags += ['-isystem', sdk+'/usr/include/c++/v1']
    subprocess.run(['c++', *flags, str(HERE/'simulate.cpp'), '-o', str(exe)], check=True)
    return exe


def grid(reps=REPS):
    for i,s in enumerate(SCENARIOS):
        for j,n in enumerate(N):
            for k,pp in enumerate(DELTA):
                delta = pp/100
                params = parameters(s, delta)
                theory = moments(s, delta)
                if theory is None:
                    continue  # impossible effects in a low-discordance process
                cell = (i*len(N)+j)*len(DELTA)+k
                seed = SEED+cell
                worker = [cell,n,reps,s.mode,int(i==0),seed,delta,s.q,s.f,s.p,
                          s.d,s.h,s.copy,*params,critical(n)]
                factor = 1+2*(n//2)/n if s.mode==1 else 1
                head = dict(label=TAG, scenario=s.name, n=n, delta_pp=pp,
                            within_cap=int(n<=30), reps=reps, seed=seed, **theory,
                            theoretical_se_pp=theory['repo_sd_pp']*sqrt(factor/n))
                yield worker, head


def read_rows(exe, workers, reps=REPS):
    spec = list(grid(reps))
    lines = '\n'.join(' '.join(map(str,values)) for values,_ in spec)+'\n'
    out = subprocess.run([str(exe),str(workers)],input=lines,text=True,
                         capture_output=True,check=True).stdout
    full, masked = [], []
    for (values,row), line in zip(spec,out.splitlines(),strict=True):
        nums = iter(map(float,line.split()))
        assert next(nums)==values[0]
        def mean(d,key):
            d[key] = next(nums)
            d[key+'_mcse'] = next(nums)
        def probability(d,key):
            x = next(nums)
            d[key] = x
            d[key+'_mcse'] = sqrt(x*(1-x)/reps)
        for key in ('mean_gain_pp','mean_w_pp','mean_s_pp','mean_discordance_pp'):
            mean(row,key)
        for method in ('paired_t','repo_boot','naive'):
            probability(row,method+'_reject')
            probability(row,method+'_coverage')
            mean(row,method+'_width_pp')
        probability(row,'sign_flip_reject')
        probability(row,'zero_variance')
        full.append(row)
        if values[4]:
            for mechanism in MASKS:
                m = {k:row[k] for k in ('label','scenario','n','delta_pp','within_cap','reps','seed')}
                m['mechanism'] = mechanism
                mean(m,'width_pp')
                for key in ('includes_zero','aligned','opposite','direction_identified'):
                    probability(m,key)
                if m['delta_pp']==0:
                    for k in ('aligned','opposite','aligned_mcse','opposite_mcse'):
                        m[k]=''
                masked.append(m)
        assert next(nums,None) is None
    return full, masked


def thresholds(full):
    z = NormalDist().inv_cdf(.975)+NormalDist().inv_cdf(.8)
    rows = []
    for scenario in SCENARIOS:
        for n in N:
            group = [x for x in full if x['scenario']==scenario.name and x['n']==n]
            null = next(x for x in group if x['delta_pp']==0)
            for method in ('paired_t', 'repo_boot', 'sign_flip'):
                key = method+'_reject'
                out = dict(label=TAG, scenario=scenario.name, n=n, within_cap=int(n<=30),
                           method=method, null_rejection=null[key],
                           normal_benchmark_pp=z*null['theoretical_se_pp'])
                for factor, direction in ((1,'positive'),(-1,'negative')):
                    alt=sorted((x for x in group if x['delta_pp']*factor>0),
                               key=lambda x:abs(x['delta_pp']))
                    out['max_grid_'+direction+'_pp']=abs(alt[-1]['delta_pp'])
                    for suffix, penalty in (('',0),('_minus_2mcse',2)):
                        out['first_80_'+direction+suffix+'_pp']=next(
                            (abs(x['delta_pp']) for x in alt
                             if x[key]-penalty*x[key+'_mcse']>=.80), '')
                rows.append(out)
    return rows


def yield_table():
    for size in (10,20,30):
        for p in (.01,.03,.05,.10,.20,.33,.50,.75,1.):
            probs=[comb(size,j)*p**j*(1-p)**(size-j) for j in range(size+1)]
            assert abs(sum(probs)-1)<1e-12
            yield dict(label=TAG,complete_repos=size,hypothetical_rate=p,
                       expected_n=size*p,p_zero=probs[0],p_ge_5=sum(probs[5:]),
                       p_ge_10=sum(probs[10:]),p_ge_15=sum(probs[15:]),
                       p_ge_20=sum(probs[20:]),p_ge_30=sum(probs[30:]))


def table(rows):
    result = io.StringIO()
    writer = csv.DictWriter(result,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:format(v,'.10g') if isinstance(v,float) else v for k,v in row.items()})
    return result.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--write',action='store_true')
    modes.add_argument('--verify',action='store_true')
    parser.add_argument('--workers',type=int,default=4,choices=range(1,33))
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        full,masked=read_rows(compile_worker(tmp),args.workers)
    files = {HERE.parent/'POWER_RESULTS.csv':table(full),
             HERE/'missingness.csv':table(masked), HERE/'mde.csv':table(thresholds(full)),
             HERE/'yield.csv':table(list(yield_table()))}
    sys.path.insert(0,str(HERE))
    from stress import data
    files[HERE/"dependent_yield.csv"]=table(list(data()))
    from figures import charts
    files.update({HERE/k:v for k,v in charts(full,masked).items()})
    for path,content in files.items():
        if args.write:
            path.write_bytes(content.encode())
        elif path.read_bytes()!=content.encode():
            raise SystemExit('Mismatch at '+str(path))
    print(TAG, len(full),'cells,',REPS,'draws per cell,',len(files),'files',
          'written' if args.write else 'verified')


if __name__=='__main__':
    main()
