"""Semantic verifier, round 3. The manifest is not consulted. Exit code 0 means every check passed.

Stage 1  every number of results.json is compared with a fresh derivation from raw_inputs (all bootstraps, null draws, injections, module
         split, translation curves, forecast and boundary cases of the frozen test are rerun, with the scripts next to this file).
Stage 2  REPORT.md must equal what the results give; the five figures are drawn again and compared pixel by pixel. The frozen test (spec,
         evaluator, builder, shared estimator) must match the digests below, and its dates, grid and thresholds the values below.
Stage 3  raw inputs against each other and against verify_reference.json: units, time stamps, sky coordinates of every mosaic to 1 mas,
         registration of the two filters of each visit to 60 mas, exact grid centres, stored footprint, small cubes against the wide ones,
         template counts and references, search record counts.
Stage 4  headline numbers recomputed by a second, separately written code path in this file.

This checks the supplied record. It does not authenticate the archive, and stage 1 repeats the bundle's own code.

verify_bundle.py [--root DIR] [--threads N] [--derived FILE] [--save FILE]
--derived reuses a derivation made earlier from the same raw_inputs (tamper_suite.py uses it for copies whose raw_inputs are untouched).
--save keeps a copy of the fresh derivation of this run.
"""
import os
for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_v] = '1'
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, uniform_filter
from scipy.optimize import curve_fit

HERE = os.path.dirname(os.path.abspath(__file__))


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


ROOT = os.path.abspath(arg('--root', HERE))
THREADS = arg('--threads', '4')
BAD = []
FIGS = ('fig1_echo_movie', 'fig2_response', 'fig3_lightcurves', 'fig4_robustness', 'fig5_calibration')
CENTRE = dict(luna=(350.8625, 56.8308), greebo=(350.25, 58.2011), maki=(347.675, 59.9219))
SHORT = dict(luna='f070w', greebo='f200w', maki='f200w')
SCHEDULE = [('o044', '2025-12-28T19:42:15', 61037.82101260417, '2026-12-29T10:01:20', dict(pairs_short_d=['o042', 'o043'], pairs_near_d=['o043'], pairs_long_d=['o041'])),
            ('o045', '2026-01-13T08:30:23', 61053.35443886574, '2027-01-13T14:40:09', dict(pairs_short_d=['o043', 'o044'], pairs_near_d=['o044'], pairs_long_d=['o042']))]
TRAINING = ['o009', 'o010', 'o011', 'o012', 'o013', 'o014', 'o046', 'o015', 'o016', 'o041', 'o042', 'o043']
UNIT = 'MJy/sr'
WCS_TOL, TIE_TOL = 1., 60.      # mas: header against frozen record; F070W or F200W mosaic centre against F444W, after the field median
# raw R band points and adopted explosion date (MJD) of each template
TEMPLATES = dict(SN1993J=(309, 49073.5), SN2008ax=(31, 54528.3), SN2011dh=(67, 55712.9), SN2013df=(36, 56447.3), SN2016gkg=(27, 57651.2), SN1999em=(169, 51475.6), SN2005cs=(93, 53548.5), SN1994I=(99, 49439.0), SN2011fe=(123, 55796.7), SN2013ej=(166, 56496.9))
KEPT = dict(arXiv=None, OpenAlex=10, Zenodo=8, SkyDex=20)      # how many hits of a query the search record keeps (None: all)
FROZEN = {  # digests of the frozen test and of the reference record
    'prospective/spec.json': 'ce1a9e2e126eee8b50b2469c8095749323307b0f1ba52257ad473483321cddcd',
    'prospective/evaluate.py': '1265a2c79a7759f8adc0fe12ce6cb2f538474a6582ebea9eae6f9e4563177838',
    'prospective/build_epoch.py': 'e47b4e231b2b34487bc1c405c8ec3980bf75e633c1d0c4898480fbe72015d13f',
    'prospective/rehearse.py': '02e4f03c372e211f8167541663992b576345e4b372a4d6fc0b9210a46efe02d5',
    'scripts/core.py': 'daa58b26419394368b782b121eb711f56d5615ca517bad092aeaa7265df633f7',
    'verify_reference.json': '3785e5d43bb002de2bc6d01c6a2fa6cc4b08558664ee903f36b0c35b6bc6bb26',
}


