"""Frozen evaluation of new Luna epochs (o044, o045). Amendment 1, written before their public release; nothing below may change afterwards.

As a program:  python -B prospective/evaluate.py NEW.npz [MORE.npz ...]
NEW.npz is made by prospective/build_epoch.py. One JSON record per epoch is printed, each test with PASS, FAIL or NO VERDICT and the reasons. No network.
prospective/spec.json alone sets visits, times, partners, grid, windows, limits and frozen values. It is loaded here and compared with the training
cubes, never rewritten. The 24 pixel filter and the noise and clipping multipliers (30, 8, 6) are written in freeze() and series().
"""
import hashlib
import json
import os
import sys
import numpy as np
from scipy.ndimage import binary_dilation
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'scripts'))
from core import RAW, bright_map, highpass, load, recentre, select

SPEC_FILE = os.path.join(HERE, 'spec.json')
with open(SPEC_FILE, 'rb') as _f:
    _raw = _f.read()
SPEC = json.loads(_raw)
SPEC_SHA = hashlib.sha256(_raw).hexdigest()
BANDS = ('f444w', 'f070w')


def check_grid():
    """The written grid must be the grid of the training cubes, digit for digit."""
    g = SPEC['grid']
    for b in BANDS:
        with np.load(os.path.join(RAW, f'luna_{b}.npz')) as z:
            c, p, s = [float(v) for v in z['centre']], float(z['pixel_arcsec']), float(z['step'])
        if c != g['centre_ra_dec'] or p != g['pixel_arcsec'] or s != g['storage_step']:
            raise ValueError(f'spec grid {g["centre_ra_dec"]} differs from the {b} training grid {c}')


def freeze(CA, CB, t, obs, bright):
    """Everything taken from the training epochs. Series are filtered but not yet centred."""
    CA, CB = recentre(CA), recentre(CB)
    act, sky, led = select(CA, CB, bright)
    X = np.stack([highpass(c, sky, 24)[act] for c in CA])
    Y = np.stack([highpass(c, sky, 24)[act] for c in CB])
    lim = float(6 * 1.4826 * np.median(np.abs(Y - Y.mean(0))))
    rng = [(C.min(0), C.max(0), k * 1.4826 * float(np.median(np.abs(C[:, sky] - np.median(C[:, sky], 0))))) for C, k in ((CA, 30), (CB, 8))]
    return dict(act=act, sky=sky, ledger=led, sx=X.sum(0), sy=Y.sum(0), n=len(X), lim=lim, range=rng, series=[(o, float(u), x, y) for o, u, x, y in zip(obs, t, X, Y)])


def training():
    """Frozen state from the 12 training epochs, compared with the numbers in the spec."""
    check_grid()
    A, t, o = load('luna', 'f444w')
    B, _, _ = load('luna', 'f070w')
    F = freeze(A, B, t, o, bright_map('luna'))
    check_state(F)
    return F


def check_state(F):
    z = SPEC['frozen']
    ok = [s[0] for s in F['series']] == SPEC['training_epochs'] and int(F['act'].sum()) == z['pixels'] and int(F['sky'].sum()) == z['clean_sky']
    ok = ok and np.allclose([F['lim'], *(r[2] for r in F['range'])], [z['f070w_clip'], *z['artefact_cuts']], rtol=1e-6, atol=0)
    if not ok:
        raise ValueError('training state differs from the frozen numbers in spec.json')


def usable(F, a, b):
    """Finite in both bands and not an artefact. Both outlier maps come from the same finite mask; their union is grown once."""
    fin = np.isfinite(a) & np.isfinite(b)
    out = np.zeros(fin.shape, bool)
    for c, (lo, hi, cut) in zip((a, b), F['range']):
        v = np.where(fin, c, 0)
        out |= fin & F['sky'] & ((v > hi + cut) | (v < lo - cut))
    return fin & ~binary_dilation(out)


def series(F, a, b):
    """One new epoch through the frozen filter. NaN where the epoch has no data."""
    a, b = (c - np.nanmedian(c) if np.isfinite(c).any() else c for c in (a, b))
    ok = usable(F, a, b)
    m = F['sky'] & ok
    x, y = highpass(a, m, 24)[F['act']], highpass(b, m, 24)[F['act']]
    bad = ~ok[F['act']]
    x[bad], y[bad] = np.nan, np.nan
    return x, y


def pair(new, p, mx, my, lim):
    """Sums of one epoch pair over the pixels that are finite in both filters of both epochs. No division here."""
    e = [(x - mx, np.clip(y - my, -lim, lim)) for _, _, x, y in ((p, new) if p[1] < new[1] else (new, p))]
    (x1, y1), (x2, y2) = e
    ok = np.isfinite(x1 + x2 + y1 + y2)
    return dict(partner=p[0], days=float(abs(new[1] - p[1])), joint_pixels=int(ok.sum()), joint_coverage=float(ok.mean()),
                numerator=float((x1[ok] * y2[ok] - x2[ok] * y1[ok]).sum()), denominator=float(((x1[ok] - x2[ok])**2).sum() / 2))


