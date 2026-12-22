"""Controls: calibrated delay test, directional translation curve, instrument variants."""
import json
import os
import numpy as np
from scipy.fft import irfft2, next_fast_len, rfft2
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, label, map_coordinates, maximum_filter, shift as nshift
from scipy.signal import fftconvolve
from core import HOLD, PIX, RAW, acf_fit, antisymmetry, before_halo, block_cov, highpass, pair_terms, prepare, recentre, response, star_map


def kernel(XY, XX, N, t):
    S, C = XX.sum(0) / N.sum(), XY.sum(0) / N.sum()
    return (np.linalg.pinv(response(t, acf_fit(S, t))) @ C.ravel())[:-1]


def contrast(K):
    """Positive minus negative lag response, 0 to 60 d against -60 to 0 d. Zero for any symmetric (no lag) response."""
    return K[..., 5:9].sum(-1) - K[..., 1:5].sum(-1)


def measure(CA, CB, bright, t):
    X, Y, act, _, led = prepare(CA, CB, bright)
    XY, XX, _, N = block_cov(X, Y, act)
    K = kernel(XY, XX, N, t)
    q = antisymmetry(XY.sum(0), XX.sum(0), t, 3, 35, True)
    return dict(antisymmetry=float(antisymmetry(XY.sum(0), XX.sum(0), t, 3, 35)), sum_0_60=float(K[5:9].sum()), contrast=float(contrast(K)),
                positive_pairs=int((q > 0).sum()), pixels=led['used'])


def dihedral(a, k):
    a = np.rot90(a, k % 4, (-2, -1))
    return a[..., ::-1] if k >= 4 else a


def moved(a, dy, dx, fill):
    """Shift without wrap around."""
    o = np.full_like(a, fill)
    ny, nx = a.shape[-2:]
    o[..., max(dy, 0):ny + min(dy, 0), max(dx, 0):nx + min(dx, 0)] = a[..., max(-dy, 0):ny + min(-dy, 0), max(-dx, 0):nx + min(-dx, 0)]
    return o


def subpixel(c, dy, dx, blur):
    g = np.isfinite(c)
    v = np.where(g, c, 0)
    v = v - dy * np.gradient(v, axis=0) - dx * np.gradient(v, axis=1)
    if blur > .05:
        v = gaussian_filter(v, blur)
    return np.where(g, v, np.nan).astype('f4')


def sky_setups(n, seed):
    """Turned, mirrored and displaced copies of the real F070W sky: same noise, stars and scattered light, unrelated to the dust in front."""
    rng = np.random.default_rng(seed)
    return [dict(turn=1 + i % 7, dy=int(rng.integers(-60, 61)), dx=int(rng.integers(-60, 61)), field=rng.normal(0, 5 / PIX, 2), epoch=rng.normal(0, 10 / PIX, (13, 2)), blur=float(rng.uniform(0, .6))) for i in range(n)]


def background(CB, bright, s):
    return moved(dihedral(CB, s['turn']), s['dy'], s['dx'], np.nan), moved(dihedral(bright, s['turn']), s['dy'], s['dx'], 0)


def prompt_only(CA, CB, bright, t, amp, s):
    """A no lag world: unrelated real F070W sky plus amp x F444W of the same epoch, misregistered and blurred, before any masking or selection."""
    Z, b = background(CB, bright, s)
    R = recentre(CA)
    Z = Z + amp * np.stack([subpixel(c, *(s['field'] + e), s['blur']) for c, e in zip(R, s['epoch'])])
    return measure(CA, Z, b, t)


def known_lag(CA, CB, bright, t, amp, lag, s):
    """Positive control: the optical signal is the F444W film interpolated at t - lag. Epochs outside the film are dropped."""
    R = recentre(CA)
    keep = np.nonzero((t - lag >= t[0]) & (t - lag <= t[-1]))[0]
    Z, b = background(CB, bright, s)
    sig = []
    for i in keep:
        u = t[i] - lag
        j = int(np.clip(np.searchsorted(t, u) - 1, 0, len(t) - 2))
        w = (u - t[j]) / (t[j + 1] - t[j])
        sig.append((1 - w) * R[j] + w * R[j + 1])
    return measure(CA[keep], Z[keep] + amp * np.stack(sig), b, t[keep])