def check(ok, msg):
    if not ok:
        BAD.append(msg)


def near(a, b, rel, msg, floor=0.0):
    check(isinstance(b, (int, float)) and not isinstance(b, bool) and abs(a - b) <= rel * abs(a) + floor, f'{msg}: recomputed {a:.6g}, file {b!r}')


def unique(pairs):
    if len({k for k, _ in pairs}) != len(pairs):
        raise ValueError('repeated key in JSON')
    return dict(pairs)


def nofloat(x):
    raise ValueError('non finite number in JSON: ' + x)


def box(v, m, s):
    w = uniform_filter(m.astype('f8'), s)
    return np.where(m, v - uniform_filter(np.where(m, v, 0), s) / np.maximum(w, .05), 0)


def series(A, B, bright):
    """Independent reimplementation of the pixel ledger and filtered series."""
    foot = np.isfinite(A).all(0) & np.isfinite(B).all(0)
    oa, ob = np.sort(A, 0), np.sort(B, 0)
    st = binary_dilation(np.where(np.isfinite(oa[1]), oa[1], 9) > .1201, iterations=4)
    st |= binary_dilation(np.where(np.isfinite(ob[1]), ob[1], 9) > .1001, iterations=5)
    m = foot & ~st
    art = np.zeros_like(m)
    for C, o, k in ((A, oa, 30), (B, ob, 8)):
        lim = k * 1.4826 * np.median(np.abs(C[:, m] - np.median(C[:, m], 0)))
        for d in (o[-1] - o[-2], o[1] - o[0]):
            art |= binary_dilation(np.where(np.isfinite(d), d, 9) > lim)
    art &= m
    m = m & ~art
    s = np.maximum(np.clip(np.sort(np.where(np.isfinite(B), B, 0), 0)[1], 0, None), bright)
    halo = np.zeros_like(m)
    for th, r in ((.1001, 4), (.5001, 9), (2.0001, 18), (8.0001, 36), (30.0001, 64)):
        k = s > th
        if r > 9:
            k = k & (uniform_filter(k.astype('f4'), 3) > .6)
        if k.any():
            halo |= distance_transform_edt(~k) <= r
    halo &= m
    sky = m & ~halo
    v = np.sqrt(gaussian_filter(np.where(sky, np.where(np.isfinite(A), A, 0).std(0), 0), 3) / np.maximum(gaussian_filter(sky.astype('f4'), 3), .05))
    act = sky & (v >= np.quantile(v[sky], .7))
    X = np.stack([box(c, sky, 24)[act] for c in A])
    Y = np.stack([box(c, sky, 24)[act] for c in B])
    X, Y = X - X.mean(0), Y - Y.mean(0)
    lim = 6 * 1.4826 * np.median(np.abs(Y))
    led = dict(raw=foot.size, outside_common_footprint=(~foot).sum(), static_source=(foot & st).sum(), artefact=art.sum(), star_halo=halo.sum(), low_dust_activity=(sky & ~act).sum(), used=act.sum())
    return X, np.clip(Y, -lim, lim), {k: int(v) for k, v in led.items()}


def kernel(X, Y, t):
    n = len(t)
    P = np.eye(n) - 1 / n
    npx = X.shape[1]
    S, C = X @ X.T / npx, X @ Y.T / npx
    d = np.abs(np.subtract.outer(t, t))

    def f(_, a, T, p, w):
        return (P @ (a * np.exp(-(d / T)**p) + w * np.eye(n)) @ P).ravel()
    q = curve_fit(f, None, S.ravel(), p0=[np.trace(S) / n, 25, 1, np.trace(S) / n * .05], bounds=([0, 2, .3, 0], [1, 300, 2, 1]))[0]
    cols = []
    for lo in range(-75, 105, 15):
        M = np.zeros((n, n))
        for u in lo + (np.arange(8) + .5) * 15 / 8:
            M += q[0] * np.exp(-(np.abs(t[None] - t[:, None] - u) / q[1])**q[2]) / 8
        cols.append((P @ M @ P).ravel())
    cols.append((P @ P).ravel())
    return np.linalg.lstsq(np.array(cols).T, C.ravel(), rcond=None)[0], q


