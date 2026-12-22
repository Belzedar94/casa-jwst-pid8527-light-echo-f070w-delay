"""Derive every number of REPORT.md from raw_inputs. Usage: analyze.py [threads]. Every task has its own seed, so the thread count changes nothing."""
import os
for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_v] = '1'
import json
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.optimize import curve_fit, minimize_scalar, nnls
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'prospective'))
import controls
import evaluate
import modules
import rehearse
from core import EDGES, FIELDS, HOLD, MID, RAW, ROOT, acf_fit, antisymmetry, block_cov, bright_map, corr, load, prepare, proj, response

POS = slice(5, 9)       # 0 to 60 d
NEG = slice(0, 4)       # -75 to -15 d
LAGS = ((3, 20), (20, 35), (35, 50), (50, 75), (75, 141))


def solve(XY, XX, N, t, sel=None):
    k = slice(None) if sel is None else sel
    n = N[k].sum()
    q = acf_fit(XX.sum(0) / N.sum(), t)
    pin = np.linalg.pinv(response(t, q, EDGES))
    return pin @ (XY[k].sum(0) / n).ravel(), q, pin


def boot(XY, N, pin, rng, nb=300):
    return np.array([pin @ (XY[k].sum(0) / N[k].sum()).ravel() for k in (rng.integers(0, len(N), len(N)) for _ in range(nb))])


def mean_lag(K):
    k = K[..., 5:11]
    return (k * MID[5:11]).sum(-1) / k.sum(-1)


def antisym_table(XY, XX, t, seed=4):
    rng = np.random.default_rng(seed)
    ks = [rng.integers(0, len(XY), len(XY)) for _ in range(300)]
    out = []
    for lo, hi in ((3, 20), (20, 35), (35, 50), (3, 35)):
        v = float(antisymmetry(XY.sum(0), XX.sum(0), t, lo, hi))
        e = float(np.std([antisymmetry(XY[k].sum(0), XX[k].sum(0), t, lo, hi) for k in ks]))
        q = antisymmetry(XY.sum(0), XX.sum(0), t, lo, hi, True)
        out.append(dict(lag_days=[lo, hi], value=v, err=e, z=v / e, pairs=int(len(q)), pair_min=float(q.min()), pair_max=float(q.max())))
    return out


def summary(X, Y, sel, t, seed=1):
    XY, XX, YY, N = block_cov(X, Y, sel)
    K, q, pin = solve(XY, XX, N, t)
    B = boot(XY, N, pin, np.random.default_rng(seed))
    R = corr(XY.sum(0), XX.sum(0), YY.sum(0))
    d = t[None] - t[:, None]
    asym = []
    for lo, hi in LAGS:
        a, b = R[(d >= lo) & (d < hi)], R[(-d >= lo) & (-d < hi)]
        asym.append(dict(lag_days=[lo, hi], r_short_later=float(a.mean()), r_short_earlier=float(b.mean()), pairs=int(a.size)))
    return dict(antisymmetry=antisym_table(XY, XX, t), kernel_cov=np.cov(B[:, :-1].T).tolist(), z_boot_0_60=float(K[POS].sum() / B[:, POS].sum(1).std()), kernel=K[:-1].tolist(), kernel_err=B.std(0)[:-1].tolist(), common_mode=float(K[-1]), common_mode_err=float(B.std(0)[-1]),
                mean_lag_days=float(mean_lag(K[:-1])), mean_lag_err=float(mean_lag(B[:, :-1]).std()),
                trailing_fraction=float(K[6:9].sum() / K[4:6].sum()), trailing_fraction_err=float((B[:, 6:9].sum(1) / B[:, 4:6].sum(1)).std()),
                sum_0_60=float(K[POS].sum()), sum_0_60_err=float(B[:, POS].sum(1).std()),
                sum_neg=float(K[NEG].sum()), sum_neg_err=float(B[:, NEG].sum(1).std()),
                acf=dict(s2=float(q[0]), T_days=float(q[1]), p=float(q[2]), white=float(q[3])),
                blocks=int(len(N)), pixels=int(N.sum()), r_same_epoch=float(np.diag(R).mean()), corr_matrix=R.tolist(), asymmetry=asym)