def sign_flip(XY, XX, t, seed=21, n=20000):
    """Without lag each sky block's numerator is symmetric about zero. Random signs of whole blocks give the null."""
    a = pair_terms(XY, XX, t, 3, 35)[0].sum(-1)
    rng = np.random.default_rng(seed)
    s = rng.integers(0, 2, (n, len(a))) * 2 - 1
    return dict(blocks=int(len(a)), positive_blocks=int((a > 0).sum()), z=float(a.sum() / np.sqrt((a**2).sum())), draws=n, exceed=int((np.abs(s @ a) >= abs(a.sum())).sum()))


# ---------------------------------------------------------------- translation curve
def propagation(X, act, t):
    """Velocity of the F444W pattern: mean masked cross correlation of neighbouring epochs along every trial velocity."""
    n = next_fast_len(1088 + 40, True)
    M = act.astype('f8')
    FM = rfft2(M, (n, n))
    F = [(rfft2(x * M, (n, n)), rfft2(x * x * M, (n, n))) for x in X]
    v = np.arange(-40, 40.1, 1.)
    vy, vx = np.meshgrid(v, v, indexing='ij')
    maps = []
    for i in range(len(t) - 1):
        dt = t[i + 1] - t[i]
        c = irfft2(np.conj(F[i][0]) * F[i + 1][0], (n, n))
        a, b = irfft2(np.conj(F[i][1]) * FM, (n, n)), irfft2(np.conj(FM) * F[i + 1][1], (n, n))
        r = np.roll(c / np.sqrt(np.maximum(a * b, 1e-12)), (20, 20), (0, 1))[:41, :41]
        maps.append(map_coordinates(r, [20 + vy * dt / PIX, 20 + vx * dt / PIX], order=3, mode='nearest'))
    maps = np.array(maps)

    def peak(m):
        k = np.unravel_index(m.argmax(), m.shape)
        o = []
        for ax in (0, 1):
            s = [m[tuple(np.clip(np.add(k, d * np.eye(2, dtype=int)[ax]), 0, len(v) - 1))] for d in (-1, 0, 1)]
            o.append(v[k[ax]] + .5 * (s[0] - s[2]) / (s[0] - 2 * s[1] + s[2]))
        return np.array(o), float(m.max())
    p, r = peak(maps.mean(0))
    jk = np.array([peak(np.delete(maps, i, 0).mean(0))[0] for i in range(len(maps))])
    e = np.sqrt((len(jk) - 1) * jk.var(0))
    sp = float(np.hypot(*p))
    # grid: +y north, +x west
    return dict(north_mas_day=float(p[0]), west_mas_day=float(p[1]), err_mas_day=[float(q) for q in e], speed_mas_day=sp,
                position_angle_deg=float(np.degrees(np.arctan2(-p[1], p[0])) % 360), mean_correlation=r)


def translation(X, Y, act, sky, t, vel, dmax=900, step=50):
    """Move the filtered F070W maps bodily along the echo motion (and across it) on one fixed set of pixels and measure the statistic."""
    u = np.array([vel['north_mas_day'], vel['west_mas_day']]) / vel['speed_mas_day']
    out = {}
    for name, w in (('along', u), ('across', np.array([-u[1], u[0]]))):
        D = np.arange(-200 if name == 'along' else -400, (dmax if name == 'along' else 400) + 1, step)
        i, j = np.nonzero(act)
        ok = np.ones(len(i), bool)
        for d in D:
            a, b = np.rint(i - w[0] * d / PIX).astype(int), np.rint(j - w[1] * d / PIX).astype(int)
            g = (a >= 0) & (a < act.shape[0]) & (b >= 0) & (b < act.shape[1])
            g[g] = sky[a[g], b[g]]
            ok &= g
        i, j = i[ok], j[ok]
        x = X[:, i, j]
        XX = x @ x.T
        val = []
        for d in D:
            y = np.stack([map_coordinates(q, [i - w[0] * d / PIX, j - w[1] * d / PIX], order=1) for q in Y])
            val.append(float(antisymmetry(x @ y.T, XX, t, 3, 35)))
        o = dict(shift_mas=[float(d) for d in D], antisymmetry=val, pixels=int(ok.sum()))
        s = np.sign(val)
        k0 = int(np.nonzero(D == 0)[0][0])
        z = [k for k in range(k0, len(D) - 1) if s[k] != s[k + 1]]
        o['zero_crossing_mas'] = float(D[z[0]] + step * val[z[0]] / (val[z[0]] - val[z[0] + 1])) if z else None
        out[name] = o
    v = np.array(out['along']['antisymmetry'])
    D = np.array(out['along']['shift_mas'])
    out['largest_change_within_50_mas'] = float(max(np.abs(np.array(out[q]['antisymmetry'])[np.abs(np.array(out[q]['shift_mas'])) <= 50] - out[q]['antisymmetry'][int(np.nonzero(np.array(out[q]['shift_mas']) == 0)[0][0])]).max() for q in ('along', 'across')))
    out['value_at_zero'] = float(v[D == 0][0])
    return out