def compare(a, b, path=''):
    """a derived, b file."""
    if len(BAD) > 20:
        return
    if isinstance(a, dict):
        check(isinstance(b, dict) and set(a) == set(b), f'{path}: keys differ')
        if isinstance(b, dict):
            for k in a:
                if k in b:
                    compare(a[k], b[k], f'{path}/{k}')
    elif isinstance(a, list):
        check(isinstance(b, list) and len(a) == len(b), f'{path}: length differs')
        if isinstance(b, list):
            for i, (x, y) in enumerate(zip(a, b)):
                compare(x, y, f'{path}/{i}')
    elif isinstance(a, float):
        near(a, b, 1e-9 if abs(a) > 1e4 else 1e-4, path, 1e-9)
    else:
        check(type(a) is type(b) and a == b, f'{path}: derived {a!r}, file {b!r}')


def read(rel):
    return json.loads(open(os.path.join(ROOT, rel), encoding='utf-8').read(), parse_constant=nofloat, object_pairs_hook=unique)


def cube(name):
    with np.load(os.path.join(ROOT, 'raw_inputs', name + '.npz')) as z:
        return {k: z[k] for k in z.files}


def values(z, k):
    c = z['cube'][k].astype('f8') * float(z['step'])
    c[z['cube'][k] == -32768] = np.nan
    return c - np.array([np.nanmedian(v) for v in c])[:, None, None]


def basis(ra, de):
    ra, de = np.radians([ra, de])
    return np.array([[-np.sin(ra), np.cos(ra), 0], [-np.sin(de) * np.cos(ra), -np.sin(de) * np.sin(ra), np.cos(de)], [np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)]])


def matrix(w):
    return np.array([[w['PC1_1'], w['PC1_2']], [w['PC2_1'], w['PC2_2']]]) * w['CDELT1']


def to_mosaic(centre, n, y, x, w):
    """Grid pixel -> sky (inverse tangent projection) -> column and row of a mosaic, written out by hand."""
    s = np.radians(.125 / 3600)
    v = np.array([-(x - (n - 1) / 2) * s, (y - (n - 1) / 2) * s, np.ones(len(x))])
    u = basis(w['CRVAL1'], w['CRVAL2']) @ basis(*centre).T @ v
    i = np.linalg.solve(matrix(w), np.degrees(u[:2] / u[2]))
    return i[0] + w['CRPIX1'] - 1, i[1] + w['CRPIX2'] - 1


def direction(w, x, y):
    """Mosaic pixels -> unit vectors on the sky."""
    q = np.radians(matrix(w) @ np.array([np.add(x, 1 - w['CRPIX1']), np.add(y, 1 - w['CRPIX2'])], float))
    v = basis(w['CRVAL1'], w['CRVAL2']).T @ np.array([q[0], q[1], np.ones(q.shape[1])])
    return v / np.sqrt((v**2).sum(0))


MAS = np.degrees(1) * 3.6e6


