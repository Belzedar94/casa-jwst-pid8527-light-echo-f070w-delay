"""Module resolved pair statistic of the wide Luna field (3280 x 3280 grid) from raw_inputs/luna_wide_*.npz.

NIRCam has two modules side by side. The primary module (B) stares at the common footprint; the second one (A) sweeps other sky.
Sky outside the common footprint therefore belongs partly to the edges of module B and partly to module A."""
import os
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, uniform_filter
from core import RAW, RINGS


def wide(band):
    with np.load(os.path.join(RAW, f'luna_wide_{band}.npz')) as z:
        q = z['cube']
        c = q.astype('f4') * np.float32(z['step'])
        c[q == -32768] = np.nan
        return c, z['mjd'], [str(o) for o in z['obs']], z['origin']


def hp(c, m):
    g = m & np.isfinite(c)
    w = uniform_filter(g.astype('f4'), 24)
    return np.where(g, c - uniform_filter(np.where(g, c, 0), 24) / np.maximum(w, .05), np.nan).astype('f4')


def pair_tables(pool, capped=False):
    A, t, obs, org = wide('f444w')
    B, tb, ob2, _ = wide('f070w')
    assert obs == ob2 and np.abs(t - tb).max() < .1
    with np.load(os.path.join(RAW, 'luna_modules.npz')) as z:
        side, mobs = z['module'], [str(o) for o in z['obs']]
        if not capped:        # undo the 16 MJy/sr storage limit
            for k, C in enumerate((A, B)):
                g = z['over_band'] == k
                C[z['over_epoch'][g], z['over_y'][g], z['over_x'][g]] = z['over_value'][g]
    assert mobs == obs
    for C in (A, B):
        for c in C:
            c -= np.nanmedian(c)
    fa, fb = np.isfinite(A), np.isfinite(B)
    common = fa.all(0)
    centre = binary_dilation(common, iterations=8)
    cov = (fa & fb).sum(0)
    r = np.where(cov >= 3, 1, 0)[None]
    s1, s2 = (np.nan_to_num(np.take_along_axis(np.sort(C, 0), r, 0)[0]) for C in (A, B))
    st = binary_dilation(s1 > .35, iterations=4)
    for th, rad in ((.07, 4),) + RINGS[1:]:
        k = s2 > round(th, 1 if th > .1 else 2)
        if rad > 9:
            k &= uniform_filter(k.astype('f4'), 3) > .6
        st |= distance_transform_edt(~k) <= rad
    good = (cov >= 2) & ~st
    X = np.stack(list(pool.map(lambda c: hp(c, good), A)))
    Y = np.stack(list(pool.map(lambda c: hp(c, good), B)))
    ly = 6 * 1.4826 * np.nanmedian(np.abs(Y))
    ny = np.abs(Y) > ly * 1.5
    np.clip(Y, -ly, ly, out=Y)
    np.clip(X, -.5, .5, out=X)
    J = np.isfinite(X) & np.isfinite(Y) & ~ny
    X[~J], Y[~J] = np.nan, np.nan
    n = J.sum(0)
    good &= n >= 4
    X -= np.nansum(X, 0) / np.maximum(n, 1)
    Y -= np.nansum(Y, 0) / np.maximum(n, 1)
    N = good.shape
    yy, xx = np.mgrid[:N[0], :N[1]]
    blk = ((yy + org[0]) // 80) * 1000 + (xx + org[1]) // 80
    everB = ((side == 2) & fa).any(0)             # touched by module B in some epoch

    def one(ij):
        i, j = ij
        ok0 = J[i] & J[j] & good
        out = {}
        for reg, sel in (('outer', ~centre), ('centre', common)):
            ok = ok0 & sel
            if ok.sum() < 3e4:
                continue
            d = np.where(ok, X[i] - X[j], 0)
            v = gaussian_filter(d**2, 3) / np.maximum(gaussian_filter(ok.astype('f4'), 3), .05)
            m = ok & (v >= np.quantile(v[ok], .7))
            parts = {reg: m}
            if reg == 'outer':
                a, b = side[i], side[j]
                parts.update({'module B edges': m & (a == 2) & (b == 2), 'module A': m & (a == 1) & (b == 1), 'mixed modules': m & (a != b),
                              'module A in every epoch': m & (a == 1) & (b == 1) & ~everB})
            for nm, k in parts.items():
                x0, x1, y0, y1 = (V[k].astype('f8') for V in (X[i], X[j], Y[i], Y[j]))
                u, inv = np.unique(blk[k], return_inverse=True)
                out[nm] = (u, np.bincount(inv, x0 * y1 - x1 * y0), np.bincount(inv, (x0 - x1)**2 / 2), np.bincount(inv))
        return obs[i], obs[j], float(t[j] - t[i]), out
    P = [(i, j) for i in range(len(t)) for j in range(i + 1, len(t)) if 3 <= t[j] - t[i] < 35]
    return list(pool.map(one, P))


def boot_ratio(u, a, b, seed=7, nb=500):
    v, inv = np.unique(u, return_inverse=True)
    a, b = np.bincount(inv, a), np.bincount(inv, b)
    rng = np.random.default_rng(seed)
    e = float(np.std([a[k].sum() / b[k].sum() for k in (rng.integers(0, len(v), len(v)) for _ in range(nb))]))
    r = float(a.sum() / b.sum())
    return dict(antisymmetry=r, err=e, z=r / e, sky_blocks=int(len(v)))


def module_test(pool, capped=False):
    T = pair_tables(pool, capped)
    names = ('centre', 'outer', 'module B edges', 'module A', 'mixed modules', 'module A in every epoch')
    tot = sum(o['outer'][2].sum() for _, _, _, o in T if 'outer' in o)
    R = {}
    for nm in names:
        q = [(a, b, d, o[nm]) for a, b, d, o in T if nm in o and len(o[nm][0])]
        if not q:
            R[nm] = dict(epoch_pairs=0, pixel_pairs=0, weight_in_outer=0.)
            continue
        s = boot_ratio(*(np.concatenate([w[3][k] for w in q]) for k in range(3))) if nm != 'mixed modules' else {}
        r = [float(w[3][1].sum() / w[3][2].sum()) for w in q]
        s.update(epoch_pairs=len(q), positive_pairs=int(np.sum(np.array(r) > 0)), pixel_pairs=int(sum(w[3][3].sum() for w in q)),
                 pairs=[dict(i=w[0], j=w[1], dt_days=w[2], ratio=v, pixels=int(w[3][3].sum())) for w, v in zip(q, r)])
        if nm != 'centre':
            s['weight_in_outer'] = float(sum(w[3][2].sum() for w in q) / tot)
        R[nm] = s
    a, b = R['centre'], R['module A']
    R['centre_minus_module_A_z'] = float((a['antisymmetry'] - b['antisymmetry']) / np.hypot(a['err'], b['err']))
    return R
