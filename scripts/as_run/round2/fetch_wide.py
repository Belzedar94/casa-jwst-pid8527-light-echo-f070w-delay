"""fetch_wide.py PROVENANCE OUTDIR: SCI arrays from public S3 -> 3280 x 3280 grid of 0.125 arcsec, plus NIRCam module map per epoch."""
import sys, os, json, hashlib, time, warnings
import numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
warnings.simplefilter('ignore')
B = 'https://stpubdata.s3.us-east-1.amazonaws.com/'
S = requests.Session()
S.mount('https://', requests.adapters.HTTPAdapter(pool_maxsize=40))
C = dict(luna=(350.8625, 56.8308), greebo=(350.25, 58.2011), maki=(347.675, 59.9219))
SC, N = .125, 3280


def rng(u, a, b):
    for k in range(6):
        try:
            r = S.get(u, headers={'Range': f'bytes={a}-{b}'}, timeout=(10, 60))
            if r.status_code == 206 and len(r.content) == b - a + 1:
                return r.content
        except Exception:
            time.sleep(1)
    raise IOError((u, a))


def headers(u, want='SCI'):
    off, out = 0, []
    while True:
        buf = b''
        m = None
        while m is None:
            buf += rng(u, off + len(buf), off + len(buf) + 28799)
            t = buf.decode('latin1')
            m = next((i for i in range(0, len(t), 80) if t[i:i + 80].rstrip() == 'END'), None)
        h = fits.Header.fromstring(t[:m + 80])
        hl = (m // 2880 + 1) * 2880
        n = abs(h['BITPIX']) // 8 if h['NAXIS'] else 0
        for k in range(h['NAXIS']):
            n *= h[f'NAXIS{k+1}']
        out.append((h, off + hl))
        off += hl + (n + 2879) // 2880 * 2880
        if h.get('EXTNAME') == want:
            return out


def sci(key):
    H = headers(B + key)
    h, o = H[-1]
    nb = h['NAXIS1'] * h['NAXIS2'] * 4
    ch = 8 << 20
    with ThreadPoolExecutor(6) as ex:
        d = b''.join(ex.map(lambda a: rng(B + key, o + a, min(o + a + ch, o + nb) - 1), range(0, nb, ch)))
    return np.frombuffer(d, '>f4').reshape(h['NAXIS2'], h['NAXIS1']).astype('<f4'), h, H[0][0]


def target(f):
    w = WCS(naxis=2)
    w.wcs.ctype = ['RA---TAN', 'DEC--TAN']
    w.wcs.crval = C[f]
    w.wcs.crpix = [(N + 1) / 2] * 2
    w.wcs.cdelt = [-SC / 3600, SC / 3600]
    return w


def one(p, out):
    t0 = time.time()
    dst = os.path.join(out, p['product'][:-9])
    if os.path.exists(dst + '.json'):
        return
    a, h, h0 = sci(p['s3_key'])
    sha = hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
    if p.get('sci_sha256_float32le'):
        assert sha == p['sci_sha256_float32le'], p['product']
    short = 'f444w' not in p['product']
    w = target(p['field'])
    y, x = np.mgrid[:N, :N]
    wi = WCS(h)
    px, py = wi.world_to_pixel_values(*w.pixel_to_world_values(x.ravel(), y.ravel()))
    # module: the mosaic is two squares side by side along x, the gap is the widest empty run of columns near the middle
    ok = (a != 0) & np.isfinite(a)
    col = ok[::8].sum(0)
    nx = len(col)
    e = np.nonzero(col[nx // 3:2 * nx // 3] == 0)[0] + nx // 3
    gap = (int(e.min()), int(e.max())) if len(e) else (nx // 2, nx // 2)
    mod = np.where(px < sum(gap) / 2, 1, 2).reshape(N, N).astype('i1')      # 1 = low x half of the mosaic
    if short:
        b = 4
        ny, nx = (s // b * b for s in a.shape)
        v = np.where(ok, a, np.nan)[:ny, :nx].reshape(ny // b, b, nx // b, b).transpose(0, 2, 1, 3).reshape(ny // b, nx // b, b * b)
        g = np.isfinite(v).sum(2)
        m = np.nansum(v, 2) / np.maximum(g, 1)
        bad = g < b * b * .7
        px, py = (px - (b - 1) / 2) / b, (py - (b - 1) / 2) / b
        m = np.where(bad, 0, m)
    else:
        bad = ~ok
        m = np.where(bad, 0, a)
    im = map_coordinates(m, [py, px], order=1, cval=np.nan).reshape(N, N)
    q = map_coordinates(bad.astype('f4'), [py, px], order=1, cval=1).reshape(N, N)
    im[q > .05] = np.nan
    np.save(dst + '.npy', im.astype('f4'))
    if not short:
        np.save(dst + '_mod.npy', mod)
    keep = {k: h.get(k) for k in ('PA_V3', 'PA_APER', 'ROLL_REF', 'RA_V1', 'DEC_V1', 'PC1_1', 'PC1_2', 'PC2_1', 'PC2_2', 'CDELT1', 'CRVAL1', 'CRVAL2', 'CRPIX1', 'CRPIX2', 'BUNIT', 'MJD-AVG', 'V3I_YANG', 'VPARITY', 'S_REGION')}
    keep.update({k: h0.get(k) for k in ('DATE-BEG', 'EXPSTART', 'EFFEXPTM', 'CRDS_CTX', 'CAL_VER', 'MODULE', 'APERNAME', 'TARGPROP', 'DETECTOR', 'CHANNEL')})
    json.dump(dict(p, sci_sha256_float32le=sha, sci_shape=list(a.shape), gap=gap, hdr=keep), open(dst + '.json', 'w'), default=str)
    print(p['field'], p['product'][8:12], 'short' if short else 'long', a.shape, gap, round(time.time() - t0), flush=True)


if __name__ == '__main__':
    P = json.load(open(sys.argv[1]))
    for b in ('f200w', 'f444w'):
        n = f'jw08527-o031_t010_nircam_clear-{b}_i2d.fits'
        P.append(dict(field='maki', product=n, s3_key='jwst/public/jw08527/L3/t/o031/' + n))
    P = [p for p in P if p['product'][8:12] != 'o027']
    P.sort(key=lambda p: (['luna', 'maki', 'greebo'].index(p['field']), p['product'][8:12] != 'o031', p['product']))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda p: one(p, sys.argv[2]), P))
    print('DONE', flush=True)