def header_checks(P, by):
    """Units, coordinates and times of all 76 mosaics against the frozen record, then the two filters of each visit against each other."""
    ref = json.loads(open(os.path.join(HERE, 'verify_reference.json'), encoding='utf-8').read())
    check({k: list(v) for k, v in CENTRE.items()} == ref['grid'] and set(ref['mosaics']) == {p['product'] for p in P}, 'reference record lists other mosaics or grids')
    for p in P:
        r = ref['mosaics'].get(p['product'])
        if r is None:
            continue
        check(p['bunit'] == UNIT == r['bunit'], f"{p['product']}: unit {p['bunit']!r} is not {UNIT}")
        ny, nx = p['sci_shape']
        x, y = [0, nx - 1, 0, nx - 1, (nx - 1) / 2], [0, 0, ny - 1, ny - 1, (ny - 1) / 2]
        d = np.sqrt(((direction(p['wcs'], x, y) - direction(r['wcs'], x, y))**2).sum(0)).max() * MAS
        check(d < WCS_TOL, f"{p['product']}: sky coordinates differ from the frozen header by {d:.1f} mas")
        check(abs(p['wcs']['CDELT1'] / r['wcs']['CDELT1'] - 1) < 1e-9 and set(p['wcs']) == set(r['wcs']), f"{p['product']}: pixel scale")
        check(all(p[k] == r[k] for k in ('field', 'mjd_start', 'sci_shape', 'sci_sha256_float32le')), f"{p['product']}: field, time, shape or array digest")
    # physical tie, independent of the record: both mosaics of a visit are centred on the same pointing
    for f in CENTRE:
        T = []
        obs = sorted({k[1] for k in by if k[0] == f})
        for o in obs:
            a, b = by.get((f, o, 'f444w')), by.get((f, o, SHORT[f]))
            check(a is not None and b is not None, f'{f} {o}: a filter is missing')
            if a is None or b is None:
                continue
            u, v = (direction(q['wcs'], [(q['sci_shape'][1] - 1) / 2], [(q['sci_shape'][0] - 1) / 2])[:, 0] for q in (a, b))
            r = matrix(a['wcs']) / a['wcs']['CDELT1']
            T.append(r.T @ (basis(a['wcs']['CRVAL1'], a['wcs']['CRVAL2'])[:2] @ (v - u)) * MAS)      # along the detector axes
        T = np.array(T)
        off = np.abs(T - np.median(T, 0)).max(1)
        for o, d in zip(obs, off):
            check(d < TIE_TOL, f'{f} {o}: the two filters are displaced by {d:.0f} mas from the usual offset')
        check(np.abs(np.median(T, 0)).max() < 150, f'{f}: common offset between the filters')


def template_checks(T):
    whole = lambda v: isinstance(v, int) and not isinstance(v, bool) and v > 0
    text = lambda v: isinstance(v, str) and bool(v.strip())
    check(set(T) == set(TEMPLATES), 'template list')
    for k, v in T.items():
        q, e = v['photometry'], v['explosion_date']
        n, t0 = TEMPLATES.get(k, (0, 0))
        check(whole(q['raw_points']) and q['raw_points'] == n and len(v['t']) == len(v['mag']) and 0 < len(v['t']) <= q['raw_points'], f'{k}: number of raw points')
        check(bool(q['sources']) and all(whole(x['points']) and x['points'] <= n and text(x['name']) for x in q['sources']) and sum(x['points'] for x in q['sources']) >= n, f'{k}: photometry sources')
        check(text(q['compilation']) and q['reproduced'] is True, f'{k}: compilation')
        check(text(e['reference']) and re.search(r'(19|20)\d\d|arXiv:\d{4}\.\d{4,5}', e['reference']) is not None, f'{k}: explosion date without a reference')
        check(e['mjd'] == v['t0'] == t0 and min(v['t']) >= -1 and all(b > a for a, b in zip(v['t'], v['t'][1:])), f'{k}: explosion date or phases')


def gate_checks(g):
    check({x['service'] for x in g} == set(KEPT), 'search record: services')
    check(len({(x['service'], x['query']) for x in g}) == len(g), 'search record: repeated query')
    for x in g:
        n, top, cap = x['count'], x['top'], KEPT.get(x['service'])
        ok = isinstance(n, int) and not isinstance(n, bool) and n >= 0 and isinstance(top, list) and bool(x['query'].strip())
        check(ok and len(top) == (n if cap is None else min(n, cap)), f"search record: {x['service']} {x['query'][:50]!r} counts {n} hits and keeps {len(top)}")
        check(all(bool(str(e[0] if isinstance(e, list) and e else e).strip()) for e in top) and datetime.fromisoformat(x['utc']).year == 2026, 'search record: entries or date')