# ---------------------------------------------------------------- instrument variants
def psf(C, S):
    """Median stamp (25 x 25) of isolated static stars of 1 to 12 MJy/sr, recentred by its own centroid."""
    g = np.isfinite(C).all(0)
    med = np.where(g, np.median(np.where(g, C, 0), 0), np.nan)
    pk = (med == maximum_filter(np.nan_to_num(med, nan=-9), 25)) & (med > 1) & (med < 12) & (S < 14)
    st = []
    for y, x in zip(*np.nonzero(pk)):
        a = med[y - 12:y + 13, x - 12:x + 13]
        if a.shape != (25, 25) or not np.isfinite(a).all():
            continue
        a = a - np.median(np.r_[a[0], a[-1], a[:, 0], a[:, -1]])
        g = np.mgrid[-2:3, -2:3]
        c = a[10:15, 10:15]
        d = [(g[k] * c).sum() / c.sum() for k in (0, 1)]
        if np.hypot(*d) < 1:
            st.append(nshift(a, [-d[0], -d[1]], order=1) / a[8:17, 8:17].sum())
    p = np.clip(np.median(st, 0), 0, None)
    yy, xx = np.mgrid[-12:13, -12:13]
    p[np.hypot(yy, xx) > 12] = 0
    return p / p.sum(), len(st)


def width(p):
    """Width from second moments within 0.5 arcsec, times 2.355. Includes wings, so larger than the core FWHM."""
    yy, xx = np.mgrid[-12:13, -12:13]
    k = np.hypot(yy, xx) < 4
    return float(2.3548 * np.sqrt((p[k] * (yy[k]**2 + xx[k]**2)).sum() / p[k].sum() / 2) * .125)


def matched(C, p, sky):
    w = fftconvolve(sky.astype('f8'), p, 'same')
    return np.stack([np.where(sky & (w > .5), fftconvolve(np.where(sky, c, 0), p, 'same') / np.maximum(w, .05), np.nan) for c in C]).astype('f4')


def spike_tracks(S, pa_v3, sky_shape):
    """Discs do not follow diffraction spikes. Draw spikes every 30 degrees from the V3 axis at the roll angle of every epoch, 4 pixels wide, up to 16 arcsec long."""
    M = np.zeros(sky_shape, bool)
    lab, n = label(S > 2.0001, np.ones((3, 3)))
    for k in range(1, n + 1):
        y, x = np.nonzero(lab == k)
        if len(y) < 4:
            continue
        v = S[y, x]
        c, b = (np.average(y, weights=v), np.average(x, weights=v)), v.max()
        L = 36 if b < 8 else 72 if b < 30 else 128
        for pa in pa_v3:
            for a in np.radians(pa + np.arange(0, 360, 30)):
                r = np.arange(0, L, .5)
                for h in (-1.5, -.5, .5, 1.5):
                    i = np.rint(c[0] + r * np.cos(a) - h * np.sin(a)).astype(int)
                    j = np.rint(c[1] - r * np.sin(a) - h * np.cos(a)).astype(int)
                    g = (i >= 0) & (i < M.shape[0]) & (j >= 0) & (j < M.shape[1])
                    M[i[g], j[g]] = True
    return M