def group(pairs, window, required=None):
    """Eligibility of every pair is settled first. The ratio is formed only when nothing is missing."""
    lo, hi = window
    sel = [p for p in pairs if lo <= p['days'] < hi]
    names, why = [p['partner'] for p in sel], []
    if len(set(names)) != len(names):
        why.append('repeated partner epoch')
    if required is not None:
        why += [f'required partner {o} not available at {lo} to {hi} d' for o in required if o not in names]
        why += [f'partner {o} is not in the frozen list for {lo} to {hi} d' for o in names if o not in required]
    if not sel:
        why.append(f'no partner epoch at {lo} to {hi} d')
    for p in sel:
        if not p['joint_coverage'] >= SPEC['min_coverage']:
            why.append(f"pair with {p['partner']}: joint coverage {100 * p['joint_coverage']:.3f} percent is below {100 * SPEC['min_coverage']:.0f}")
        elif not (np.isfinite(p['numerator']) and np.isfinite(p['denominator']) and p['denominator'] > 0):
            why.append(f"pair with {p['partner']}: denominator is not finite and positive")
    q = dict(partners=names, pairs=sel, primary=None, mean_of_ratios=None)
    if not why:
        n, d = [p['numerator'] for p in sel], [p['denominator'] for p in sel]
        q.update(primary=sum(n) / sum(d), mean_of_ratios=float(np.mean(np.divide(n, d))))
    return q, why


def verdicts(s, n, l, w1=(), w2=()):
    """Test 1: inclusive interval. Test 2: strictly long below near. Two separate verdicts, never merged."""
    lo, hi = SPEC['pass_interval']
    v1 = 'NO VERDICT' if w1 or s is None else 'PASS' if lo <= s <= hi else 'FAIL'
    v2 = 'NO VERDICT' if w2 or n is None or l is None else 'PASS' if l < n else 'FAIL'
    return v1, v2


def evaluate(F, obs, mjd, a, b, extra=(), earlier_only=True, required=None):
    """required=None is for retrospective use on public epochs; o044 and o045 always go through judge()."""
    x, y = series(F, a, b)
    new = (obs, float(mjd), x, y)
    mx, my = (F['sx'] + x) / (F['n'] + 1), (F['sy'] + y) / (F['n'] + 1)
    P = [pair(new, p, mx, my, F['lim']) for p in list(F['series']) + list(extra) if p[0] != obs and (p[1] < new[1] or not earlier_only)]
    r = required or {}
    (s, w1), (n, wn), (l, wl) = (group(P, SPEC[k], r.get(k)) for k in ('pairs_short_d', 'pairs_near_d', 'pairs_long_d'))
    v1, v2 = verdicts(s['primary'], n['primary'], l['primary'], w1, wn + wl)
    return dict(obs=obs, coverage=float(np.isfinite(x).mean()), short=s, near=n, long=l, verdict_1=v1, verdict_2=v2, reasons_1=w1, reasons_2=wn + wl), new


def problems(e, want):
    """Identity checks on one epoch file. Any entry in the returned list means NO VERDICT, and no use as a partner."""
    why, g = [], SPEC['grid']
    need = ['obs', 'spec_sha256', 'grid_centre', 'grid_pixel_arcsec'] + [f'{k}_{b}' for b in BANDS for k in ('mjd', 'key', 'sci_sha256', 'bunit', 'map_sha256')] + list(BANDS)
    miss = [k for k in need if k not in e]
    if miss:
        return ['epoch file lacks ' + ', '.join(miss)]
    if str(e['spec_sha256']) != SPEC_SHA:
        why.append('epoch file was built with another spec.json')
    if [float(v) for v in np.ravel(e['grid_centre'])] != g['centre_ra_dec'] or float(e['grid_pixel_arcsec']) != g['pixel_arcsec']:
        why.append('grid differs from the frozen grid')
    for b in BANDS:
        c = e[b]
        if c.shape != (g['size'],) * 2 or c.dtype.kind != 'f':
            why.append(f'{b}: wrong map shape or type')
        elif hashlib.sha256(np.ascontiguousarray(c, '<f4').tobytes()).hexdigest() != str(e['map_sha256_' + b]):
            why.append(f'{b}: map does not match its recorded digest')
        m = float(e['mjd_' + b])
        if not abs(m - want['observed_mjd']) <= SPEC['time_tolerance_d']:
            why.append(f"{b}: time stamp {m:.5f} is not the frozen observation time {want['observed_mjd']:.5f}")
        if str(e['bunit_' + b]) != SPEC['unit']:
            why.append(f'{b}: unit is not ' + SPEC['unit'])
        if not str(e['key_' + b]).endswith(f"jw08527-{want['obs']}_t002_nircam_clear-{b}_i2d.fits") or len(str(e['sci_sha256_' + b])) != 64:
            why.append(f'{b}: product key or digest')
    if not abs(float(e['mjd_f444w']) - float(e['mjd_f070w'])) <= SPEC['band_time_tolerance_d']:
        why.append('the two filters do not share one observation time')
    return why


def judge(F, items):
    """All epoch files of one run together, in any order."""
    listed = {e['obs']: e for e in SPEC['epochs']}
    ids = [str(e['obs']) if 'obs' in e else '?' for e in items]
    done, out = [], []
    for ob in sorted(set(ids), key=lambda o: (listed[o]['observed_mjd'] if o in listed else np.inf, o)):
        e = items[ids.index(ob)]
        if ob not in listed:
            why = ['epoch is not in the frozen list']
        elif ids.count(ob) > 1:
            why = ['epoch identifier given more than once']
        else:
            why = problems(e, listed[ob])
        if why:
            out.append(dict(obs=ob, coverage=None, short=None, near=None, long=None, verdict_1='NO VERDICT', verdict_2='NO VERDICT', reasons_1=why, reasons_2=why))
            continue
        r, new = evaluate(F, ob, float(e['mjd_f444w']), e['f444w'], e['f070w'], done, required=listed[ob]['partners'])
        done.append(new)
        out.append(r)
    return out


def main(paths):
    items = []
    for p in paths:
        with np.load(p, allow_pickle=False) as z:
            items.append({k: z[k] for k in z.files})
    print(json.dumps(dict(spec_sha256=SPEC_SHA, epochs=judge(training(), items)), indent=1, allow_nan=False))


if __name__ == '__main__':
    main(sys.argv[1:])