def raw_checks():
    P = read('raw_inputs/provenance.json')
    check(len({p['product'] for p in P}) == len(P) == 76, 'provenance must list 76 distinct mosaics')
    by = {(p['field'], p['product'][8:12], p['product'].split('clear-')[1][:5]): p for p in P}
    for p in P:
        check(p['product'] in p['s3_key'] and len(p['sci_sha256_float32le']) == 64, 'provenance entry ' + p['product'])
        d = datetime.fromisoformat(p['date_beg'])
        mjd = (d - datetime(1858, 11, 17)).total_seconds() / 86400
        check(-.2 < mjd - p['mjd_start'] < .1, f"{p['product']}: header date and MJD disagree")
    header_checks(P, by)
    template_checks(read('raw_inputs/templates.json'))
    gate_checks(read('raw_inputs/gate_v0_prior_art.json'))
    Z = {}
    for f in CENTRE:
        for b in ('f444w', SHORT[f]):
            z = Z[f, b] = cube(f'{f}_{b}')
            ob = [str(o) for o in z['obs']]
            check(tuple(z['centre'].tolist()) == CENTRE[f] and float(z['pixel_arcsec']) == .125 and float(z['step']) == .0005, f'{f} {b}: grid centre, pixel scale or step')
            check(z['cube'].shape == (len(ob), 1088, 1088) and len(ob) == len(set(ob)) == (12 if f == 'greebo' else 13) and bool((np.diff(z['mjd']) > 0).all()), f'{f} {b}: epochs')
            yy, xx = np.mgrid[4:1088:23, 4:1088:23]
            for i, o in enumerate(ob):
                p = by.get((f, o, b))
                check(p is not None and abs(p['mjd_start'] - z['mjd'][i]) < 1e-6, f'{f} {b} {o}: time stamp against archive header')
                if p is None:
                    continue
                gx, gy = to_mosaic(z['centre'], 1088, yy.ravel(), xx.ravel(), p['wcs'])
                ny, nx = p['sci_shape']
                g0, g1 = p['module_gap_columns'] if 'module_gap_columns' in p else (0, -1)
                inside = (gx > 0) & (gx < nx - 1) & (gy > 0) & (gy < ny - 1) & ~((gx > g0 + 8) & (gx < g1 - 8))
                fin = z['cube'][i][yy, xx].ravel() != -32768
                check(not (fin & ~inside).any() and (fin & inside).sum() > .9 * inside.sum(), f'{f} {b} {o}: stored footprint against mosaic WCS')
        a, b = Z[f, 'f444w'], Z[f, SHORT[f]]
        check(list(a['obs']) == list(b['obs']) and float(np.abs(a['mjd'] - b['mjd']).max()) < .1, f'{f}: the two filters do not share epochs')
    M = cube('luna_modules')
    for b in ('f444w', 'f070w'):
        w, z = cube(f'luna_wide_{b}'), Z['luna', b]
        o = [str(q) for q in w['obs']]
        check(tuple(w['centre'].tolist()) == CENTRE['luna'] and float(w['pixel_arcsec']) == .125 and [str(q) for q in M['obs']] == o == [str(q) for q in z['obs']][1:], f'wide {b}: grid or epochs')
        check(np.array_equal(w['mjd'], z['mjd'][1:]), f'wide {b}: time stamps')
        y0, x0 = 1096 - w['origin']
        for i in range(len(o)):
            c, s = w['cube'][i][y0:y0 + 1088, x0:x0 + 1088], z['cube'][i + 1]
            g = (c != -32768) & (abs(s.astype('i4')) < 31000) & (abs(c.astype('i4')) < 31000)
            d = c[g].astype('i4') - s[g]
            check(np.array_equal(c == -32768, s == -32768) and d.size and d.max() - d.min() <= 2, f'wide {b} {o[i]}: differs from the small cube')
        if b == 'f444w':
            N = w['cube'].shape
            yy, xx = [q.ravel() for q in np.mgrid[4:N[1]:41, 4:N[2]:41]]
            for i, q in enumerate(o):
                p = by['luna', q, b]
                gx, _ = to_mosaic(w['centre'], 3280, yy + w['origin'][0], xx + w['origin'][1], p['wcs'])
                side = np.where(gx < sum(p['module_gap_columns']) / 2, 1, 2)
                pax = np.degrees(np.arctan2(p['wcs']['PC1_1'], p['wcs']['PC2_1']))
                check((side == M['module'][i][yy, xx]).mean() > .998 and abs((pax - p['pa_v3'] - 90) % 360 - 180) < 1, f'module map {q}')
    return Z