def instrument(CA, CB, bright, t, pool):
    """Each entry reruns masking, filtering, selection and the statistic."""
    A, B = recentre(CA), recentre(CB)
    S = star_map(B, bright)
    X, Y, act, sky, _ = prepare(CA, CB, bright)
    pa = [p['pa_v3'] for p in json.load(open(os.path.join(RAW, 'provenance.json'), encoding='utf-8')) if p['field'] == HOLD[0] and 'f444w' in p['product'] and p['product'][8:12] != HOLD[1]]
    assert len(pa) == len(t) == 12      # training rolls only, the July epoch takes no part
    (pA, nA), (pB, nB) = psf(A, S), psf(B, S)
    far = distance_transform_edt(~binary_dilation(S > 30.0001)) <= 80
    wide = ((.1001, 6), (.5001, 18), (2.0001, 36), (8.0001, 72), (30.0001, 128))
    MA, MB = matched(A, pB, sky), matched(B, pA, sky)

    def run(k):
        ring = None
        if k == 'as adopted':
            q = (X, Y, act)
        elif k == 'round 1 order and capped stars':
            q = legacy(CA, CB)
        elif k == 'star discs doubled in radius':
            q = prepare(CA, CB, bright, rings=wide)[:3]
        elif k == 'spike tracks at the 12 training roll angles':
            q = prepare(CA, CB, bright, extra=spike_tracks(S, pa, sky.shape))[:3]
        elif k == 'PSF matched':
            q = prepare(MA, MB, bright)[:3]
        elif k == 'PSF matched, 10 arcsec around bright stars removed':
            q = prepare(MA, MB, bright, extra=far)[:3]
        else:      # inside the star neighbourhoods: only pixels that the halo step itself removes. They hold echo as well as star light
            m = np.isfinite(A).all(0) & np.isfinite(B).all(0) & ~binary_dilation(np.nan_to_num(np.sort(B, 0)[1], nan=9) > .5, iterations=3)
            ring = m & ~sky & (S < .5) & (distance_transform_edt(~(S > 2.0001)) <= 36) & before_halo(A, B)[3]
            x, y = (np.stack([highpass(c, m, 24) for c in C]) for C in (A, B))
            x, y = x - x.mean(0), y - y.mean(0)
            l = 6 * 1.4826 * np.median(np.abs(Y[:, act]))
            q = (x, np.clip(y, -l, l), ring)
        XY, XX, _, N = block_cov(*q)
        rng = np.random.default_rng(31)
        b = [float(antisymmetry(XY[i].sum(0), XX[i].sum(0), t, 3, 35)) for i in (rng.integers(0, len(N), len(N)) for _ in range(300))]
        r = antisymmetry(XY.sum(0), XX.sum(0), t, 3, 35, True)
        return dict(antisymmetry=float(antisymmetry(XY.sum(0), XX.sum(0), t, 3, 35)), err=float(np.std(b)), positive_pairs=int((r > 0).sum()), pairs=int(len(r)), pixels=int(N.sum()))
    names = ['as adopted', 'round 1 order and capped stars', 'star discs doubled in radius', 'spike tracks at the 12 training roll angles', 'PSF matched', 'PSF matched, 10 arcsec around bright stars removed', 'halo mask pixels only']
    return dict(variants=dict(zip(names, pool.map(run, names))), psf=dict(f444w_stars=nA, f070w_stars=nB, f444w_moment_width_arcsec=width(pA), f070w_moment_width_arcsec=width(pB)))


def legacy(CA, CB):
    """Round 1 order: halo pixels took part in the high pass filter and star brightness was capped at 16 MJy/sr."""
    from core import select
    A, B = recentre(CA), recentre(CB)
    act, sky, _ = select(A, B, np.zeros(A.shape[1:]))
    s1, s2 = np.nan_to_num(np.sort(A, 0)[1], nan=9), np.nan_to_num(np.sort(B, 0)[1], nan=9)
    from core import spikes
    m = np.isfinite(A).all(0) & np.isfinite(B).all(0) & ~(binary_dilation(s1 > .1201, iterations=4) | binary_dilation(s2 > .1001, iterations=5))
    m &= ~(spikes(A, m, 30) | spikes(B, m, 8))
    X, Y = (np.stack([highpass(c, m, 24) for c in C]) for C in (A, B))
    X, Y = X - X.mean(0), Y - Y.mean(0)
    l = 6 * 1.4826 * np.median(np.abs(Y[:, act]))
    return X, np.clip(Y, -l, l), act
