"""Online helper for the frozen test: python prospective/build_epoch.py o044 OUT.npz
Reads the two level 3 mosaics of one Luna epoch from the public STScI bucket, checks what they are, and puts them on the frozen grid of spec.json.
Needs astropy and requests. Not part of the offline replay. A missing, ambiguous or unexpected product writes OUT.unavailable.json and no map (exit code 3).
test_build_epoch.py exercises it offline on synthetic mosaics."""
import hashlib
import json
import os
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import requests
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from scipy.ndimage import map_coordinates
# the only silenced messages: astropy rewriting redundant date and observatory cards of JWST headers. They do not touch the sky coordinates
warnings.filterwarnings('ignore', message=r"'(datfix|obsfix)' made the change", category=FITSFixedWarning)
HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, 'spec.json'), 'rb') as _f:
    _raw = _f.read()
SPEC, SPEC_SHA = json.loads(_raw), hashlib.sha256(_raw).hexdigest()
G = SPEC['grid']
B = 'https://stpubdata.s3.us-east-1.amazonaws.com/'
S = requests.Session()
S.mount('https://', requests.adapters.HTTPAdapter(pool_maxsize=16))
SC, N = G['pixel_arcsec'], G['size']
PIXEL = dict(f444w=(.0620, .0640), f070w=(.0305, .0320))       # native mosaic pixel in arcsec


class Unavailable(Exception):
    pass


def rng(u, a, b):
    for k in range(6):
        try:
            r = S.get(u, headers={'Range': f'bytes={a}-{b}'}, timeout=(10, 60))
            if r.status_code == 206 and len(r.content) == b - a + 1:
                return r.content
        except requests.RequestException:
            pass
        time.sleep(1)
    raise Unavailable(f'{u}: bytes {a} to {b} could not be read')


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


def check(h0, h, obs, band):
    """Primary and SCI header against the frozen spec. Returns every disagreement."""
    want = next(e for e in SPEC['epochs'] if e['obs'] == obs)
    s = lambda q, k: str(q.get(k, '')).strip().upper()
    ra, de = G['centre_ra_dec']
    why = []

    def need(ok, msg):
        if not ok:
            why.append(f'{obs} {band}: {msg}')
    need(s(h0, 'TELESCOP') in ('JWST', '') and s(h0, 'INSTRUME') == 'NIRCAM', 'instrument')
    need(s(h0, 'PROGRAM') == SPEC['programme_id'] and s(h0, 'OBSERVTN') == obs[1:] and s(h0, 'VISIT') == '001', 'programme, observation or visit')
    need(s(h0, 'TARGPROP') == SPEC['target'], 'target name')
    need(s(h0, 'FILTER') == band.upper() and s(h0, 'PUPIL') == 'CLEAR', 'filter or pupil')
    need(s(h0, 'FILENAME').lower() == f'jw08527-{obs}_t002_nircam_clear-{band}_i2d.fits', 'file name in header')
    need(bool(s(h0, 'CAL_VER')) and bool(s(h0, 'CRDS_CTX')), 'calibration identity')
    try:
        need(abs(float(h0['EXPSTART']) - want['observed_mjd']) <= SPEC['time_tolerance_d'], 'observation time')
    except (KeyError, TypeError, ValueError):
        need(False, 'observation time')
    need(h.get('BITPIX') == -32 and h.get('NAXIS') == 2 and h.get('BSCALE', 1) == 1 and h.get('BZERO', 0) == 0, 'data type, dimensions or scaling')
    need(str(h.get('BUNIT', '')).strip() == SPEC['unit'], 'unit')
    need(s(h, 'CTYPE1') == 'RA---TAN' and s(h, 'CTYPE2') == 'DEC--TAN' and s(h, 'CUNIT1') == s(h, 'CUNIT2') == 'DEG' and s(h, 'RADESYS') == 'ICRS', 'projection or frame')
    if why:
        return why
    w = WCS(h)
    lo, hi = PIXEL[band]
    x, y = (float(v) for v in w.world_to_pixel_values(ra, de))
    need(all(lo < abs(v) * 3600 < hi for v in (h['CDELT1'], h['CDELT2'])) and abs(abs(np.linalg.det(w.wcs.get_pc())) - 1) < 1e-3, 'pixel scale')
    need(0 < x < h['NAXIS1'] - 1 and 0 < y < h['NAXIS2'] - 1, 'grid centre lies outside the mosaic')
    return why


def sci(key, o, h):
    nb = h['NAXIS1'] * h['NAXIS2'] * 4
    ch = 8 << 20
    with ThreadPoolExecutor(6) as ex:
        d = b''.join(ex.map(lambda a: rng(B + key, o + a, min(o + a + ch, o + nb) - 1), range(0, nb, ch)))
    return np.frombuffer(d, '>f4').reshape(h['NAXIS2'], h['NAXIS1']).astype('<f4')