def second_path(Z, R):
    with np.load(os.path.join(ROOT, 'raw_inputs', 'bright_stars.npz')) as z:
        S = {k: z[k] for k in z.files}
    for f in CENTRE:
        a, b = Z[f, 'f444w'], Z[f, SHORT[f]]
        k = [i for i, o in enumerate(a['obs']) if not (f == 'luna' and str(o) == 'o027')]
        t = a['mjd'][k] - a['mjd'][k][0]
        br = np.zeros((1088, 1088))
        br[S[f + '_y'], S[f + '_x']] = S[f + '_value']
        X, Y, led = series(values(a, k), values(b, k), br)
        F = R['fields'][f]
        check([str(a['obs'][i]) for i in k] == F['epochs'] and np.allclose(t, F['t_days'], atol=2e-3), f'{f} epochs and times')
        # the 30 percent cut is an interpolated quantile: single against double precision may move a pixel or two across it. Stage 1 is exact.
        check(set(led) == set(F['ledger']) and all(abs(led[q] - F['ledger'][q]) <= (3 if q in ('used', 'low_dust_activity') else 0) for q in led) and led['raw'] == sum(v for q, v in led.items() if q != 'raw'), f'{f} ledger recomputed {led}')
        K, q = kernel(X, Y, t)
        for i in range(12):
            near(K[i], F['kernel'][i], .03, f'{f} kernel bin {i}', 2e-4)
        near(q[1], F['acf']['T_days'], .02, f'{f} dust correlation time')
        xc, xx = X @ Y.T, X @ X.T
        for w in F['antisymmetry']:
            r, A, B = [], 0., 0.
            for i in range(len(t)):
                for j in range(len(t)):
                    if w['lag_days'][0] <= t[j] - t[i] < w['lag_days'][1]:
                        n, d = xc[i, j] - xc[j, i], (xx[i, i] + xx[j, j]) / 2 - xx[i, j]
                        r, A, B = r + [n / d], A + n, B + d
            near(A / B, w['value'], .01, f'{f} delay statistic', 1e-5)
            near(min(r), w['pair_min'], .01, f'{f} smallest pair', 1e-5)
            near(max(r), w['pair_max'], .01, f'{f} largest pair', 1e-5)
            check(len(r) == w['pairs'], f'{f} number of pairs')
    L, C = R['fields']['luna'], R['delay_calibration']
    check(L['antisymmetry'][3]['pair_min'] > 0 and L['antisymmetry'][3]['pairs'] == 24, 'all 24 Luna pairs positive')
    check(C['exceed'] == 0 and C['illustrative_gaussian_ratio'] > 5 and abs(C['null_response_mean'] - L['sum_0_60']) < 3 * C['null_response_sd'], 'delay calibration logic')
    check(R['module_test']['module A']['z'] < 2 and abs(sum(R['module_test'][k]['weight_in_outer'] for k in ('module A', 'module B edges', 'mixed modules')) - 1) < 1e-3, 'module split logic')


def run(script, env, *a):
    p = subprocess.run([sys.executable, '-B', '-c', script, *a], capture_output=True, text=True, env=dict(os.environ, **env))
    if p.returncode:
        raise RuntimeError(p.stderr.strip().split('\n')[-1])


def derive(out):
    """Full derivation by the scripts beside this verifier from the raw_inputs of ROOT."""
    run("import sys, json; sys.path.insert(0, sys.argv[1]); import analyze; json.dump(analyze.main(int(sys.argv[2]), write=False), open(sys.argv[3], 'w'))",
        dict(F64_ROOT=ROOT), os.path.join(HERE, 'scripts'), THREADS, out)