def null_shifts(X, Y, act, sky, t, pool, n=60):
    rng = np.random.default_rng(3)
    off = [(0, 0)]
    while len(off) < n + 1:
        a, r = rng.uniform(0, 2 * np.pi), rng.uniform(40, 240)
        off.append((int(r * np.sin(a)), int(r * np.cos(a))))
    x = X[:, act]
    pin = np.linalg.pinv(response(t, acf_fit(x @ x.T / act.sum(), t), EDGES))
    idx = np.nonzero(act)
    ny, nx = act.shape

    def one(o):
        i, j = idx[0] - o[0], idx[1] - o[1]
        ok = (i >= 0) & (i < ny) & (j >= 0) & (j < nx)
        ok[ok] = sky[i[ok], j[ok]]
        return pin @ (x[:, ok] @ Y[:, i[ok], j[ok]].T / ok.sum()).ravel(), int(ok.sum())
    res = list(pool.map(one, off))
    return np.array([r[0] for r in res]), [r[1] for r in res], off


def two_part(X, Y, act, t, tp, nb=300):
    """Prompt echo (the measured F444W autocovariance itself) plus the same dust lit by a supernova light curve, plus same epoch noise."""
    XY, XX, _, N = block_cov(X, Y, act)
    g = np.arange(.5, 105, 1.)
    m = np.array(tp['mag'])
    w = 10**(-.4 * (np.interp(g, tp['t'], m) - m.min()))
    w /= w.sum()
    P = proj(len(t))
    q = acf_fit(XX.sum(0) / N.sum(), t)
    d = t[None] - t[:, None]
    trail = (P @ (q[0] * np.exp(-(np.abs(d[..., None] - g) / q[1])**q[2]) * w).sum(2) @ P).ravel()
    noise = (P @ P).ravel()

    def fit(k):
        n = N[k].sum()
        G = np.array([(XX[k].sum(0) / n).ravel(), trail, noise]).T
        y = (XY[k].sum(0) / n).ravel()
        c = np.linalg.lstsq(G, y, rcond=None)[0]
        return c, float(np.std(y - G @ c) / np.std(y))
    c, res = fit(np.arange(len(N)))
    rng = np.random.default_rng(9)
    e = np.array([fit(rng.integers(0, len(N), len(N)))[0] for _ in range(nb)]).std(0)
    return dict(prompt=float(c[0]), prompt_err=float(e[0]), trailing=float(c[1]), trailing_err=float(e[1]), trailing_z=float(c[1] / e[1]),
                trailing_over_prompt=float(c[1] / c[0]), residual_rms_fraction=res)


def expected_f200w(luna_trailing):
    """Order of magnitude of scattered light at 2.0 micron relative to 0.7 micron: 6000 K source, standard Milky Way extinction and albedo."""
    b = [lam**-3 / (np.exp(14388 / (lam * 6000)) - 1) for lam in (.7, 2.)]
    ext, alb = (.75, .11), (.60, .45)
    r = [b[1] / b[0] * ext[1] * alb[1] / (ext[0] * alb[0]) * 10**(.4 * av * (ext[0] - ext[1])) for av in (2, 5)]
    return dict(foreground_av=[2, 5], ratio=[float(x) for x in r], trailing=[float(x * luna_trailing) for x in r])


def depth_pc(days, deg=85.):
    """Line of sight distance between two dust layers whose echoes arrive this many days apart, at one scattering angle."""
    return float(days / 365.25 / 3.26156 / (1 - np.cos(np.radians(deg))))


def template_bins(tp, late=0.):
    g = np.arange(.25, 105, .5)
    m = np.array(tp['mag'])
    f = 10**(-.4 * (np.interp(g + late, tp['t'], m) - m.min()))
    b = np.array([f[(g >= a) & (g < a + 15)].mean() for a in range(0, 105, 15)])
    covered = int(np.floor((tp['t'][-1] + 4) / 15))     # only bins that the photometry reaches
    return b, min(7, covered)


