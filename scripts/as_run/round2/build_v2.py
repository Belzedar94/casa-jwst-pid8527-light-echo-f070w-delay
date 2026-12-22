"""build_v2.py CACHE BUNDLE STEP: turn the 3280 grid arrays into the round 2 inputs."""
import sys, os, json, glob
import numpy as np
C, B, what = sys.argv[1:4]
RAW = os.path.join(B, 'raw_inputs')
STEP = .0005


def q(a):
    r = np.round(a / STEP)
    bad = ~np.isfinite(r)
    r = np.clip(np.where(bad, 0, r), -32000, 32000).astype('i2')
    r[bad] = -32768
    return r


def items(f, long=True):
    L = [json.load(open(p)) for p in glob.glob(C + '/*f444w.json')]
    L = sorted((d for d in L if d['field'] == f), key=lambda d: d['hdr']['EXPSTART'])
    return L


def arr(d, sw=None):
    n = d['product'][:-9]
    return np.load(os.path.join(C, (n.replace('f444w', sw) if sw else n) + '.npy'))


def meta(d, sw):
    return json.load(open(os.path.join(C, d['product'][:-9].replace('f444w', sw) + '.json')))


def side_ok(d):
    h = d['hdr']
    pax = np.degrees(np.arctan2(h['PC1_1'], h['PC2_1']))      # position angle of +x on the sky
    return (pax - (h['PA_V3'] + 90) + 180) % 360 - 180        # 180 means +x = -V2, so the low x half is module A (V2 > 0)


S = slice(1096, 2184)
if what == 'luna_wide':
    L = items('luna')
    print(len(L), [d['product'][8:12] for d in L], 'x axis minus V2 (deg)', [round(side_ok(d)) for d in L])
    mod = np.stack([np.load(os.path.join(C, d['product'][:-9] + '_mod.npy')) for d in L])
    A = np.stack([arr(d) for d in L])
    y, x = np.nonzero(np.isfinite(A).any(0))
    y0, y1, x0, x1 = y.min() // 8 * 8, y.max() + 1, x.min() // 8 * 8, x.max() + 1
    W = np.s_[:, y0:y1, x0:x1]
    print('bbox', y0, y1, x0, x1, 'module at the centre', [int(m[1640, 1640]) for m in mod], 'common footprint sides', np.unique(mod[0][np.isfinite(A).all(0)]))
    A = A[W]
    obs = np.array([d['product'][8:12] for d in L])
    org = np.array([y0, x0])
    with np.load(RAW + '/luna_f444w.npz') as z:
        ref, k = z['cube'], list(z['obs']).index(obs[3])
    a = A[3][1096 - y0:2184 - y0, 1096 - x0:2184 - x0]
    print('centre equals round 1 cube:', int((q(a - np.nanmedian(a)) != ref[k]).sum()), 'pixels differ')
    np.savez_compressed(RAW + '/luna_wide_f444w.npz', cube=q(A), step=STEP, mjd=[d['hdr']['EXPSTART'] for d in L], obs=obs, origin=org, centre=[350.8625, 56.8308], pixel_arcsec=.125)
    over = [(0, *np.nonzero(np.nan_to_num(np.abs(A - np.array([np.nanmedian(c) for c in A])[:, None, None])) > 15.5))]
    val = [A[over[0][1:]]]
    del A
    M = [meta(d, 'f070w') for d in L]
    D = np.stack([arr(d, 'f070w') for d in L])[W]
    np.savez_compressed(RAW + '/luna_wide_f070w.npz', cube=q(D), step=STEP, mjd=[d['hdr']['EXPSTART'] for d in M], obs=obs, origin=org, centre=[350.8625, 56.8308], pixel_arcsec=.125)
    over.append((1, *np.nonzero(np.nan_to_num(np.abs(D)) > 15.5)))
    val.append(D[over[1][1:]])
    print('uncapped values stored', len(val[0]), len(val[1]))
    np.savez_compressed(RAW + '/luna_modules.npz', module=mod[W], obs=obs, over_band=np.r_[np.zeros(len(val[0]), 'i1'), np.ones(len(val[1]), 'i1')],
                        over_epoch=np.r_[over[0][1], over[1][1]].astype('i1'), over_y=np.r_[over[0][2], over[1][2]].astype('i2'), over_x=np.r_[over[0][3], over[1][3]].astype('i2'), over_value=np.concatenate(val).astype('f4'))
elif what == 'maki':
    from hashlib import sha256
    L = items('maki')
    d = next(e for e in L if e['product'][8:12] == 'o031')
    for sw in (None, 'f200w'):
        m = meta(d, sw or 'f444w')
        a = arr(d, sw)[S, S]
        med = float(np.nanmedian(a))
        p = RAW + f"/maki_{sw or 'f444w'}.npz"
        with np.load('bundle_p2/raw_inputs/' + os.path.basename(p)) as z:
            z = dict(z)
        z['cube'] = np.concatenate([q(a - med)[None], z['cube']])
        z['mjd'] = np.r_[m['hdr']['EXPSTART'], z['mjd']]
        z['obs'] = np.r_[['o031'], z['obs']]
        z['sky_median'] = np.r_[med, z['sky_median']]
        assert (np.diff(z['mjd']) > 0).all()
        np.savez_compressed(p, **z)
        print(p, z['cube'].shape, z['obs'][:3], z['mjd'][:3], 'finite', np.isfinite(a).mean())
elif what == 'stars':
    out = {}
    for f, sw in (('luna', 'f070w'), ('greebo', 'f200w'), ('maki', 'f200w')):
        L = items(f)
        if len(L) < 12 or not all(os.path.exists(os.path.join(C, d['product'][:-9].replace('f444w', sw) + '.json')) for d in L):
            print('skip', f)
            continue
        D = np.stack([arr(d, sw)[S, S] for d in L])
        for c in D:
            c -= np.nanmedian(c)
        s = np.sort(np.nan_to_num(D, nan=0), 0)[1]
        y, x = np.nonzero(s > 15.5)
        out.update({f + '_y': y, f + '_x': x, f + '_value': s[y, x].astype('f4')})
        print(f, len(L), 'pixels above 15.5:', len(y), 'above 30:', int((s > 30).sum()), 'max', float(s.max()))
    np.savez_compressed(RAW + '/bright_stars.npz', **out)
elif what == 'prov':
    P = {p['product']: p for p in json.load(open('bundle_p2/raw_inputs/provenance.json'))}
    for p in glob.glob(C + '/jw*.json'):
        d = json.load(open(p))
        h = d['hdr']
        e = P.setdefault(d['product'], dict(field=d['field'], product=d['product'], s3_key=d['s3_key'], sci_shape=d['sci_shape'], sci_sha256_float32le=d['sci_sha256_float32le'],
                                            date_beg=h['DATE-BEG'], mjd_start=h['EXPSTART'], crds_context=h['CRDS_CTX'], cal_version=h['CAL_VER'], bunit=h['BUNIT']))
        e['wcs'] = {k: h[k] for k in ('CRVAL1', 'CRVAL2', 'CRPIX1', 'CRPIX2', 'PC1_1', 'PC1_2', 'PC2_1', 'PC2_2', 'CDELT1')}
        e['pa_v3'] = h['PA_V3']
        e['module_gap_columns'] = d['gap']
    json.dump(sorted(P.values(), key=lambda p: p['product']), open(RAW + '/provenance.json', 'w', newline='\n'), indent=1)
    print(len(P), 'with wcs', sum('wcs' in p for p in P.values()), [p for p in P if 'wcs' not in P[p]])
