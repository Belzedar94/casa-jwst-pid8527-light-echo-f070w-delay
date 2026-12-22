"""Offline rehearsal of the frozen test. Every map is a public training epoch or a synthetic change of one; nothing here says anything about o044 or o045.

python -B prospective/rehearse.py     prints one line per case, runs the program itself on epoch files, exit code 0 if every case behaves as written
The same in-process cases are part of results.json (analyze.py calls cases()).
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evaluate as ev
from core import load, recentre

NV = 'NO VERDICT'


def item(obs, a, b, **kw):
    """An epoch file as build_epoch.py writes it."""
    w = {e['obs']: e for e in ev.SPEC['epochs']}.get(obs, dict(observed_mjd=60870.2))
    e = dict(obs=obs, spec_sha256=ev.SPEC_SHA, grid_centre=np.array(ev.SPEC['grid']['centre_ra_dec']), grid_pixel_arcsec=ev.SPEC['grid']['pixel_arcsec'], f444w=a.astype('f4'), f070w=b.astype('f4'))
    for k in ev.BANDS:
        e.update({'mjd_' + k: w['observed_mjd'], 'key_' + k: f'jwst/public/jw08527/L3/t/{obs}/jw08527-{obs}_t002_nircam_clear-{k}_i2d.fits', 'sci_sha256_' + k: '0' * 64, 'bunit_' + k: 'MJy/sr', 'map_sha256_' + k: hashlib.sha256(e[k].tobytes()).hexdigest()})
    e.update(kw)
    return e


def fixtures(F, CA, CB, obs):
    """Synthetic epochs: public maps of o010 and o012 with a delayed part added (0.0122652 x the F444W map of the epoch before)."""
    last = np.nan_to_num(recentre(CA[-1:])[0])
    A4, B4 = CA[obs.index('o010')], CB[obs.index('o010')]
    A5, B5 = CA[obs.index('o012')], CB[obs.index('o012')]
    n4 = np.nan_to_num(recentre(A4[None])[0])
    return dict(a4=A4, b4=B4 + np.float32(.0122652) * last, base4=B4, a5=A5, b5=B5 + np.float32(.0122652) * n4)


def holes(F, c, first, count):
    """Set a run of frozen pixels to missing."""
    i, j = np.nonzero(F['act'])
    c = c.copy()
    c[i[first:first + count], j[first:first + count]] = np.nan
    return c


def cases(F, CA, CB, obs):
    Q = fixtures(F, CA, CB, obs)
    n = int(F['act'].sum())
    need = int(np.ceil(ev.SPEC['min_coverage'] * n))
    a4, b4, a5, b5 = (Q[k] for k in ('a4', 'b4', 'a5', 'b5'))
    O4, O5 = item('o044', a4, b4), item('o045', a5, b5)
    out = []

    def case(name, items, expect, reason=''):
        """expect: verdict pair per epoch, None where any verdict (PASS or FAIL) is right. Same input, other file order, must give the same."""
        r = ev.judge(F, items)
        same = json.dumps(r) == json.dumps(ev.judge(F, items[::-1])) if len(items) > 1 else True
        got = {q['obs']: [q['verdict_1'], q['verdict_2']] for q in r}
        ok = same and set(got) == set(expect)
        for k, want in expect.items():
            ok = ok and all((g != NV) if w is None else g == w for g, w in zip(got.get(k, ['', '']), want))
        last = r[-1]
        why = last['reasons_1'] + [w for w in last['reasons_2'] if w not in last['reasons_1']]
        ok = ok and (reason in ' | '.join(why)) and all(bool(q['reasons_%d' % i]) == (q['verdict_%d' % i] == NV) for q in r for i in (1, 2))
        ok = ok and all((q[g]['primary'] is None) == bool(q[w]) for q in r if q['short'] for g, w in (('short', 'reasons_1'),))
        out.append(dict(case=name, ok=bool(ok), verdicts=got, reasons=why, coverage={q['obs']: q['coverage'] for q in r},
                        joint={q['obs']: {p['partner']: p['joint_coverage'] for g in ('short', 'long') for p in (q[g]['pairs'] if q[g] else [])} for q in r},
                        primary={q['obs']: [q[g]['primary'] if q[g] else None for g in ('short', 'near', 'long')] for q in r}))
    both = [NV, NV]
    case('o044 complete, delayed part added', [O4], dict(o044=['PASS', 'PASS']))
    case('o044 complete, no delayed part added', [item('o044', a4, Q['base4'])], dict(o044=['FAIL', 'PASS']))
    case('o044 at exactly the smallest allowed coverage', [item('o044', holes(F, a4, 0, n - need), b4)], dict(o044=[None, None]))
    case('o044 one pixel below the smallest allowed coverage', [item('o044', holes(F, a4, 0, n - need + 1), b4)], dict(o044=both), 'below 80')
    case('o044 with no usable pixel', [item('o044', np.full_like(a4, np.nan), np.full_like(b4, np.nan))], dict(o044=both), 'joint coverage 0.000 percent')
    case('o044 with no usable frozen pixel, rest of the map present', [item('o044', np.where(F['act'], np.nan, a4), b4)], dict(o044=both), 'joint coverage 0.000 percent')
    case('o044 with F444W identical to o043', [item('o044', CA[obs.index('o043')], b4)], dict(o044=both), 'denominator is not finite and positive')
    case('o045 without o044', [O5], dict(o045=both), 'required partner o044 not available')
    case('both complete', [O4, O5], dict(o044=['PASS', 'PASS'], o045=[None, None]))
    k = n - int(round(.4462 * n))
    case('o044 at 44.6 percent, o045 complete', [item('o044', holes(F, a4, 0, k), b4), O5], dict(o044=both, o045=both), 'pair with o044: joint coverage 44.6')
    case('30,000 different pixels missing in each', [item('o044', holes(F, a4, 0, 30000), b4), item('o045', holes(F, a5, 30000, 30000), b5)], dict(o044=[None, None], o045=both), 'pair with o044: joint coverage 70.254')
    t4 = ev.SPEC['epochs'][0]['observed_mjd']
    for d in (1, -8):
        case(f'o044 time stamps {d:+d} d in both filters', [item('o044', a4, b4, mjd_f444w=t4 + d, mjd_f070w=t4 + d)], dict(o044=both), 'not the frozen observation time')
    for b in ev.BANDS:
        case(f'o044 {b.upper()} time stamp alone +1 d', [item('o044', a4, b4, **{'mjd_' + b: t4 + 1})], dict(o044=both), 'the two filters do not share')
    case('o044 with a wrong time, o045 good', [item('o044', a4, b4, mjd_f070w=t4 + 1), O5], dict(o044=both, o045=both), 'required partner o044 not available')
    case('o044 given twice', [O4, O4], dict(o044=both), 'more than once')
    case('July epoch o027 offered as new', [item('o027', a4, b4)], dict(o027=both), 'not in the frozen list')
    case('grid centre rounded to 350.863', [item('o044', a4, b4, grid_centre=np.array([350.863, 56.8308]))], dict(o044=both), 'grid differs')
    case('unit Jy/pixel in one filter', [item('o044', a4, b4, bunit_f070w='Jy/pixel')], dict(o044=both), 'unit is not')
    case('file built with another spec', [item('o044', a4, b4, spec_sha256='1' * 64)], dict(o044=both), 'another spec.json')
    case('filters exchanged', [item('o044', a4, b4, key_f444w=O4['key_f070w'], key_f070w=O4['key_f444w'])], dict(o044=both), 'product key')
    case('map changed after it was built', [dict(O4, f070w=O4['f070w'] * 2)], dict(o044=both), 'recorded digest')
    old = {k: v for k, v in O4.items() if k != 'mjd_f070w'}
    case('second time stamp absent', [old], dict(o044=both), 'lacks mjd_f070w')

    # both outlier maps come from one finite mask: neighbouring outliers in different filters must both grow
    def add(ok, name, **kw):
        out.append(dict(case=name, ok=bool(ok), **kw))
    ys, xs = np.nonzero(F['act'][100:-100, 100:-104])
    fin = np.isfinite(a4) & np.isfinite(b4)
    y, x = next((i + 100, j + 100) for i, j in zip(ys, xs) if F['sky'][i + 98:i + 103, j + 98:j + 105].all() and ev.usable(F, a4, b4)[i + 98:i + 103, j + 98:j + 105].all())
    masks = []
    for first, second in ((0, 1), (1, 0)):
        c = [a4.copy(), b4.copy()]
        c[first][y, x] = 10
        c[second][y, x + 1] = 10
        masks.append(fin & ~ev.usable(F, *c))
    plus = np.zeros_like(fin)
    for j in (x, x + 1):
        plus[y, j - 1:j + 2] = plus[y - 1:y + 2, j] = True
    w = np.s_[y - 2:y + 3, x - 2:x + 4]
    add(np.array_equal(masks[0], masks[1]) and all(np.array_equal(m[w], plus[w]) for m in masks), 'adjacent outliers in different filters', missing_pixels=[int(m[w].sum()) for m in masks], row=int(y), column=int(x))
    lo, hi = ev.SPEC['pass_interval']
    e = np.nextafter
    add([ev.verdicts(v, 1., 0.)[0] for v in (lo, hi, e(lo, 0), e(hi, 1))] == ['PASS', 'PASS', 'FAIL', 'FAIL'], 'test 1 interval includes its ends and nothing more')
    add([ev.verdicts(.01, .01, v)[1] for v in (.01, e(.01, 0), e(.01, 1))] == ['FAIL', 'PASS', 'FAIL'], 'test 2 needs strictly less')
    mk = lambda o, d, c=1., q=1.: dict(partner=o, days=d, joint_coverage=c, numerator=.013, denominator=q)
    add(ev.group([mk('o043', 13.4), mk('o016', 42.)], [35, 50], ['o041'])[1] == ['required partner o041 not available at 35 to 50 d', 'partner o016 is not in the frozen list for 35 to 50 d'], 'a different partner cannot stand in for the frozen one')
    add(all(ev.group([mk('o043', 13.4, q=v)], [3, 20], ['o043'])[0]['primary'] is None for v in (0., -1., np.nan, np.inf)), 'zero, negative or non finite denominator')
    return out


def program(F, CA, CB, obs):
    """evaluate.py as a separate process with warnings as errors: verdict record, exit code 0, nothing on stderr."""
    Q = fixtures(F, CA, CB, obs)
    out = []
    with tempfile.TemporaryDirectory(prefix='rehearse_') as d:
        for name, a, b, want in (('complete', Q['a4'], Q['b4'], ['PASS', 'PASS']), ('no usable pixel', np.full_like(Q['a4'], np.nan), Q['b4'], [NV, NV])):
            p = os.path.join(d, name.replace(' ', '_') + '.npz')
            np.savez(p, **item('o044', a, b))
            r = subprocess.run([sys.executable, '-B', '-W', 'error::RuntimeWarning', '-W', 'error::DeprecationWarning', os.path.join(ev.HERE, 'evaluate.py'), p], capture_output=True, text=True)
            g = json.loads(r.stdout)['epochs'][0] if r.returncode == 0 else {}
            out.append(dict(case='program, ' + name, ok=r.returncode == 0 and r.stderr == '' and [g['verdict_1'], g['verdict_2']] == want, returncode=r.returncode, stderr=r.stderr[-300:]))
    return out


if __name__ == '__main__':
    F = ev.training()
    A, _, o = load('luna', 'f444w')
    B, _, _ = load('luna', 'f070w')
    res = cases(F, A, B, o) + ([] if '--cases' in sys.argv else program(F, A, B, o))
    for r in res:
        print('ok  ' if r['ok'] else 'MISS', r['case'], '|', ', '.join(f"{k} {v[0]} / {v[1]}" for k, v in r.get('verdicts', {}).items()), '|', '; '.join(r.get('reasons', []))[:230])
        if '-v' in sys.argv:
            print('    ', r)
    print(f"{sum(r['ok'] for r in res)}/{len(res)} cases behave as written")
    sys.exit(0 if all(r['ok'] for r in res) else 1)