def flash(C, t, i, j, sky, act):
    """Noise corrected correlation of dust echo brightness 5 days apart in 2.5 arcsec cells."""
    from core import highpass, recentre
    C = recentre(C)
    base = np.sort(C, 0)[:4].mean(0)
    a, b = (highpass(C[k] - base, sky, 24) for k in (i, j))
    noise = np.median(np.abs(a[sky & ~act] - np.median(a[sky & ~act]))) * 1.4826
    s, out = 20, []
    for y in range(0, a.shape[0] - s, s):
        for x in range(0, a.shape[1] - s, s):
            m = act[y:y + s, x:x + s]
            if m.sum() < 200:
                continue
            u, v = a[y:y + s, x:x + s][m], b[y:y + s, x:x + s][m]
            u, v = u - u.mean(), v - v.mean()
            if min(u.var(), v.var()) < 25 * noise**2:
                continue
            out.append(float((u * v).mean() / np.sqrt((u.var() - noise**2) * (v.var() - noise**2))))
    out = np.sort(out)
    dt = float(t[j] - t[i])
    p10 = float(np.quantile(out, .1))
    return dict(dt_days=dt, cells=int(len(out)), median_corr=float(np.median(out)), p10_corr=p10,
                boxcar_limit_days_median=float(dt / (1 - np.median(out))), boxcar_limit_days_p10=float(dt / (1 - p10)), noise=float(noise))


def forecast(F, t, th):
    """Covariance of the held out epoch with its neighbours, predicted from the training epochs on every frozen pixel. Takes the date of the
    held out epoch and nothing else of it. The autocovariance, the response and the 300 block draws are fixed here."""
    n = len(t)
    X = np.stack([s[2] for s in F['series']]) - F['sx'] / F['n']
    Y = np.clip(np.stack([s[3] for s in F['series']]) - F['sy'] / F['n'], -F['lim'], F['lim'])
    U, V = (np.zeros((n, *F['act'].shape)) for _ in 'ab')
    U[:, F['act']], V[:, F['act']] = X, Y
    XY, XX, _, N = block_cov(U, V, F['act'])
    q = acf_fit(XX.sum(0) / N.sum(), t)
    pin = np.linalg.pinv(response(t, q, EDGES))
    tt = np.r_[t, th]
    P = np.eye(n + 1) - np.outer(np.ones(n + 1), np.r_[np.full(n, 1 / n), 0])
    d = tt[None] - tt[:, None]
    G = []
    for a, b in zip(EDGES[:-1], EDGES[1:]):
        tau = np.linspace(a, b, 9)
        tau = (tau[1:] + tau[:-1]) / 2
        G.append(P @ (q[0] * np.exp(-(np.abs(d[..., None] - tau) / q[1])**q[2])).mean(2) @ P.T)
    G.append(P @ P.T)
    others = [i for i in range(n) if abs(t[i] - th) < 60]
    g = np.array([sum(k[-1, i] - k[i, -1] for i in others) for k in G])
    rng = np.random.default_rng(5)
    draws = [np.arange(len(N))] + [rng.integers(0, len(N), len(N)) for _ in range(300)]
    p = np.array([g @ (pin @ (XY[k].sum(0) / N[k].sum()).ravel()) for k in draws])
    return dict(others=others, draws=draws, predicted=p, X=X, Y=Y, T=float(q[1]), blocks=len(N))


