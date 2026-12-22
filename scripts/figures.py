"""Figures from raw_inputs and outputs/results.json."""
import os
for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_v] = '1'
import json
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import MID, ROOT, load, recentre

FIG = os.environ.get('F64_FIG') or os.path.join(ROOT, 'figures')
BLUE, ORANGE, GREY, GREEN = '#2a78d6', '#d9591c', '#77756f', '#1a7f5a'
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.unicode_minus': False, 'figure.facecolor': 'white'})


def save(f, n):
    f.savefig(os.path.join(FIG, n), dpi=300, metadata={'Software': None})
    plt.close(f)


def main():
    os.makedirs(FIG, exist_ok=True)
    R = json.load(open(os.path.join(ROOT, 'outputs', 'results.json'), encoding='utf-8'))
    L = R['fields']['luna']
    # 1 movie strip
    C, _, obs = load('luna', 'f444w')
    C = recentre(C)
    t = np.array(L['t_days'])
    n = C.shape[1]
    f, ax = plt.subplots(2, 3, figsize=(10, 7.1), layout='constrained')
    pick = [0, 6, 11]
    for a, i in zip(ax[0], pick):
        a.imshow(C[i], origin='lower', cmap='gray', vmin=-.05, vmax=.45, interpolation='nearest')
        a.set_title(f'F444W, day {t[i]:.0f}')
    z = np.s_[n // 2 - 330:n // 2 - 90, n // 2 + 90:n // 2 + 330]
    ax[0][0].add_patch(plt.Rectangle((z[1].start, z[0].start), 240, 240, fill=False, ec=ORANGE, lw=1.6))
    for a, i in zip(ax[1], (3, 4, 5)):
        a.imshow(C[i][z], origin='lower', cmap='gray', vmin=-.05, vmax=.55, interpolation='nearest')
        a.set_title(f'30 arcsec box, day {t[i]:.0f}')
    for a in ax.flat:
        a.set_xticks([])
        a.set_yticks([])
    ax[0][0].plot([n / 2 - 80, n / 2 + 80], [45, 45], color='white', lw=2)
    ax[0][0].text(n / 2, 58, '20 arcsec', color='white', ha='center', va='bottom', fontsize=9)
    f.suptitle('Light echo of the Cassiopeia A supernova sweeping interstellar dust (JWST PID 8527, Luna field, north up, east left)', fontsize=10.5)
    save(f, 'fig1_echo_movie.png')
    # 2 kernels
    f, ax = plt.subplots(1, 2, figsize=(10, 4.3), layout='constrained')
    a = ax[0]
    k, e, s = (np.array(v) * 1e3 for v in (L['kernel'], L['kernel_err'], L['null']['sd']))
    a.fill_between(np.repeat(np.r_[MID - 7.5, MID[-1] + 7.5], 2)[1:-1], np.repeat(-s, 2), np.repeat(s, 2), color='#dddbd4', lw=0, label='1 sigma of 60 sky shifts')
    a.errorbar(MID, k, e, fmt='o', color=ORANGE, ms=5, capsize=2, label='Luna, F070W')
    a.axvline(0, color=GREY, lw=.8)
    a.axhline(0, color=GREY, lw=.8)
    a.set_title('Red light trails the dust echo for weeks')
    a.legend(frameon=False, fontsize=9, loc='upper right')
    a.set_ylabel('response to F444W dust echo (x 0.001)')
    a = ax[1]
    for (nm, c, o) in (('greebo', BLUE, -1.2), ('maki', GREEN, 1.2)):
        F = R['fields'][nm]
        a.errorbar(MID + o, np.array(F['kernel']) * 1e3, np.array(F['kernel_err']) * 1e3, fmt='o', color=c, ms=5, capsize=2, label=f'{nm.capitalize()}, F200W (drawn {abs(o)} d {"left" if o < 0 else "right"} of bin centre)')
    a.plot([0, 0], [-45, 100], color=GREY, lw=.8)
    a.axhline(0, color=GREY, lw=.8)
    a.set_title('Comparison: 2 micron echo peaks at zero lag')
    a.legend(frameon=False, fontsize=8.5, loc='upper left')
    a.set_ylim(-45, 125)
    for a in ax:
        a.set_xlabel('days after the F444W dust echo at the same sky position')
        a.set_xlim(-80, 110)
    save(f, 'fig2_response.png')
    # 3 templates
    f, ax = plt.subplots(1, 2, figsize=(10, 4.5), layout='constrained', sharey=True)
    T = R['templates']
    for a, S in zip(ax, ((('SN2011fe', GREY, ':'), ('SN1993J', BLUE, '-'), ('SN2008ax', GREEN, '--')), (('SN1999em', BLUE, '-'), ('SN2005cs', GREEN, '--'), ('no lag', GREY, ':')))):
        for nm, c, ls in S:
            q = T[nm]
            lab = 'no lag' if nm == 'no lag' else f"{nm[:2]} {nm[2:]} ({q['type']})"
            a.stairs(np.array(q['bins']) * 1e3, np.arange(len(q['bins']) + 1) * 15 - 75, color=c, ls=ls, lw=1.8, label=f"{lab}, chi2 {q['chi2']:.1f} / {q['dof']}")
        a.errorbar(MID, k, e, fmt='o', color=ORANGE, ms=5, capsize=2, label='Cas A echo, F070W')
        a.axhline(0, color=GREY, lw=.8)
        a.set_ylim(-4, 19)
        a.legend(frameon=False, fontsize=8.5, loc='upper left')
        a.set_xlabel('days after the F444W dust echo')
    ax[0].set_ylabel('response of F070W (x 0.001)')
    ax[0].set_title('Not separated by these data')
    ax[1].set_title('Disfavoured: two tested plateau curves, no lag')
    save(f, 'fig3_lightcurves.png')
    # 4 robustness
    V = R['luna_variants']
    nm = ['adopted'] + list(V)
    f, ax = plt.subplots(1, 2, figsize=(10, 4.3), layout='constrained', sharey=True)
    for a, u, ue, lab in ((ax[0], 'sum_0_60', 'sum_0_60_err', 'summed response, bins 0 to 60 d (x 0.001)'), (ax[1], 'mean_lag_days', 'mean_lag_err', 'centroid (days), integration window 0 to 90 d')):
        v = [L[u]] + [V[k][u] for k in V]
        e = [L[ue]] + [V[k][ue] for k in V]
        if u == 'sum_0_60':
            v, e = [q * 1e3 for q in v], [q * 1e3 for q in e]
        a.axvspan(v[0] - e[0], v[0] + e[0], color='#f3dccf', lw=0)
        a.errorbar(v[1:], range(1, len(v)), xerr=e[1:], fmt='o', color=BLUE, ms=5, capsize=2)
        a.errorbar(v[:1], [0], xerr=e[:1], fmt='o', color=ORANGE, ms=6, capsize=2)
        a.set_xlabel(lab)
        a.set_xlim(0, None)
    ax[0].set_yticks(range(len(nm)), nm)
    ax[0].invert_yaxis()
    ax[0].set_title('Similar strength in every split')
    ax[1].set_title('Similar centroid in every split')
    save(f, 'fig4_robustness.png')

    # 5 calibration, translation curve, modules
    f, ax = plt.subplots(1, 3, figsize=(13, 4.4), layout='constrained')
    C = R['delay_calibration']
    a = ax[0]
    a.plot(np.array(C['null_response_values']) * 1e3, np.array(C['null_values']) * 1e3, 'o', color=BLUE, ms=5, alpha=.7, mew=0, label=f"prompt light simulations ({C['runs']})")
    a.errorbar([L['sum_0_60'] * 1e3], [C['observed'] * 1e3], xerr=[L['sum_0_60_err'] * 1e3], yerr=[C['largest_block_err'] * 1e3], fmt='o', color=ORANGE, ms=7, capsize=2, label='observed, Luna F070W')
    a.axhline(0, color=GREY, lw=.8)
    a.set_xlim(22, 36)
    a.set_ylim(-5, 19)
    a.set_xlabel('summed response, 0 to 60 d (x 0.001)')
    a.set_ylabel('delay statistic, epochs 3 to 35 d apart (x 0.001)')
    a.set_title('Response strength is not evidence of delay')
    a.legend(frameon=False, fontsize=9, loc='upper left', bbox_to_anchor=(0, .5))
    a = ax[1]
    for nm, c, ls in (('along', ORANGE, '-'), ('across', BLUE, '--')):
        q = R['translation']['luna'][nm]
        a.plot(q['shift_mas'], np.array(q['antisymmetry']) * 1e3, ls, color=c, lw=1.8, label=f'{nm} the echo motion')
    z = R['translation']['luna']['along']['zero_crossing_mas']
    a.axhline(0, color=GREY, lw=.8)
    a.axvline(0, color=GREY, lw=.8)
    a.plot([z], [0], 'o', color=ORANGE, ms=6)
    a.annotate(f'zero at {z:.0f} mas', (z, 0), (z - 60, 5.2), ha='center', arrowprops=dict(arrowstyle='-', color=GREY, lw=.8), fontsize=9)
    a.set_ylim(-5, 19)
    a.set_xlabel('imposed shift of the F070W maps (mas)')
    a.set_title('Shift needed to cancel the delay')
    a.legend(frameon=False, fontsize=9, loc='upper right')
    a = ax[2]
    M = R['module_test']
    N = (('centre', 'Common footprint\n(module B)', ORANGE), ('outer', 'All sky outside,\nboth modules pooled', GREY), ('module B edges', 'Outside:\nmodule B edges', BLUE), ('module A', 'Outside:\nmodule A', GREEN))
    for i, (k, lab, c) in enumerate(N):
        a.errorbar([M[k]['antisymmetry'] * 1e3], [i], xerr=[M[k]['err'] * 1e3], fmt='o', color=c, ms=6, capsize=3)
        a.text((M[k]['antisymmetry'] + M[k]['err']) * 1e3 + (.4 if k != 'centre' else -2.3), i, f"ratio {M[k]['z']:.1f}", ha='left' if k != 'centre' else 'right', va='center', fontsize=9, color=c)
    a.axvline(0, color=GREY, lw=.8)
    a.set_yticks(range(4), [q[1] for q in N], fontsize=9)
    a.set_ylim(3.5, -.6)
    a.set_xlim(-2, 15)
    a.set_xlabel('delay statistic (x 0.001)\nratio = value / local bootstrap error, not a significance')
    a.set_title('No detection in module A')
    save(f, 'fig5_calibration.png')


if __name__ == '__main__':
    main()