def results_checks(R, D):
    compare(D, R, 'results')
    check(open(os.path.join(ROOT, 'results.json'), 'rb').read() == open(os.path.join(ROOT, 'outputs', 'results.json'), 'rb').read(), 'results.json differs from outputs/results.json')
    sys.path.insert(0, os.path.join(HERE, 'scripts'))
    import report
    rep = open(os.path.join(ROOT, 'REPORT.md'), encoding='utf-8', newline='').read()
    check(rep == report.render(D), 'REPORT.md is not what the derived results give')
    check('\u2013' not in rep and '\u2014' not in rep, 'dash characters in REPORT.md')
    for rel, h in FROZEN.items():
        check(hashlib.sha256(open(os.path.join(ROOT, rel), 'rb').read()).hexdigest() == h, f'{rel} is not the frozen file')
    s = read('prospective/spec.json')
    check([(e['obs'], e['observed_utc'], e['observed_mjd'], e['public_utc'], e['partners']) for e in s['epochs']] == SCHEDULE, 'observation dates, release dates or partners')
    for o, utc, mjd, _, _ in SCHEDULE:
        check(abs((datetime.fromisoformat(utc) - datetime(1858, 11, 17)).total_seconds() / 86400 - mjd) < 2e-5, f'{o}: date and MJD')
    check(s['grid']['centre_ra_dec'] == list(CENTRE['luna']) and s['grid']['pixel_arcsec'] == .125 and s['grid']['size'] == 1088, 'frozen grid is not the training grid')
    check(s['training_epochs'] == TRAINING == R['fields']['luna']['epochs'] and s['min_coverage'] == .8 and s['unit'] == UNIT, 'training epochs, coverage limit or unit')
    check(s['pass_interval'] == [.0093, .017] and s['pairs_short_d'] == [3, 35] and s['pairs_near_d'] == [3, 20] and s['pairs_long_d'] == [35, 50] and s['aggregation'].startswith('PRIMARY: sum of numerators'), 'frozen prediction constants')
    check(R['prospective']['spec_sha256'] == FROZEN['prospective/spec.json'] and len(R['prospective']['rehearsal']) == 29 and all(c['ok'] is True for c in R['prospective']['rehearsal']), 'boundary cases of the frozen test')
    h = R['held_out_epoch']
    check(h['forecast_pixels'] == R['fields']['luna']['ledger']['used'] == s['frozen']['pixels'] and h['pixels'] < h['forecast_pixels'], 'forecast must use every training pixel')


def figure_checks():
    from matplotlib.image import imread
    with tempfile.TemporaryDirectory(prefix='figs_') as d:
        run("import sys; sys.path.insert(0, sys.argv[1]); import figures; figures.main()", dict(F64_ROOT=ROOT, F64_FIG=d), os.path.join(HERE, 'scripts'))
        for n in FIGS:
            a, b = imread(os.path.join(d, n + '.png')), imread(os.path.join(ROOT, 'figures', n + '.png'))
            check(a.shape == b.shape and np.array_equal(a, b), f'{n}.png is not the figure that the results give')


def stage(fn, *a):
    out = fn(*a)
    if BAD:
        finish()
    return out


def finish():
    if BAD:
        print(f'FAIL ({len(BAD)})')
        for b in BAD[:12]:
            print(' -', b[:300])
        sys.exit(1)
    print('PASS: all semantic checks')
    sys.exit(0)


if __name__ == '__main__':
    try:
        R = read('results.json')
        given = arg('--derived', '')
        if given:
            stage(results_checks, R, json.load(open(given)))
            Z = stage(raw_checks)
        else:                       # cheap checks first, the full derivation last
            Z = stage(raw_checks)
            stage(second_path, Z, R)
            with tempfile.TemporaryDirectory(prefix='derive_') as d:
                p = os.path.join(d, 'derived.json')
                derive(p)
                if arg('--save', ''):
                    shutil.copyfile(p, arg('--save', ''))
                stage(results_checks, R, json.load(open(p)))
        stage(figure_checks)
        if given:
            stage(second_path, Z, R)
    except SystemExit:
        raise
    except Exception as ex:      # a bundle that cannot be read is a failed bundle
        BAD.append(f'{type(ex).__name__}: {ex}')
    finish()