def held_out(CA, CB, t, obs, bright):
    """Prediction first, then the July maps are opened. They can only change the measured side."""
    F = evaluate.freeze(CA, CB, t, obs, bright)
    with np.load(os.path.join(RAW, 'luna_f444w.npz')) as z:      # dates only
        date = dict(zip([str(o) for o in z['obs']], z['mjd']))
    th = date[HOLD[1]] - date[obs[0]] + t[0]
    W = forecast(F, t, th)
    A, _, oa = load('luna', 'f444w', hold=True)
    B, tb, _ = load('luna', 'f070w', hold=True)
    h = oa.index(HOLD[1])
    x, y = evaluate.series(F, A[h], B[h])
    ok = np.isfinite(x)
    x, y = (np.where(ok, c, 0) for c in (x - F['sx'] / F['n'], np.clip(y - F['sy'] / F['n'], -F['lim'], F['lim'])))
    i, j = np.nonzero(F['act'])
    _, blk = np.unique((i // 80) * 1000 + j // 80, return_inverse=True)      # the blocks of block_cov, in the same order
    num, cnt = np.bincount(blk, sum(x * W['Y'][k] - W['X'][k] * y for k in W['others'])), np.bincount(blk, ok)
    o = np.array([num[k].sum() / cnt[k].sum() for k in W['draws']])
    p = W['predicted']
    return F, dict(epoch=HOLD[1], mjd=float(date[HOLD[1]]), mjd_f070w=float(tb[h]), others=[obs[k] for k in W['others']], pixels=int(ok.sum()), forecast_pixels=int(F['act'].sum()), blocks=W['blocks'], acf_T_days=W['T'],
                   observed=float(o[0]), observed_err=float(o[1:].std()), predicted=float(p[0]), predicted_err=float(p[1:].std()), residual=float(o[0] - p[0]), residual_err=float((o - p)[1:].std()), observed_z=float(o[0] / o[1:].std()),
                   evaluator=evaluate.evaluate(F, HOLD[1], th, A[h], B[h], earlier_only=False)[0])


def fold_star_maps(obs, bright):
    """Uncapped second lowest F070W brightness with one epoch left out, for the pixels that the storage limit cuts off. From the wide cubes."""
    B, _, wo, org = modules.wide('f070w')
    assert wo == obs
    with np.load(os.path.join(RAW, 'luna_modules.npz')) as z:
        g = z['over_band'] == 1
        B[z['over_epoch'][g], z['over_y'][g], z['over_x'][g]] = z['over_value'][g]
    y0, x0 = 1096 - org
    B = B[:, y0:y0 + 1088, x0:x0 + 1088]
    B = B - np.nanmedian(B.reshape(len(B), -1), 1)[:, None, None]
    y, x = np.nonzero(np.nan_to_num(B).max(0) > 15)
    c = np.sort(np.nan_to_num(B[:, y, x]), 0)
    out = []
    for i in range(len(obs)):
        m = np.zeros_like(bright)
        m[y, x] = np.sort(np.nan_to_num(np.delete(B[:, y, x], i, 0)), 0)[1]
        out.append(np.where(m > 15, m, 0))
    assert np.allclose(c[1][c[1] > 16.1], bright[y, x][c[1] > 16.1], rtol=1e-3, atol=.05)
    return out


def leave_one_out(CA, CB, t, obs, bright, pool):
    """The frozen o044 procedure applied to each training epoch in turn, with everything frozen from the other eleven, star map included."""
    maps = fold_star_maps(obs, bright)

    def one(i):
        k = [j for j in range(len(t)) if j != i]
        F = evaluate.freeze(CA[k], CB[k], t[k], [obs[j] for j in k], maps[i])
        return evaluate.evaluate(F, obs[i], t[i], CA[i], CB[i])[0]
    r = list(pool.map(one, range(1, len(t))))
    v = [q['short']['primary'] for q in r]
    return dict(epochs=r, primary_min=min(v), primary_max=max(v), primary_mean=float(np.mean(v)), primary_sd=float(np.std(v, ddof=1)),
                verdict_1_pass=sum(q['verdict_1'] == 'PASS' for q in r), verdict_2_pass=sum(q['verdict_2'] == 'PASS' for q in r), verdict_2_possible=sum(q['verdict_2'] != 'NO VERDICT' for q in r), runs=len(r))


def heating_width(S, C, kcov, T, t, widths=(0, 9, 18, 27)):
    """Forward model. Dust structure D with a stretched exponential autocovariance is seen in F444W through a boxcar heating pulse of W days and
    in F070W through a supernova light curve plus prompt light. D is refitted to the F444W covariance S for each W; the model F444W/F070W
    covariance goes through the same estimator as the data and is compared with the measured kernel."""
    n, P = len(t), proj(len(t))
    d = t[None] - t[:, None]
    pin = np.linalg.pinv(response(t, acf_fit(S, t), EDGES))
    Kobs = (pin @ C.ravel())[:-1]
    W12 = np.linalg.inv(kcov) * (300 - 12 - 2) / 299
    u = np.arange(.5, 105)
    out = {}
    for W in widths:
        v = np.arange(.5, W) if W else np.zeros(1)
        h = np.full(len(v), 1 / len(v))
        lag2 = (v[:, None] - v[None]).ravel()
        h2 = np.outer(h, h).ravel()
        lagu, cnt = np.unique(lag2, return_inverse=True)
        h2 = np.bincount(cnt, h2)

        def xx(_, s2, tc, p, w):
            return (P @ ((s2 * np.exp(-(np.abs(d[..., None] - lagu) / tc)**p) * h2).sum(2) + w * np.eye(n)) @ P).ravel()
        q = curve_fit(xx, None, S.ravel(), p0=[np.trace(S) / n, 25, 1, np.trace(S) / n * .05], bounds=([0, 1, .3, 0], [5, 300, 2, 1]))[0]
        fit = float(np.std(S.ravel() - xx(None, *q)) / np.std(S))
        prompt = (pin @ (P @ (q[0] * np.exp(-(np.abs(d[..., None] - lagu) / q[1])**q[2]) * h2).sum(2) @ P).ravel())[:-1]
        out[str(W)] = dict(f444w_misfit=fit)
        for k in ('SN2011fe', 'SN1993J', 'SN2008ax', 'SN1999em', 'SN2005cs', 'no lag'):
            G = [prompt]
            if k != 'no lag':
                m = np.array(T[k]['mag'])
                f = 10**(-.4 * (np.interp(u, T[k]['t'], m) - m.min()))
                M = sum(a * (f * q[0] * np.exp(-(np.abs(d[..., None] - u + x) / q[1])**q[2])).sum(2) for a, x in zip(h, v)) / f.sum()
                G.append((pin @ (P @ M @ P).ravel())[:-1])
            G = np.array(G).T
            c = np.linalg.solve(G.T @ W12 @ G, G.T @ W12 @ Kobs)
            r = Kobs - G @ c
            root = np.linalg.cholesky(W12).T
            p, d2 = nnls(root @ G, root @ Kobs)
            out[str(W)][k] = dict(chi2=float(r @ W12 @ r), dof=12 - len(c), prompt=float(c[0]), delayed=float(c[1]) if len(c) > 1 else 0., chi2_nonnegative=float(d2**2))
    return out


def depth_rival(S, C, kcov, t):
    """Same supernova light for both filters, but part of the F070W light scatters in dust farther back. Delays u are weighted by u^(k-1) exp(-u/s) up to
    105 d, or by one displaced sheet. Both amplitudes are nonnegative. A search after the fact: it shows a degeneracy, not a preference."""
    n, P = len(t), proj(len(t))
    d = t[None] - t[:, None]
    q = acf_fit(S, t)
    pin = np.linalg.pinv(response(t, q, EDGES))
    Kobs = (pin @ C.ravel())[:-1]
    root = np.linalg.cholesky(np.linalg.inv(kcov) * (300 - 12 - 2) / 299).T
    u = np.arange(.125, 105, .25)
    see = lambda v: (pin @ (P @ (q[0] * np.exp(-(np.abs(d - v) / q[1])**q[2])) @ P).ravel())[:-1]
    D, prompt = np.array([see(v) for v in u]), see(0.)

    def fit(col):
        c, r = nnls(root @ np.array([prompt, col]).T, root @ Kobs)
        return float(r**2), c

    def layer(k, s):
        w = u**(k - 1) * np.exp(-u / s)
        return w / w.sum()
    best = None
    for k in (1., 1.5, 2., 2.5, 3.):
        m = minimize_scalar(lambda s: fit(layer(k, s) @ D)[0], bounds=(1, 90), method='bounded', options=dict(xatol=1e-4))
        if best is None or m.fun < best[0]:
            best = (float(m.fun), k, float(m.x))
    w = layer(*best[1:])
    c = fit(w @ D)[1]
    lag = float(w @ u)
    sheets = [(fit(see(v))[0], float(v)) for v in np.arange(0, 105.1, .25)]
    return dict(distributed=dict(chi2=best[0], shape_k=best[1], scale_days=best[2], prompt=float(c[0]), delayed=float(c[1]), mean_delay_days=lag, mean_depth_pc=depth_pc(lag)),
                sheet_24d_chi2=fit(see(24.))[0], sheet_best=dict(zip(('chi2', 'days'), min(sheets))))


def calibration(CA, CB, bright, t, XY, XX, N, pool, n=35):
    """What prompt light without any delay produces in the same pipeline. The trials share one F070W sky: a comparison, not a tail probability."""
    q = acf_fit(XX.sum(0) / N.sum(), t)
    pin = np.linalg.pinv(response(t, q, EDGES))
    unit = float((pin @ (XX.sum(0) / N.sum()).ravel())[POS].sum())
    K = pin @ (XY.sum(0) / N.sum()).ravel()
    amp = float(K[POS].sum() / unit)          # prompt amplitude that reproduces the whole observed 0 to 60 d response
    S = controls.sky_setups(n, 41)
    P = list(pool.map(lambda s: controls.prompt_only(CA, CB, bright, t, amp, s), S))
    D = list(pool.map(lambda a: controls.known_lag(CA, CB, bright, t, .03, a[0], a[1]), [(L, s) for L in (24, -24) for s in S[:4]]))
    a = np.array([p['antisymmetry'] for p in P])
    c = np.array([p['contrast'] for p in P])
    r = np.array([p['sum_0_60'] for p in P])
    obs = float(antisymmetry(XY.sum(0), XX.sum(0), t, 3, 35))
    rng = np.random.default_rng(6)
    con = float(controls.contrast(K[:-1]))
    cb = float(np.std([controls.contrast((pin @ (XY[k].sum(0) / N[k].sum()).ravel())[:-1]) for k in (rng.integers(0, len(N), len(N)) for _ in range(300))]))
    return dict(prompt_amplitude=amp, runs=n, observed=obs, null_values=a.tolist(), null_mean=float(a.mean()), null_sd=float(a.std(ddof=1)), null_max_abs=float(np.abs(a).max()), exceed=int((np.abs(a) >= abs(obs)).sum()),
                rank_resolution=1 / (n + 1), rank_test_size=n + 1, null_scatter_ratio=float((obs - a.mean()) / a.std(ddof=1)), null_positive_pairs_max=int(max(p['positive_pairs'] for p in P)),
                null_response_values=r.tolist(), null_response_mean=float(r.mean()), null_response_sd=float(r.std(ddof=1)), contrast=con, contrast_err=cb, contrast_ratio=con / cb,
                null_contrast_values=c.tolist(), null_contrast_mean=float(c.mean()), null_contrast_sd=float(c.std(ddof=1)), contrast_null_scatter_ratio=float((con - c.mean()) / c.std(ddof=1)),
                known_lag={k: [d['antisymmetry'] for d in v] for k, v in (('optical 24 d later', D[:4]), ('optical 24 d earlier', D[4:]))})


def block_sizes(X, Y, act, t):
    out = {}
    for arcsec in (10, 20, 30, 40):
        XY, XX, _, N = block_cov(X, Y, act, arcsec * 8)
        rng = np.random.default_rng(11)
        out[str(arcsec)] = dict(err=float(np.std([antisymmetry(XY[k].sum(0), XX[k].sum(0), t, 3, 35) for k in (rng.integers(0, len(N), len(N)) for _ in range(1000))])), sign_flip=controls.sign_flip(XY, XX, t))
    return out


def main(threads=1, write=True):
    pool = ThreadPoolExecutor(threads)
    R = dict(edges_days=EDGES.tolist(), fields={})
    data = {}
    for f, sw in FIELDS:
        CA, ta, oa = load(f, 'f444w')
        CB, tb, ob = load(f, sw)
        assert oa == ob and np.abs(ta - tb).max() < .1
        t = ta - ta[0]
        X, Y, act, sky, led = prepare(CA, CB, bright_map(f))
        assert led['raw'] == sum(v for k, v in led.items() if k != 'raw')
        s = summary(X, Y, act, t)
        s.update(short_filter=sw, epochs=oa, t_days=t.tolist(), mjd=ta.tolist(), mjd_short=tb.tolist(), ledger=led)
        k = int(np.argmin(np.diff(t)))
        if f != 'luna':     # a lag averaged over 0 to 90 d has no meaning for a response centred on zero
            s.pop('mean_lag_days'), s.pop('mean_lag_err')
        s['five_day_pair'] = flash(CA, t, k, k + 1, sky, act)
        R['fields'][f] = s
        data[f] = (CA, CB, X, Y, act, sky, t)
    CA, CB, X, Y, act, sky, t = data['luna']
    bright = bright_map('luna')
    L = R['fields']['luna']
    K = np.array(L['kernel'])
    L['centroid_by_window'] = {str(int(EDGES[e])): float((K[5:e] * MID[5:e]).sum() / K[5:e].sum()) for e in (9, 11, 12)}
    L['epoch_dropped'] = []
    XY, XX, YY, N = block_cov(X, Y, act)
    for i in range(len(t)):
        k = np.delete(np.arange(len(t)), i)
        L['epoch_dropped'].append(float(antisymmetry(XY.sum(0)[np.ix_(k, k)], XX.sum(0)[np.ix_(k, k)], t[k], 3, 35)))
    # sky shift null: calibrates the overall response, not the delay
    for f in data:
        O, npx, off = null_shifts(*data[f][2:], pool)
        sd = O[1:].std(0, ddof=1)
        R['fields'][f]['null'] = dict(shifts=len(O) - 1, sd=sd[:-1].tolist(), draws=O[1:, :-1].tolist(), pixels_min=min(npx[1:]), pixels_max=max(npx[1:]),
                                      z_sum_0_60=float(O[0, POS].sum() / O[1:, POS].sum(1).std(ddof=1)), z_sum_neg=float(O[0, NEG].sum() / O[1:, NEG].sum(1).std(ddof=1)),
                                      max_abs_null_sum_0_60=float(np.abs(O[1:, POS].sum(1)).max()))
    R['delay_calibration'] = calibration(CA, CB, bright, t, XY, XX, N, pool)
    R['block_sizes'] = block_sizes(X, Y, act, t)
    e = max(v['err'] for v in R['block_sizes'].values())
    c = R['delay_calibration']
    c['largest_block_err'] = e
    c['illustrative_gaussian_ratio'] = float((c['observed'] - c['null_mean']) / np.hypot(e, c['null_sd']))
    T = json.load(open(os.path.join(RAW, 'templates.json'), encoding='utf-8'))
    R['two_part'] = {f: two_part(data[f][2], data[f][3], data[f][4], data[f][6], T['SN1993J']) for f in data}
    # analysis variants and sky splits
    ny, nx = act.shape
    yy, xx = np.mgrid[:ny, :nx]
    q = np.zeros(act.shape)
    q[act] = X[:, act].std(0)
    med = np.median(q[act])
    V = {'north half': (X, Y, act & (yy >= ny // 2)), 'south half': (X, Y, act & (yy < ny // 2)), 'east half': (X, Y, act & (xx < nx // 2)),
         'west half': (X, Y, act & (xx >= nx // 2)), 'bright dust half': (X, Y, act & (q > med)), 'faint dust half': (X, Y, act & (q <= med))}
    for nm, kw in (('high pass 1.5 arcsec', dict(hp=12)), ('high pass 6 arcsec', dict(hp=48)), ('60 percent area', dict(frac=.6)), ('10 percent area', dict(frac=.1))):
        V[nm] = prepare(CA, CB, bright, **kw)[:3]
    names = list(V)
    out = list(pool.map(lambda k: summary(*V[k], t), names))
    R['luna_variants'] = {k: dict({a: o[a] for a in ('kernel', 'kernel_err', 'mean_lag_days', 'mean_lag_err', 'sum_0_60', 'sum_0_60_err', 'sum_neg', 'sum_neg_err', 'pixels')}, antisymmetry=o['antisymmetry'][3]['value'], antisymmetry_err=o['antisymmetry'][3]['err']) for k, o in zip(names, out)}
    # held out epoch and the frozen prospective protocol
    F, R['held_out_epoch'] = held_out(CA, CB, t, L['epochs'], bright)
    evaluate.check_grid()
    evaluate.check_state(F)      # the written specification is an input: it is compared, never rewritten
    trial = pool.submit(lambda: rehearse.cases(evaluate.training(), CA, CB, L['epochs']))      # the program's own path, absolute dates
    R['prospective'] = dict(spec_sha256=evaluate.SPEC_SHA, spec_matches_training=True,
                            training=leave_one_out(CA, CB, t, L['epochs'], bright, pool))
    R['prospective']['rehearsal'] = trial.result()
    bad = [c['case'] for c in R['prospective']['rehearsal'] if not c['ok']]
    if bad:
        raise RuntimeError('boundary cases failed: ' + '; '.join(bad))
    R['prospective']['rehearsal_count'] = len(R['prospective']['rehearsal'])
    R['prospective']['rehearsal_ok'] = sum(c['ok'] for c in R['prospective']['rehearsal'])
    # astrometry and instrument
    R['propagation'] = controls.propagation(X, act, t)
    R['translation'] = {f: controls.translation(data[f][2], data[f][3], data[f][4], data[f][5], data[f][6], R['propagation'] if f == 'luna' else controls.propagation(data[f][2], data[f][4], data[f][6])) for f in data}
    R['instrument'] = controls.instrument(CA, CB, bright, t, pool)
    # wide field, resolved by module
    R['module_test'] = modules.module_test(pool)
    # supernova light curves plus free prompt light, all kernel bins, bootstrap covariance with the Hartlap factor
    Kobs, cov = np.array(L['kernel']), np.array(L['kernel_cov'])
    prompt = np.zeros(12)
    prompt[4:6] = .5            # light without lag splits equally between the two bins that touch zero

    def fit(cols, m):
        G = np.array(cols).T[:m]
        W = np.linalg.inv(cov[:m, :m]) * (300 - m - 2) / 299
        c = np.linalg.solve(G.T @ W @ G, G.T @ W @ Kobs[:m])
        q = Kobs[:m] - G @ c
        return c, float(q @ W @ q), (G @ c).tolist(), m - len(c)
    fits = {}
    for k in sorted(T):
        b, c = template_bins(T[k])
        a, x2, mod, dof = fit([np.r_[np.zeros(5), b], prompt], 5 + c)
        fits[k] = dict(type=T[k]['type'], band=T[k]['band'], amplitude=float(a[0]), prompt=float(a[1]), chi2=x2, dof=dof, bins=mod, last_day=T[k]['t'][-1],
                       chi2_if_explosion_2d_off=[fit([np.r_[np.zeros(5), template_bins(T[k], e)[0]], prompt], 5 + c)[1] for e in (-2., 2.)])
    a, x2, mod, dof = fit([prompt], 12)
    fits['no lag'] = dict(type='rival', band='', amplitude=0., prompt=float(a[0]), chi2=x2, dof=dof, bins=mod)
    best = None
    for tau in np.arange(5, 121, 1.0):
        b = np.array([tau / 15 * (np.exp(-a / tau) - np.exp(-(a + 15) / tau)) for a in range(0, 105, 15)])
        a, x2, mod, dof = fit([np.r_[np.zeros(5), b], prompt], 12)
        if best is None or x2 < best['chi2']:
            best = dict(type='rival', band='', amplitude=float(a[0]), prompt=float(a[1]), chi2=x2, dof=dof - 1, bins=mod, efold_days=float(tau))
    fits['exponential afterglow'] = best
    R['templates'] = fits
    R['heating_width'] = heating_width(XX.sum(0) / N.sum(), XY.sum(0) / N.sum(), cov, T, t)
    R['depth_rival'] = depth_rival(XX.sum(0) / N.sum(), XY.sum(0) / N.sum(), cov, t)
    R['expected_f200w'] = expected_f200w(R['two_part']['luna']['trailing'])
    R['geometry'] = dict(days=24., scattering_angle_deg=85., depth_pc=depth_pc(24.), depth_pc_at_mean_lag=depth_pc(L['mean_lag_days']), propagation_shift_24d_mas=24 * R['propagation']['speed_mas_day'])

    def rnd(o):
        if isinstance(o, tuple):
            o = list(o)
        if isinstance(o, dict):
            return {k: rnd(v) for k, v in o.items()}
        if isinstance(o, list):
            return [rnd(v) for v in o]
        return float(f'{o:.6g}' if abs(o) < 1e4 else f'{o:.10g}') if isinstance(o, float) else o
    R = rnd(R)
    if not write:
        return R
    os.makedirs(os.path.join(ROOT, 'outputs'), exist_ok=True)
    with open(os.path.join(ROOT, 'outputs', 'results.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(R, fh, indent=1, allow_nan=False, sort_keys=True)
    return R


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
