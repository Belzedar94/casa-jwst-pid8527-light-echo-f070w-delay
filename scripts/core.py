"""Shared estimator. numpy and scipy only. Uncapped star map; stars and halos leave the map before any filtering."""
import os
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, uniform_filter
from scipy.optimize import curve_fit

ROOT = os.environ.get('F64_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'raw_inputs')
EDGES = np.arange(-75.0, 106.0, 15.0)      # kernel bins in days, short wave time minus F444W time
MID = (EDGES[1:] + EDGES[:-1]) / 2
HOLD = ('luna', 'o027')                    # Luna epoch never used while the method was developed
FIELDS = (('luna', 'f070w'), ('greebo', 'f200w'), ('maki', 'f200w'))
PIX = 125.0                                # mas per pixel
RINGS = ((.1001, 4), (.5001, 9), (2.0001, 18), (8.0001, 36), (30.0001, 64))   # star brightness (MJy/sr) and mask radius (pixels)


def load(field, band, hold=False):
    with np.load(os.path.join(RAW, f'{field}_{band}.npz')) as z:
        q, step, mjd, obs = z['cube'], z['step'], z['mjd'], [str(o) for o in z['obs']]
    k = [i for i, o in enumerate(obs) if hold or (field, o) != HOLD]
    c = q[k].astype('f4') * np.float32(step)
    c[q[k] == -32768] = np.nan
    return c, mjd[k], [obs[i] for i in k]


def bright_map(field):
    """Uncapped brightness of the pixels that the 16 MJy/sr storage limit of the cubes cuts off (zero elsewhere)."""
    with np.load(os.path.join(RAW, 'bright_stars.npz')) as z:
        m = np.zeros((1088, 1088), 'f4')
        m[z[field + '_y'], z[field + '_x']] = z[field + '_value']
    return m


def highpass(c, m, size):
    v = np.where(m, c, 0).astype('f8')
    w = uniform_filter(m.astype('f8'), size)
    return np.where(m, c - uniform_filter(v, size) / np.maximum(w, .05), 0)


def recentre(C):
    return C - np.nanmedian(C.reshape(len(C), -1), 1)[:, None, None]


def star_map(CB, bright):
    """Second lowest value of each pixel over the epochs, with the storage limit undone where a star exceeds it."""
    return np.maximum(np.clip(np.sort(np.nan_to_num(CB, nan=0), 0)[1], 0, None), bright)


def halo_mask(s, rings=RINGS):
    M = np.zeros(s.shape, bool)
    for th, r in rings:
        k = s > th
        if r > 9:
            k &= uniform_filter(k.astype('f4'), 3) > .6
        if k.any():
            M |= distance_transform_edt(~k) <= r
    return M


def spikes(C, m, k):
    q = np.sort(C, 0)
    mad = 1.4826 * np.median(np.abs(C[:, m] - np.median(C[:, m], 0)))
    hi = np.nan_to_num(q[-1] - q[-2], nan=9) > k * mad
    lo = np.nan_to_num(q[1] - q[0], nan=9) > k * mad
    return binary_dilation(hi) | binary_dilation(lo)


def before_halo(CA, CB):
    """Common footprint, static sources, one epoch artefacts, and what is left before star halos are removed."""
    foot = np.isfinite(CA).all(0) & np.isfinite(CB).all(0)
    s1 = np.nan_to_num(np.sort(CA, 0)[1], nan=9)
    s2 = np.nan_to_num(np.sort(CB, 0)[1], nan=9)
    static = binary_dilation(s1 > .1201, iterations=4) | binary_dilation(s2 > .1001, iterations=5)
    m = foot & ~static
    art = m & (spikes(CA, m, 30) | spikes(CB, m, 8))
    return foot, static, art, m & ~art


def select(CA, CB, bright, frac=.30, extra=None, rings=RINGS):
    """Masks and pixel ledger from recentred cubes. Nothing is filtered here."""
    foot, static, art, m = before_halo(CA, CB)
    h = halo_mask(star_map(CB, bright), rings)
    if extra is not None:
        h |= extra
    halo = m & h
    sky = m & ~halo
    v = np.sqrt(gaussian_filter(np.where(sky, np.where(np.isfinite(CA), CA, 0).std(0), 0), 3)
                / np.maximum(gaussian_filter(sky.astype('f4'), 3), .05))
    act = sky & (v >= np.quantile(v[sky], 1 - frac))
    led = dict(raw=int(foot.size), outside_common_footprint=int((~foot).sum()),
               static_source=int((foot & static).sum()), artefact=int(art.sum()), star_halo=int(halo.sum()),
               low_dust_activity=int((sky & ~act).sum()), used=int(act.sum()))
    return act, sky, led


def prepare(CA, CB, bright, hp=24, frac=.30, extra=None, rings=RINGS):
    """Order: recentre, mask (sources, artefacts, halos), high pass on clean sky only, remove epoch mean, clip."""
    CA, CB = recentre(CA), recentre(CB)
    act, sky, led = select(CA, CB, bright, frac, extra, rings)
    X = np.stack([highpass(c, sky, hp) for c in CA])
    Y = np.stack([highpass(c, sky, hp) for c in CB])
    X -= X.mean(0)
    Y -= Y.mean(0)
    lim = 6 * 1.4826 * np.median(np.abs(Y[:, act]))
    np.clip(Y, -lim, lim, out=Y)
    return X, Y, act, sky, led


def block_cov(X, Y, sel, size=80):
    i, j = np.nonzero(sel)
    u, inv = np.unique((i // size) * 1000 + j // size, return_inverse=True)
    o = np.argsort(inv, kind='stable')
    e = np.r_[0, np.cumsum(np.bincount(inv))]
    x, y = X[:, sel][:, o], Y[:, sel][:, o]
    XY = np.stack([x[:, a:b] @ y[:, a:b].T for a, b in zip(e[:-1], e[1:])])
    XX = np.stack([x[:, a:b] @ x[:, a:b].T for a, b in zip(e[:-1], e[1:])])
    YY = np.stack([y[:, a:b] @ y[:, a:b].T for a, b in zip(e[:-1], e[1:])])
    return XY, XX, YY, np.diff(e)


def proj(n):
    return np.eye(n) - 1 / n


def acf_fit(S, t):
    """F444W autocovariance s2*exp(-(d/T)^p) plus white noise, seen through the epoch demeaning."""
    n, P, d = len(t), proj(len(t)), np.abs(t[:, None] - t[None])

    def f(_, s2, T, p, w):
        return (P @ (s2 * np.exp(-(d / T)**p) + w * np.eye(n)) @ P).ravel()
    q, _ = curve_fit(f, None, S.ravel(), p0=[np.trace(S) / n, 25, 1, np.trace(S) / n * .05],
                     bounds=([0, 2, .3, 0], [1, 300, 2, 1]))
    return q


def response(t, q, edges=EDGES):
    """Expected cross covariance for unit response in each lag bin, plus a same epoch common term."""
    P, (s2, T, p, _) = proj(len(t)), q
    G = []
    for a, b in zip(edges[:-1], edges[1:]):
        tau = np.linspace(a, b, 9)
        tau = (tau[1:] + tau[:-1]) / 2
        d = t[None, :, None] - t[:, None, None] - tau
        G.append((P @ (s2 * np.exp(-(np.abs(d) / T)**p)).mean(2) @ P).ravel())
    G.append((P @ P).ravel())
    return np.array(G).T


def corr(XY, XX, YY):
    return XY / np.sqrt(np.outer(np.diag(XX), np.diag(YY)))


def pair_terms(XY, XX, t, lo, hi):
    """Numerator and denominator of the model free statistic for all epoch pairs lo <= dt < hi, last axis is the pair."""
    i, j = np.nonzero((t[None] - t[:, None] >= lo) & (t[None] - t[:, None] < hi))
    return XY[..., i, j] - XY[..., j, i], (XX[..., i, i] + XX[..., j, j] - 2 * XX[..., i, j]) / 2


def antisymmetry(XY, XX, t, lo, hi, pairs=False):
    """(x_i y_j - x_j y_i) over (x_i - x_j)^2 / 2, i before j. Ratio of sums over the pairs, or one ratio per pair."""
    a, b = pair_terms(XY, XX, t, lo, hi)
    return a / b if pairs else a.sum(-1) / b.sum(-1)
