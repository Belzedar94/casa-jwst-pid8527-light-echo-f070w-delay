"""Offline test of build_epoch.py on synthetic mosaics served from memory (needs astropy and requests, opens no connection).
python -B prospective/test_build_epoch.py     exit code 0 if every case behaves as written"""
import os
import sys
import tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_epoch as be
import evaluate as ev
from astropy.io import fits

T0 = {e['obs']: e['observed_mjd'] for e in be.SPEC['epochs']}
RA, DE = be.G['centre_ra_dec']


def sky(xi, eta):
    """Smooth test scene in arcsec from the grid centre, plus a pedestal."""
    return .3 * np.sin(xi / 4) * np.cos(eta / 5) + .5


def mosaic(obs, band, hole=None):
    n, p = (1000, .0629) if band == 'f444w' else (2000, .03123)
    th = np.radians(20)
    y, x = np.mgrid[:n, :n]
    u, v = (x - (n - 1) / 2) * p, (y - (n - 1) / 2) * p
    pc = np.array([[-np.cos(th), np.sin(th)], [np.sin(th), np.cos(th)]])
    a = sky(pc[0, 0] * u + pc[0, 1] * v, pc[1, 0] * u + pc[1, 1] * v).astype('>f4')
    if hole is not None:
        a[hole] = 0
    h0 = fits.Header(dict(SIMPLE=True, BITPIX=8, NAXIS=0, TELESCOP='JWST', INSTRUME='NIRCAM', PROGRAM='08527', OBSERVTN=obs[1:], VISIT='001', TARGPROP='LUNA-REPEATED', FILTER=band.upper(), PUPIL='CLEAR',
                          FILENAME=f'jw08527-{obs}_t002_nircam_clear-{band}_i2d.fits', CAL_VER='3.0.0', CRDS_CTX='jwst_1584.pmap', EXPSTART=T0.get(obs, 0.)))
    h = fits.Header()
    for k, w in dict(XTENSION='IMAGE', BITPIX=-32, NAXIS=2, NAXIS1=n, NAXIS2=n, PCOUNT=0, GCOUNT=1, EXTNAME='SCI', BUNIT='MJy/sr', RADESYS='ICRS', WCSAXES=2, CTYPE1='RA---TAN', CTYPE2='DEC--TAN', CUNIT1='deg', CUNIT2='deg',
                     CRVAL1=RA, CRVAL2=DE, CRPIX1=(n + 1) / 2, CRPIX2=(n + 1) / 2, CDELT1=p / 3600, CDELT2=p / 3600, PC1_1=pc[0, 0], PC1_2=pc[0, 1], PC2_1=pc[1, 0], PC2_2=pc[1, 1]).items():
        h[k] = w
    return h0, h, a


class Reply:
    def __init__(self, code, content=b'', text=''):
        self.status_code, self.content, self.text = code, content, text


class Server:
    """Stands in for the requests session: one bucket listing and byte ranges."""
    def __init__(self, files):
        self.f = files

    def get(self, u, headers=None, params=None, timeout=None):
        if params:
            return Reply(200, text=''.join(f'<Key>{k}</Key>' for k in self.f))
        a, b = (int(v) for v in headers['Range'][6:].split('-'))
        return Reply(206, self.f[u[len(be.B):]][a:b + 1])


def serve(obs='o044', change=None, drop=None, hole=None):
    f = {}
    for band in ('f444w', 'f070w'):
        if band == drop:
            continue
        h0, h, a = mosaic(obs, band, hole if band == 'f070w' else None)
        if change and change[0] == band:
            (h0 if change[1] == 0 else h)[change[2]] = change[3]
        d = a.tobytes()
        raw = h0.tostring().encode() + h.tostring().encode() + d
        f[f'jwst/public/jw08527/L3/t/{obs}/jw08527-{obs}_t002_nircam_clear-{band}_i2d.fits'] = raw + b'\0' * 28800
    be.S = Server(f)


out = []


def rejected(name, text, obs='o044', **kw):
    serve(obs, **kw)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'e.npz')
        rc = be.main(obs, p)
        why = open(p + '.unavailable.json').read() if os.path.exists(p + '.unavailable.json') else ''
        out.append((name, rc == 3 and text in why and not os.path.exists(p)))


serve()
e = be.build('o044')
y, x = np.mgrid[:be.N, :be.N]
truth = sky(-(x - (be.N - 1) / 2) * be.SC, (y - (be.N - 1) / 2) * be.SC)
for b in ev.BANDS:
    g = np.isfinite(e[b])
    r = (e[b] - truth)[g]
    out.append((f'{b}: scene recovered on the frozen grid, largest error {np.abs(r - np.median(r)).max():.5f} MJy/sr', g.sum() > 1.5e5 and np.abs(r - np.median(r)).max() < .002))
out.append(('evaluate.py accepts the identity of the built file', ev.problems(e, ev.SPEC['epochs'][0]) == []))
for k, want in ((4, True), (5, False)):       # 12 of 16 valid is kept, 11 of 16 is not
    n = 1000
    m = np.zeros((2000, 2000), bool)
    m[n:n + 4, n:n + 4].flat[:k] = True
    serve(hole=m)
    c = be.build('o044')['f070w']
    out.append((f'F070W block with {16 - k} of 16 valid samples ' + ('kept' if want else 'dropped'), bool(np.isfinite(c).sum() == np.isfinite(e['f070w']).sum()) == want))
rejected('F070W time stamp one day late', 'o044 f070w: observation time', change=('f070w', 0, 'EXPSTART', T0['o044'] + 1))
rejected('F444W time stamp eight days early', 'o044 f444w: observation time', change=('f444w', 0, 'EXPSTART', T0['o044'] - 8))
rejected('time stamps 0.03 d apart', 'do not share one observation time', change=('f070w', 0, 'EXPSTART', T0['o044'] + .03))
rejected('other programme', 'programme, observation or visit', change=('f444w', 0, 'PROGRAM', '05451'))
rejected('other observation', 'programme, observation or visit', change=('f444w', 0, 'OBSERVTN', '043'))
rejected('other visit', 'programme, observation or visit', change=('f070w', 0, 'VISIT', '002'))
rejected('other target', 'target name', change=('f444w', 0, 'TARGPROP', 'GREEBO'))
rejected('other filter', 'filter or pupil', change=('f070w', 0, 'FILTER', 'F090W'))
rejected('other unit', 'unit', change=('f070w', 1, 'BUNIT', 'Jy/pixel'))
rejected('double precision data', 'data type', change=('f444w', 1, 'BITPIX', -64))
rejected('scaled data', 'data type', change=('f444w', 1, 'BSCALE', 2.))
rejected('other projection', 'projection or frame', change=('f444w', 1, 'CTYPE1', 'RA---SIN'))
rejected('pixel size doubled', 'pixel scale', change=('f070w', 1, 'CDELT1', 2 * .03123 / 3600))
rejected('mosaic of another place', 'grid centre lies outside', change=('f444w', 1, 'CRVAL2', DE + .1))
rejected('one filter not public', '0 public mosaics found', drop='f070w')
rejected('epoch outside the frozen list', 'not in the frozen list', obs='o043')
for n, k in out:
    print('ok  ' if k else 'MISS', n)
print(f'{sum(k for _, k in out)}/{len(out)} cases behave as written')
sys.exit(0 if all(k for _, k in out) else 1)