def find(obs, band):
    r = S.get(B, params={'list-type': 2, 'prefix': f'jwst/public/jw08527/L3/t/{obs}/'}, timeout=60)
    if r.status_code != 200 or '<IsTruncated>true' in r.text:
        raise Unavailable(f'{obs} {band}: listing failed or incomplete')
    k = [q.split('</Key>')[0] for q in r.text.split('<Key>')[1:]]
    k = [q for q in k if q.endswith(f'/jw08527-{obs}_t002_nircam_clear-{band}_i2d.fits')]
    if len(k) != 1:
        raise Unavailable(f'{obs} {band}: {len(k)} public mosaics found')
    return k[0]


def grid(a, h, band):
    w = WCS(naxis=2)
    w.wcs.ctype = ['RA---TAN', 'DEC--TAN']
    w.wcs.crval = G['centre_ra_dec']
    w.wcs.crpix = [(N + 1) / 2] * 2
    w.wcs.cdelt = [-SC / 3600, SC / 3600]
    y, x = np.mgrid[:N, :N]
    px, py = WCS(h).world_to_pixel_values(*w.pixel_to_world_values(x.ravel(), y.ravel()))
    ok = (a != 0) & np.isfinite(a)
    if band == 'f070w':
        b = 4
        ny, nx = (s // b * b for s in a.shape)
        v = np.where(ok, a, np.nan)[:ny, :nx].reshape(ny // b, b, nx // b, b).transpose(0, 2, 1, 3).reshape(ny // b, nx // b, b * b)
        g = np.isfinite(v).sum(2)
        bad = g < 12
        m = np.where(bad, 0, np.nansum(v, 2) / np.maximum(g, 1))
        px, py = (px - (b - 1) / 2) / b, (py - (b - 1) / 2) / b
    else:
        bad, m = ~ok, np.where(ok, a, 0)
    im = map_coordinates(m, [py, px], order=1, cval=np.nan).reshape(N, N)
    im[map_coordinates(bad.astype('f4'), [py, px], order=1, cval=1).reshape(N, N) > G['max_bad_weight']] = np.nan
    if not np.isfinite(im).any():
        raise Unavailable(f'{band}: no valid pixel on the frozen grid')
    im -= np.nanmedian(im)
    st, lim = G['storage_step'], G['storage_limit']
    return np.clip(np.round(im / st) * st, -lim, lim).astype('<f4')      # same storage step and limit as the training cubes


def build(obs):
    """All checks on both filters come before any pixel is read."""
    if obs not in [e['obs'] for e in SPEC['epochs']]:
        raise Unavailable(f'{obs} is not in the frozen list')
    H, why = {}, []
    for band in ('f444w', 'f070w'):
        key = find(obs, band)
        q = headers(B + key)
        H[band] = (key, q[0][0], *q[-1])
        why += check(q[0][0], q[-1][0], obs, band)
    if not why and abs(H['f444w'][1]['EXPSTART'] - H['f070w'][1]['EXPSTART']) > SPEC['band_time_tolerance_d']:
        why.append(f'{obs}: the two filters do not share one observation time')
    if why:
        raise Unavailable('; '.join(why))
    out = dict(obs=obs, spec_sha256=SPEC_SHA, grid_centre=np.array(G['centre_ra_dec']), grid_pixel_arcsec=SC)
    for band, (key, h0, h, o) in H.items():
        a = sci(key, o, h)
        m = grid(a, h, band)
        out.update({band: m, 'mjd_' + band: float(h0['EXPSTART']), 'key_' + band: key, 'bunit_' + band: str(h['BUNIT']).strip(), 'sci_sha256_' + band: hashlib.sha256(a.tobytes()).hexdigest(),
                    'map_sha256_' + band: hashlib.sha256(m.tobytes()).hexdigest(), 'header_' + band: h0.tostring(sep='\n') + '\n' + h.tostring(sep='\n')})
    return out


def main(obs, path):
    try:
        e = build(obs)
    except Unavailable as ex:
        with open(path + '.unavailable.json', 'w', encoding='utf-8', newline='\n') as f:
            json.dump(dict(obs=obs, status='unavailable', reason=str(ex), spec_sha256=SPEC_SHA), f, indent=1)
        print('unavailable:', ex)
        return 3
    np.savez_compressed(path, **e)
    print(obs, 'mjd', e['mjd_f444w'], e['mjd_f070w'], 'finite', float(np.isfinite(e['f444w'] + e['f070w']).mean()))
    return 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:3]))
