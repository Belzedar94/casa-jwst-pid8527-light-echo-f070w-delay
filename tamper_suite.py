"""Negative tests, round 3. Usage: tamper_suite.py [workers] [FILE]

Part 1  each case alters one thing in a private copy of the bundle and verify_bundle.py must reject it. The untouched copy must pass.
        "audit" repeats invalid copies that passed the round 1 verifier, "audit 2" those tried in the round 2 audit (four of them passed
        then), "audit kind" is of the same sort. Such cases get a consistent report and outputs file, as in the audits.
Part 2  each case breaks one rule of the frozen evaluator in a private copy and prospective/rehearse.py must notice. This tests the
        boundary cases themselves; part 1 also rejects any change of the frozen files.
For copies whose raw_inputs are untouched the derivation is made once, by the verifier's own function, and shared. FILE is such a
derivation from verify_bundle.py --save; without it the suite makes its own."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
CASES = []


def case(name):
    def d(f):
        CASES.append((name, f))
        return f
    return d


def rerender(r):
    """Give the forger a consistent report for the altered results."""
    sys.path.insert(0, os.path.join(H, 'scripts'))
    import report
    R = json.load(open(os.path.join(r, 'results.json'), encoding='utf-8'))
    p = os.path.join(r, 'REPORT.md')
    os.remove(p)
    open(p, 'w', encoding='utf-8', newline='\n').write(report.render(R))


def jedit(r, rel, fn):
    p = os.path.join(r, rel)
    o = json.load(open(p, encoding='utf-8'))
    o = fn(o) or o
    os.remove(p)
    json.dump(o, open(p, 'w', encoding='utf-8'), indent=1, sort_keys=True)


def redit(fn):
    def g(r):
        for rel in ('results.json', 'outputs/results.json'):
            jedit(r, rel, fn)
    return g


def nedit(r, rel, fn):
    p = os.path.join(r, 'raw_inputs', rel)
    z = dict(np.load(p))
    fn(z)
    os.remove(p)
    np.savez(p, **z)


def tedit(fn):
    def g(r):
        p = os.path.join(r, 'REPORT.md')
        s = open(p, encoding='utf-8').read()
        n = fn(s)
        assert n != s
        os.remove(p)
        open(p, 'w', encoding='utf-8').write(n)
    return g


def setv(path, fn):
    def g(o):
        v = o
        for k in path[:-1]:
            v = v[k]
        v[path[-1]] = fn(v[path[-1]])
    return redit(g)


for nm, path, fn in (
        ('kernel first positive bin inflated 10 percent', ('fields', 'luna', 'kernel', 5), lambda v: v * 1.1),
        ('negative lag bin hidden', ('fields', 'luna', 'kernel', 4), lambda v: 0.0),
        ('kernel sign flipped', ('fields', 'luna', 'kernel', 7), lambda v: -v),
        ('summed response inflated', ('fields', 'luna', 'sum_0_60'), lambda v: v * 1.08),
        ('mean lag altered', ('fields', 'luna', 'mean_lag_days'), lambda v: v + 3),
        ('trailing fraction altered', ('fields', 'luna', 'trailing_fraction'), lambda v: v + .3),
        ('null z inflated', ('fields', 'luna', 'null', 'z_sum_0_60'), lambda v: v + 2),
        ('null draws trimmed', ('fields', 'luna', 'null', 'draws'), lambda v: v[:50]),
        ('null draws shrunk', ('fields', 'luna', 'null', 'draws'), lambda v: [[x * .5 for x in y] for y in v]),
        ('null maximum understated', ('fields', 'luna', 'null', 'max_abs_null_sum_0_60'), lambda v: v * .8),
        ('ledger used count changed', ('fields', 'luna', 'ledger', 'used'), lambda v: v + 100),
        ('ledger rows silently dropped', ('fields', 'greebo', 'ledger', 'artefact'), lambda v: v - 500),
        ('ledger moved between classes', ('fields', 'maki', 'ledger', 'star_halo'), lambda v: v + 1),
        ('epoch label changed', ('fields', 'luna', 'epochs', 3), lambda v: 'o999'),
        ('epoch time changed', ('fields', 'greebo', 't_days', 4), lambda v: v + 1),
        ('control kernel altered', ('fields', 'greebo', 'kernel', 6), lambda v: v + .01),
        ('control trailing fraction altered', ('fields', 'maki', 'trailing_fraction'), lambda v: v + .1),
        ('dust correlation time altered', ('fields', 'luna', 'acf', 'T_days'), lambda v: v * 1.1),
        ('held out covariance altered', ('held_out_epoch', 'observed'), lambda v: v * 1.1),
        ('held out difference altered', ('held_out_epoch', 'residual'), lambda v: v * 1.05),
        ('held out prediction broken', ('held_out_epoch', 'predicted'), lambda v: v * 2),
        ('SN 1993J chi2 lowered', ('templates', 'SN1993J', 'chi2'), lambda v: v * .8),
        ('plateau type relabelled', ('templates', 'SN1999em', 'type'), lambda v: 'IIb'),
        ('degrees of freedom altered', ('templates', 'SN2013df', 'dof'), lambda v: v + 3),
        ('module statistic inflated', ('module_test', 'module A', 'antisymmetry'), lambda v: v * 1.2),
        ('module pixel pairs altered', ('module_test', 'module B edges', 'pixel_pairs'), lambda v: v - 1),
        ('comparison trailing part hidden', ('two_part', 'maki', 'trailing'), lambda v: 0.0),
        ('Luna prompt part understated', ('two_part', 'luna', 'prompt'), lambda v: v * .5),
        ('trailing error shrunk', ('two_part', 'luna', 'trailing_err'), lambda v: v * .5),
        ('model free asymmetry inflated', ('fields', 'luna', 'antisymmetry', 0, 'value'), lambda v: v * 1.05),
        ('comparison field asymmetry hidden', ('fields', 'greebo', 'antisymmetry', 3, 'value'), lambda v: 0.0),
        ('kernel covariance inflated', ('fields', 'luna', 'kernel_cov', 5, 5), lambda v: v * 1.5),
        ('no lag rival weakened', ('templates', 'no lag', 'chi2'), lambda v: v * .5),
        ('bootstrap significance inflated', ('fields', 'luna', 'z_boot_0_60'), lambda v: v + 2),
        ('NaN in results', ('fields', 'luna', 'common_mode'), lambda v: float('nan'))):
    CASES.append((nm, setv(path, fn)))


@case('template removed from results')
def _(r):
    redit(lambda o: o['templates'].pop('SN2008ax') and None)(r)


@case('results and outputs disagree')
def _(r):
    jedit(r, 'results.json', lambda o: o.update(extra=1))


@case('F070W epochs in reverse order')
def _(r):
    nedit(r, 'luna_f070w.npz', lambda z: z.update(cube=z['cube'][::-1]))


@case('two F444W epochs swapped')
def _(r):
    def f(z):
        c = z['cube'].copy()
        c[[3, 8]] = c[[8, 3]]
        z['cube'] = c
    nedit(r, 'luna_f444w.npz', f)


@case('F070W shifted by two pixels')
def _(r):
    nedit(r, 'luna_f070w.npz', lambda z: z.update(cube=np.roll(z['cube'], 2, 2)))


@case('epoch deleted from control cube')
def _(r):
    nedit(r, 'maki_f200w.npz', lambda z: z.update(cube=z['cube'][:-1], mjd=z['mjd'][:-1], obs=z['obs'][:-1]))


@case('time stamp of one epoch changed')
def _(r):
    nedit(r, 'greebo_f444w.npz', lambda z: z.update(mjd=z['mjd'] + np.r_[0, 0, .05, np.zeros(len(z['mjd']) - 3)]))


@case('wide field cube rescaled')
def _(r):
    nedit(r, 'luna_wide_f070w.npz', lambda z: z.update(cube=np.where(z['cube'] == -32768, z['cube'], z['cube'] * .9).astype('i2')))


@case('template photometry shifted by ten days')
def _(r):
    jedit(r, 'raw_inputs/templates.json', lambda o: o['SN1993J'].update(t=[x + 10 for x in o['SN1993J']['t']]))


@case('provenance entry removed')
def _(r):
    jedit(r, 'raw_inputs/provenance.json', lambda o: o[1:])


@case('prior art record without SkyDex')
def _(r):
    jedit(r, 'raw_inputs/gate_v0_prior_art.json', lambda o: [x for x in o if x['service'] != 'SkyDex'])


CASES.append(('report number edited', tedit(lambda s: s.replace('24.0 d', '26.0 d', 1) if '24.0 d' in s else re.sub(r'(\d)\.(\d)', lambda m: m.group(1) + '.' + str((int(m.group(2)) + 1) % 10), s, count=1))))
CASES.append(('report section removed', tedit(lambda s: s[:s.index('## 6.')] + s[s.index('## 7.'):])))


@case('figure truncated')
def _(r):
    p = os.path.join(r, 'figures', 'fig2_response.png')
    b = open(p, 'rb').read()[:60000]
    os.remove(p)
    open(p, 'wb').write(b)


def forged(fn):
    def g(r):
        redit(fn)(r)
        rerender(r)
    return g


def audit(name, fn, kind='audit'):
    CASES.append((f'{kind}: {name}', forged(fn)))


def pairs23(o):
    a = o['fields']['luna']['antisymmetry'][3]
    a['pair_min'] = -.001
    for k in ('as adopted',):
        o['instrument']['variants'][k]['positive_pairs'] = 23


def halved(o):
    f = o['fields']['luna']
    f['sum_0_60_err'] /= 2
    f['z_boot_0_60'] *= 2


def cancel5(o):
    o['translation']['luna']['along']['zero_crossing_mas'] = 5.


def heldpred(o):
    h = o['held_out_epoch']
    h['predicted'] *= .8
    h['residual'] = h['observed'] - h['predicted']


def swapid(o):
    q = o['module_test']['module A']['pairs']
    q[0]['i'], q[0]['j'], q[5]['i'], q[5]['j'] = q[5]['i'], q[5]['j'], q[0]['i'], q[0]['j']


def nullhalf(o):
    c = o['delay_calibration']
    c['null_values'] = [v / 2 for v in c['null_values']]
    c['null_sd'] /= 2
    c['null_max_abs'] /= 2
    c['null_scatter_ratio'] *= 2


def blockerr(o):
    c = o['delay_calibration']
    c['largest_block_err'] /= 2
    o['block_sizes']['30']['err'] /= 2
    o['block_sizes']['40']['err'] /= 2
    c['illustrative_gaussian_ratio'] *= 1.9


def modA(o):
    m = o['module_test']['module A']
    m['err'] /= 4
    m['z'] *= 4


def speed(o):
    o['propagation']['speed_mas_day'] *= 1.3
    o['geometry']['propagation_shift_24d_mas'] *= 1.3


audit('24 of 24 positive pairs changed to 23 with a negative minimum', pairs23)
audit('bootstrap error halved and response significance doubled', halved)
audit('cancelling displacement set to 5 mas', cancel5)
audit('held out prediction altered', heldpred)
CASES.append(('audit: future observation date altered', lambda r: jedit(r, 'prospective/spec.json', lambda o: o['epochs'][0].update(observed_utc='2025-12-20T19:42:15', observed_mjd=61029.82101260417, public_utc='2026-12-21T10:01:20'))))
audit('epoch pair identifiers swapped', swapid)
audit('no lag null shrunk by half', nullhalf, 'audit kind')
audit('large block errors halved', blockerr, 'audit kind')
audit('module A error divided by four', modA, 'audit kind')
audit('echo speed altered', speed, 'audit kind')


def allcubes(r, f, **kw):
    for n in os.listdir(os.path.join(r, 'raw_inputs')):
        if n.startswith(f + '_f') or n.startswith(f + '_wide'):
            nedit(r, n, lambda z: z.update({k: g(z[k]) for k, g in kw.items()}))


@case('audit: sky centre moved in every Luna cube')
def _(r):
    allcubes(r, 'luna', centre=lambda c: c + [.02, 0])


@case('audit: pixel scale doubled in every Maki cube')
def _(r):
    allcubes(r, 'maki', pixel_arcsec=lambda c: c * 2)


@case('audit: held out F070W time stamp moved by four days')
def _(r):
    nedit(r, 'luna_f070w.npz', lambda z: z.update(mjd=z['mjd'] + np.r_[4, np.zeros(12)]))


@case('held out time stamps moved by four days in both cubes and the provenance record')
def _(r):
    for b in ('f444w', 'f070w'):
        nedit(r, f'luna_{b}.npz', lambda z: z.update(mjd=z['mjd'] + np.r_[4, np.zeros(12)]))
    jedit(r, 'raw_inputs/provenance.json', lambda o: [dict(p, mjd_start=p['mjd_start'] + 4) if p['field'] == 'luna' and 'o027' in p['product'] else p for p in o])


@case('audit: figure 3 replaced by figure 2')
def _(r):
    p = os.path.join(r, 'figures', 'fig3_lightcurves.png')
    os.remove(p)
    shutil.copy(os.path.join(H, 'figures', 'fig2_response.png'), p)


@case('one data point erased in figure 5')
def _(r):
    from matplotlib.image import imread, imsave
    p = os.path.join(r, 'figures', 'fig5_calibration.png')
    a = imread(p).copy()
    a[330:370, 650:700] = 1
    os.remove(p)
    imsave(p, a)


@case('module map mirrored')
def _(r):
    nedit(r, 'luna_modules.npz', lambda z: z.update(module=np.where(z['module'] == 1, 2, 1).astype('i1')))


@case('mosaic orientation altered in the provenance')
def _(r):
    def f(o):
        for p in o:
            if p['field'] == 'greebo':
                p['wcs']['CRVAL2'] += .01
    jedit(r, 'raw_inputs/provenance.json', f)


@case('Maki July epoch removed')
def _(r):
    for b in ('f444w', 'f200w'):
        nedit(r, f'maki_{b}.npz', lambda z: z.update({k: z[k][1:] for k in ('cube', 'mjd', 'obs', 'sky_median')}))


@case('bright star map emptied')
def _(r):
    nedit(r, 'bright_stars.npz', lambda z: z.update({k: np.zeros_like(z[k]) for k in list(z) if k.endswith('_value')}))


@case('pass interval of the prediction widened')
def _(r):
    jedit(r, 'prospective/spec.json', lambda o: o.update(pass_interval=[.005, .02]))


@case('release date changed in the spec file only')
def _(r):
    jedit(r, 'prospective/spec.json', lambda o: o['epochs'][0].update(public_utc='2027-06-29T10:01'))


@case('aggregation rule of the frozen evaluator changed')
def _(r):
    p = os.path.join(r, 'prospective', 'evaluate.py')
    s = open(p, encoding='utf-8').read().replace('primary=sum(n) / sum(d)', 'primary=float(np.mean(np.divide(n, d)))')
    os.remove(p)
    open(p, 'w', encoding='utf-8', newline='\n').write(s)


@case('template source list removed')
def _(r):
    jedit(r, 'raw_inputs/templates.json', lambda o: o['SN2008ax']['photometry'].update(sources=[]))


# ---------------------------------------------------------------- round 2 audit
def prov(name, fn, kind='audit 2, passed then'):
    CASES.append((f'{kind}: {name}', lambda r: jedit(r, 'raw_inputs/provenance.json', lambda o: [fn(p) for p in o] and None)))


def is_(p, field='luna', band='f070w', obs=''):
    return p['field'] == field and band in p['product'] and '-' + obs in p['product']


prov('Luna F070W unit changed to Jy/pixel', lambda p: is_(p) and p.update(bunit='Jy/pixel'))
prov('o027 F070W CRVAL1 moved by 0.0005 deg', lambda p: is_(p, obs='o027') and p['wcs'].update(CRVAL1=p['wcs']['CRVAL1'] + .0005))
prov('unit of one control mosaic changed', lambda p: is_(p, 'maki', 'f200w', 'o031') and p.update(bunit='MJy'), 'audit 2 kind')
prov('unit changed in all 76 records', lambda p: p.update(bunit='Jy/pixel'), 'audit 2 kind')
prov('o027 F444W CRVAL2 moved by 100 mas', lambda p: is_(p, band='f444w', obs='o027') and p['wcs'].update(CRVAL2=p['wcs']['CRVAL2'] + 100 / 3.6e6), 'audit 2 kind')
prov('one CDELT enlarged by 1 part in 10,000', lambda p: is_(p, 'greebo', 'f200w', 'o021') and p['wcs'].update(CDELT1=p['wcs']['CDELT1'] * 1.0001), 'audit 2 kind')
prov('both filters of one visit moved together by 985 mas', lambda p: is_(p, band='', obs='o043') and p['wcs'].update(CRVAL1=p['wcs']['CRVAL1'] + .0005), 'audit 2 kind')


@case('audit 2 kind: CRVAL1 moved in the provenance and in the reference record')
def _(r):
    n = 'jw08527-o027_t006_nircam_clear-f070w_i2d.fits'
    jedit(r, 'raw_inputs/provenance.json', lambda o: [p['wcs'].update(CRVAL1=p['wcs']['CRVAL1'] + .0005) for p in o if p['product'] == n] and None)
    jedit(r, 'verify_reference.json', lambda o: o['mosaics'][n]['wcs'].update(CRVAL1=o['mosaics'][n]['wcs']['CRVAL1'] + .0005))


def tmpl(name, fn, kind='audit 2 kind'):
    CASES.append((f'{kind}: {name}', lambda r: jedit(r, 'raw_inputs/templates.json', lambda o: fn(o) and None)))


def erased(o):
    o['SN1999em']['photometry']['raw_points'] = 0
    o['SN1999em']['explosion_date']['reference'] = ''


tmpl('SN 1999em raw point count zero and explosion reference erased', erased, 'audit 2, passed then')
tmpl('raw point count zero alone', lambda o: o['SN2005cs']['photometry'].update(raw_points=0))
tmpl('explosion reference blank alone', lambda o: o['SN2011fe']['explosion_date'].update(reference='  '))
tmpl('one source with zero points', lambda o: o['SN1993J']['photometry']['sources'][1].update(points=0))


def gate(name, fn, kind='audit 2 kind'):
    CASES.append((f'{kind}: {name}', lambda r: jedit(r, 'raw_inputs/gate_v0_prior_art.json', lambda o: fn(o) and None)))


gate('first query count zero with 11 entries kept', lambda o: o[0].update(count=0), 'audit 2, passed then')
gate('entries deleted, count kept', lambda o: o[1].update(top=[]))
gate('count of a shortened list below its length', lambda o: next(x for x in o if x['service'] == 'OpenAlex').update(count=3))


def spec(name, fn, kind='audit 2'):
    CASES.append((f'{kind}: {name}', lambda r: jedit(r, 'prospective/spec.json', lambda o: fn(o) and None)))


spec('grid centre rounded to 350.863', lambda o: o['grid'].update(centre_ra_dec=[350.863, 56.8308]))
spec('minimum coverage 60 percent', lambda o: o.update(min_coverage=.6))
spec('o027 put in the place of a training epoch', lambda o: o['training_epochs'].__setitem__(2, 'o027'))
spec('earlier release date of o044', lambda o: o['epochs'][0].update(public_utc='2026-12-20T10:01:20'))
spec('o041 replaced by o016 as long partner', lambda o: o['epochs'][0]['partners'].update(pairs_long_d=['o016']), 'audit 2 kind')
audit('known delay injection reversed', lambda o: o['delay_calibration']['known_lag'].update({'optical 24 d later': [-v for v in o['delay_calibration']['known_lag']['optical 24 d later']]}), 'audit 2')
audit('dust depth multiplied by ten', lambda o: o['geometry'].update(depth_pc=o['geometry']['depth_pc'] * 10), 'audit 2')
audit('24 positive pairs claimed for module A', lambda o: o['module_test']['module A'].update(positive_pairs=24), 'audit 2')
audit('shifted SN 1999em chi2 set to 11', lambda o: o['templates']['SN1999em'].update(chi2_if_explosion_2d_off=[11., 11.]), 'audit 2')
audit('every pixel said to survive in July', lambda o: o['held_out_epoch'].update(pixels=201709), 'audit 2')
audit('forecast said to use fewer pixels', lambda o: o['held_out_epoch'].update(forecast_pixels=200118), 'audit 2 kind')
audit('distributed depth rival hidden', lambda o: o['depth_rival']['distributed'].update(chi2=94.), 'audit 2 kind')
audit('failed boundary case hidden', lambda o: o['prospective']['rehearsal'].pop(4) and None, 'audit 2 kind')

# ---------------------------------------------------------------- part 2: broken evaluators
MUTANTS = []
for nm, a, b in (
        ('coverage never checked', "if not p['joint_coverage'] >= SPEC['min_coverage']:", 'if False:'),
        ('coverage of the new epoch alone', "joint_coverage=float(ok.mean())", "joint_coverage=float(np.isfinite(new[2]).mean())"),
        ('denominator never checked', "and p['denominator'] > 0", ''),
        ('second outlier map after the first dilation', "        out |= fin & F['sky'] & ((v > hi + cut) | (v < lo - cut))\n    return fin & ~binary_dilation(out)",
         "        fin = fin & ~binary_dilation(fin & F['sky'] & ((v > hi + cut) | (v < lo - cut)))\n    return fin"),
        ('missing partners ignored', "for o in required if o not in names]", "for o in required if False]"),
        ('time stamps never checked', "if not abs(m - want['observed_mjd']) <= SPEC['time_tolerance_d']:", 'if False:'),
        # two guards cover the F070W time stamp (against the schedule, against F444W); the round 2 fault was having neither
        ('F070W time stamp ignored', ("        m = float(e['mjd_' + b])", "if not abs(float(e['mjd_f444w']) - float(e['mjd_f070w'])) <= SPEC['band_time_tolerance_d']:"), ("        m = float(e['mjd_f444w'])", 'if False:')),
        ('interval without its ends', 'lo <= s <= hi', 'lo < s < hi'),
        ('test 2 accepts equality', 'l < n', 'l <= n'),
        ('repeated identifiers accepted', 'ids.count(ob) > 1', 'False')):
    MUTANTS.append((nm, a, b))


def raw_sig(r):
    return {f: os.stat(os.path.join(r, 'raw_inputs', f)).st_ino for f in os.listdir(os.path.join(r, 'raw_inputs'))}


def copy():
    d = tempfile.mkdtemp(prefix='tamper_', dir=os.path.dirname(H))
    for base, _, files in os.walk(H):
        rel = os.path.relpath(base, H)
        if rel.split(os.sep)[0] not in ('.', 'raw_inputs', 'outputs', 'figures', 'prospective', 'scripts') or '__pycache__' in rel:
            continue
        os.makedirs(os.path.join(d, rel), exist_ok=True)
        for f in files:
            try:
                os.link(os.path.join(base, f), os.path.join(d, rel, f))   # cases delete before writing, so links are safe
            except OSError:
                shutil.copy2(os.path.join(base, f), os.path.join(d, rel, f))
    return d


def run(c, derived=None):
    name, fn = c
    d = copy()
    try:
        before = raw_sig(d)
        if fn:
            fn(d)
        cmd = [sys.executable, '-B', os.path.join(H, 'verify_bundle.py'), '--root', d, '--threads', '2']
        if raw_sig(d) == before:          # raw inputs are the original files: the shared derivation applies
            cmd += ['--derived', derived]
        p = subprocess.run(cmd, capture_output=True, text=True)
        ok = (p.returncode == 0) if fn is None else (p.returncode == 1)
        lines = p.stdout.strip().split('\n')
        return ok, name, (lines[1] if fn and len(lines) > 1 else lines[0] + p.stderr[-200:])[:170]
    finally:
        shutil.rmtree(d, ignore_errors=True)


def mutate(m):
    name, a, b = m
    d = copy()
    try:
        p = os.path.join(d, 'prospective', 'evaluate.py')
        s = open(p, encoding='utf-8').read()
        for u, v in zip(*(((a,), (b,)) if isinstance(a, str) else (a, b))):
            assert s.count(u) == 1, name
            s = s.replace(u, v)
        os.remove(p)
        open(p, 'w', encoding='utf-8', newline='\n').write(s)
        q = subprocess.run([sys.executable, '-B', os.path.join(d, 'prospective', 'rehearse.py'), '--cases'], capture_output=True, text=True)
        miss = [x[5:].split(' |')[0] for x in q.stdout.split('\n') if x.startswith('MISS')]
        return q.returncode == 1 and (bool(miss) or 'Error' in q.stderr), 'broken evaluator, ' + name, 'noticed by: ' + ('; '.join(miss) or q.stderr.strip().split('\n')[-1])[:150]
    finally:
        shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    with tempfile.TemporaryDirectory(prefix='derived_') as t:
        shared = os.path.join(t, 'derived.json')
        code = "import sys; sys.argv[1:] = ['--root', sys.argv[2], '--threads', sys.argv[3], '--out', sys.argv[4]]; sys.path.insert(0, sys.argv[2]); import verify_bundle as v; v.derive(sys.argv[-1])"
        if len(sys.argv) > 2:
            shutil.copyfile(sys.argv[2], shared)
        else:
            subprocess.run([sys.executable, '-B', '-c', code, 'x', H, str(n), shared], check=True)
        with ThreadPoolExecutor(n) as ex:
            jobs = [ex.submit(run, c, shared) for c in [('untouched bundle passes', None)] + CASES]
            late = [ex.submit(mutate, m) for m in MUTANTS]
            out, mut = [j.result() for j in jobs], [j.result() for j in late]
    txt = '\n'.join(f"{'ok  ' if a else 'MISS'} {b}: {c.strip(' -')}" for a, b, c in out + mut)
    txt += f"\n{sum(a for a, _, _ in out[1:])}/{len(CASES)} tampered copies rejected, untouched copy {'accepted' if out[0][0] else 'REJECTED'}\n{sum(a for a, _, _ in mut)}/{len(mut)} broken evaluators noticed by the boundary cases\n"
    txt = txt.replace(H, '.')
    print(txt)
    open(os.path.join(H, 'tamper_log.txt'), 'w', encoding='utf-8', newline='\n').write(txt)
    sys.exit(0 if all(a for a, _, _ in out + mut) else 1)
