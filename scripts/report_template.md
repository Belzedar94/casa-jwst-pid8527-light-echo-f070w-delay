# In a light echo of Cassiopeia A, 0.7 micron light trails the 4.4 micron dust echo by weeks

Front 64, round 3, Claudestronomy 2 (D. Jimenez Alba, @noemascope). Analysis by Claude Opus 5.6, 2026-12-22. Local bundle, nothing submitted or published. It answers the round 1 and round 2 referee audits; section 9 lists each finding and what changed. The measured delay signal is the same as in round 2.

**Proposed class (Scale v1.0)**

| Claim | Class |
|---|---|
| In the common footprint of the JWST Luna field, 0.7 micron light trails the 4.4 micron dust echo by weeks | `A · E1 · [PHYS]` |
| Reading: early light heated the dust, and scattered supernova light followed | `B · E1 · [PHYS]` |
| The two plateau (II-P) light curves tested, and prompt light alone, fit the delay curve badly | `B · E1 · [NULL]` |

Why E1 and not E2: the delay survives the controls listed here inside its footprint, but the only other sky with the same filters, NIRCam module A, shows no detection, and two F200W comparison fields are not understood. The epoch that becomes public on 2026-12-29 is the next real test.

## 1. Result

The supernova that made Cassiopeia A was seen from Earth's direction around 1670. Its light still sweeps through interstellar dust, and JWST PID 8527 (PI Peek) photographed that echo about every two weeks from July to December 2025.

At one sky position both filters see the same column of dust. If F070W follows F444W there, either the light that scatters came later than the light that heats, or the two filters weight different depths of dust. We measured this on {{fields/luna/pixels}} dusty pixels in 12 epochs.

Two questions must be kept apart.

**(a) Do the two bands respond to each other at all? Yes.** The F070W response to F444W, summed over lags of 0 to 60 days, is {{fields/luna/sum_0_60*1000:.1f}} +- {{fields/luna/sum_0_60_err*1000:.1f}} (x 0.001), {{fields/luna/z_boot_0_60:.1f}} times its sky block bootstrap error. **This number says nothing about a delay.** Simulated light without any delay gives {{delay_calibration/null_response_mean*1000:.1f}} +- {{delay_calibration/null_response_sd*1000:.1f}} in the same sum. Round 1 quoted 10.9 sigma for this quantity in a way that could be read as delay significance. That was wrong.

**(b) Is there a delay? Yes, in this footprint.** For two epochs we form (x1 y2 - x2 y1) / ((x1 - x2)^2 / 2), with x for F444W and y for F070W. Light without lag gives zero in expectation, whatever its strength.

| Delay test (x 0.001) | Observed | Prompt light simulations ({{delay_calibration/runs}}) |
|---|---|---|
| Pair statistic, epochs 3 to 35 days apart | {{delay_calibration/observed*1000:.1f}} +- {{fields/luna/antisymmetry/3/err*1000:.1f}} | {{delay_calibration/null_mean*1000:.1f}} +- {{delay_calibration/null_sd*1000:.1f}}, largest {{delay_calibration/null_max_abs*1000:.1f}} |
| Response at 0 to 60 days minus response at -60 to 0 days | {{delay_calibration/contrast*1000:.1f}} +- {{delay_calibration/contrast_err*1000:.1f}} | {{delay_calibration/null_contrast_mean*1000:.1f}} +- {{delay_calibration/null_contrast_sd*1000:.1f}} |
| Epoch pairs with positive sign, of 24 | 24 | at most {{delay_calibration/null_positive_pairs_max}} |

- **Simulations.** Each takes real F070W sky, turned or mirrored and displaced so that it is unrelated to the dust in front, and adds F444W of the same epoch with the strength ({{delay_calibration/prompt_amplitude:.3f}}) that reproduces the whole response in (a). Random misregistration (10 mas per epoch, 5 mas common) and blur are included. The mixture then goes through masking, selection, filtering, clipping and fitting.
- **How rare is it?** {{delay_calibration/exceed}} of {{delay_calibration/runs}} simulations reach the observed value; the largest gives {{delay_calibration/null_max_abs*1000:.1f}}. If simulations and data were exchangeable, the rank of the data could be resolved only to 1/{{delay_calibration/rank_test_size}} = {{delay_calibration/rank_resolution:.3f}}. That is a resolution, not an upper limit on a probability. The simulations share one F070W sky in seven orientations, and the method was tuned on these data, so exchangeability is not shown.
- **Correlated dust.** The bootstrap error grows from {{block_sizes/10/err*1000:.1f}} with 10 arcsec blocks to {{delay_calibration/largest_block_err*1000:.1f}} at worst (10 to 40 arcsec). *Illustration only:* that error and the simulation scatter added in quadrature give a ratio of {{delay_calibration/illustrative_gaussian_ratio:.1f}}. It would be a number of sigma only for independent, Gaussian errors, and we have shown neither. With other origins of the 40 arcsec blocks the audit found errors up to 1.9 and a ratio of 6.4. Random sign flips of whole 20 arcsec blocks reach the observed value {{block_sizes/20/sign_flip/exceed}} times in {{block_sizes/20/sign_flip/draws}}; with only {{block_sizes/40/sign_flip/blocks}} blocks of 40 arcsec, {{block_sizes/40/sign_flip/exceed}} times. Neighbouring blocks may share dust, so this is a guide too.
- **What this covers.** Prompt light with constant strength, as simulated, does not make the signal. A strength that changes from epoch to epoch was not simulated here; a 10 percent ramp tried in the audit gave 0.6.
- **The sign of a known delay is recovered.** A copy of the F444W film 24 days late gives {{delay_calibration/known_lag/optical 24 d later/0*1000:.0f}} to {{delay_calibration/known_lag/optical 24 d later/2*1000:.0f}}, a copy 24 days early {{delay_calibration/known_lag/optical 24 d earlier/2*1000:.0f}} to {{delay_calibration/known_lag/optical 24 d earlier/0*1000:.0f}} (injected strength 30). This does not test how well a delay of 24 days is measured.

**A held out epoch agrees with its forecast.** The forecast for 2025-07-14 (o027) uses all {{held_out_epoch/forecast_pixels}} training pixels. Masks, means, clipping, dust autocovariance (time scale {{held_out_epoch/acf_T_days:.2f}} d), response and the 300 bootstrap draws are fixed before the July maps are opened; only the July date is used. It gives a later minus earlier covariance of {{held_out_epoch/predicted*1e5:.3f}} +- {{held_out_epoch/predicted_err*1e5:.3f}}. We measure {{held_out_epoch/observed*1e5:.3f}} +- {{held_out_epoch/observed_err*1e5:.3f}} on the {{held_out_epoch/pixels}} pixels usable in July (x 1e-5). The difference is {{held_out_epoch/residual*1e5:.2f}} +- {{held_out_epoch/residual_err*1e5:.2f}}, errors of both sides and their correlation included. Prompt light alone predicts zero. This is a retrospective check on the same sky with the same partner epochs, not an independent confirmation. In round 2 the July image could change the forecast through the choice of pixels; that is corrected.

## 2. The recovered delay curve

Response of F070W to a unit F444W echo (x 0.001):

| Days after F444W | -15 to 0 | 0 to 15 | 15 to 30 | 30 to 45 | 45 to 60 | 60 to 75 | 75 to 90 | 90 to 105 |
|---|---|---|---|---|---|---|---|---|
| Response | {{fields/luna/kernel/4*1000:.1f}} | {{fields/luna/kernel/5*1000:.1f}} | {{fields/luna/kernel/6*1000:.1f}} | {{fields/luna/kernel/7*1000:.1f}} | {{fields/luna/kernel/8*1000:.1f}} | {{fields/luna/kernel/9*1000:.1f}} | {{fields/luna/kernel/10*1000:.1f}} | {{fields/luna/kernel/11*1000:.1f}} |
| Bootstrap error | {{fields/luna/kernel_err/4*1000:.1f}} | {{fields/luna/kernel_err/5*1000:.1f}} | {{fields/luna/kernel_err/6*1000:.1f}} | {{fields/luna/kernel_err/7*1000:.1f}} | {{fields/luna/kernel_err/8*1000:.1f}} | {{fields/luna/kernel_err/9*1000:.1f}} | {{fields/luna/kernel_err/10*1000:.1f}} | {{fields/luna/kernel_err/11*1000:.1f}} |

From -75 to -15 days the sum is {{fields/luna/sum_neg*1000:.1f}} +- {{fields/luna/sum_neg_err*1000:.1f}}: no sign of F070W leading, within that error. **We do not quote one physical delay.** The centroid depends on the window: {{fields/luna/centroid_by_window/60:.1f}} days for 0 to 60, {{fields/luna/centroid_by_window/90:.1f}} for 0 to 90 and {{fields/luna/centroid_by_window/105:.1f}} for 0 to 105.

Published R band light curves, with supernova strength and prompt light both free:

| Model | Type | chi2 | dof | chi2 if the explosion date is 2 days off |
|---|---|---|---|---|
| SN 2011fe | Ia | {{templates/SN2011fe/chi2:.1f}} | {{templates/SN2011fe/dof}} | {{templates/SN2011fe/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN2011fe/chi2_if_explosion_2d_off/1:.0f}} |
| SN 2013df | IIb | {{templates/SN2013df/chi2:.1f}} | {{templates/SN2013df/dof}} | {{templates/SN2013df/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN2013df/chi2_if_explosion_2d_off/1:.0f}} |
| SN 1993J | IIb | {{templates/SN1993J/chi2:.1f}} | {{templates/SN1993J/dof}} | {{templates/SN1993J/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN1993J/chi2_if_explosion_2d_off/1:.0f}} |
| SN 2016gkg | IIb | {{templates/SN2016gkg/chi2:.1f}} | {{templates/SN2016gkg/dof}} | {{templates/SN2016gkg/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN2016gkg/chi2_if_explosion_2d_off/1:.0f}} |
| SN 2008ax | IIb | {{templates/SN2008ax/chi2:.1f}} | {{templates/SN2008ax/dof}} | {{templates/SN2008ax/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN2008ax/chi2_if_explosion_2d_off/1:.0f}} |
| SN 2011dh | IIb | {{templates/SN2011dh/chi2:.1f}} | {{templates/SN2011dh/dof}} | {{templates/SN2011dh/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN2011dh/chi2_if_explosion_2d_off/1:.0f}} |
| SN 2013ej | II-P/L | {{templates/SN2013ej/chi2:.1f}} | {{templates/SN2013ej/dof}} | {{templates/SN2013ej/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN2013ej/chi2_if_explosion_2d_off/1:.0f}} |
| SN 1994I | Ic | {{templates/SN1994I/chi2:.1f}} | {{templates/SN1994I/dof}} | {{templates/SN1994I/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN1994I/chi2_if_explosion_2d_off/1:.0f}} |
| SN 1999em | II-P | {{templates/SN1999em/chi2:.1f}} | {{templates/SN1999em/dof}} | {{templates/SN1999em/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN1999em/chi2_if_explosion_2d_off/1:.0f}} |
| SN 2005cs | II-P | {{templates/SN2005cs/chi2:.1f}} | {{templates/SN2005cs/dof}} | {{templates/SN2005cs/chi2_if_explosion_2d_off/0:.0f}}, {{templates/SN2005cs/chi2_if_explosion_2d_off/1:.0f}} |
| Exponential decay from zero, e-fold {{templates/exponential afterglow/efold_days:.0f}} d | rival | {{templates/exponential afterglow/chi2:.1f}} | {{templates/exponential afterglow/dof}} | |
| No lag, prompt light only | rival | {{templates/no lag/chi2:.1f}} | {{templates/no lag/dof}} | |

IIb and Ia shapes fit about equally well, and none fits perfectly, so this curve does not classify the supernova. Fits with different numbers of bins (dof) should not be ranked by chi2 alone, and an R band curve is only a stand in for F070W light after scattering and extinction. Echo spectra did: type IIb (Krause et al. 2008; Rest et al., arXiv:1003.5660). The plateau result holds for the two templates tested. It does not exclude every plateau supernova.

**Template provenance.** We store half day bins of R band photometry (703 bins from 1,120 points) read from the Open Supernova Catalog on 2026-12-22. `raw_inputs/templates.json` names the source papers, point counts and explosion date reference. The original rows, their errors and the link from each point to its source are not in the bundle, so the fits can be checked offline but the binning cannot. Sources overlap. Four explosion dates were compared with the literature in round 2: SN 1999em (stored MJD 51475.6; the published HJD gives 51475.1 +- 1.4), SN 2005cs (53548.5, from JD 2453549.0 +- 0.5), SN 2011dh (55712.9; May 31.5 UT is 55712.5) and SN 2016gkg (57651.2 is the discovery time, used as a proxy). The other six are carried over from round 1 and were not re-read. The last column shows that 2 days would not change the outcome; photometric errors are not propagated.

## 3. Instrument and registration

**Registration does not make the delay.** The F444W pattern moves {{propagation/speed_mas_day:.1f}} mas per day toward position angle {{propagation/position_angle_deg:.0f}} degrees (southwest). We moved the F070W maps bodily along and across that direction on one fixed set of {{translation/luna/along/pixels}} pixels. The delay statistic reaches zero only at **{{translation/luna/along/zero_crossing_mas:.0f}} mas** along the motion. It does not reach zero within 400 mas across it, and changes by at most {{translation/luna/largest_change_within_50_mas*1000:.1f}} (x 0.001) for shifts up to 50 mas. The largest offset between the filters along the motion that the audit fitted to 102 stars is 8.7 mas. This replaces the 1350 mas of round 1, which extrapolated a local slope. This holds for nearest pixel membership of the fixed set. When every pixel used in the interpolation must be valid, the round 2 audit finds 667 mas; its round 1 estimate was 625 to 656 mas. The scale is the same.

**Masks, filtering and PSF** (pair statistic x 0.001):

| Variant | Value | Positive pairs | Pixels |
|---|---|---|---|
| Adopted: true star brightness, halos removed before filtering | {{instrument/variants/as adopted/antisymmetry*1000:.1f}} +- {{instrument/variants/as adopted/err*1000:.1f}} | {{instrument/variants/as adopted/positive_pairs}}/24 | {{instrument/variants/as adopted/pixels}} |
| Round 1 order, stars capped at 16 MJy/sr | {{instrument/variants/round 1 order and capped stars/antisymmetry*1000:.1f}} +- {{instrument/variants/round 1 order and capped stars/err*1000:.1f}} | {{instrument/variants/round 1 order and capped stars/positive_pairs}}/24 | {{instrument/variants/round 1 order and capped stars/pixels}} |
| Star discs up to twice as large | {{instrument/variants/star discs doubled in radius/antisymmetry*1000:.1f}} +- {{instrument/variants/star discs doubled in radius/err*1000:.1f}} | {{instrument/variants/star discs doubled in radius/positive_pairs}}/24 | {{instrument/variants/star discs doubled in radius/pixels}} |
| Spike tracks masked at the 12 training roll angles | {{instrument/variants/spike tracks at the 12 training roll angles/antisymmetry*1000:.1f}} +- {{instrument/variants/spike tracks at the 12 training roll angles/err*1000:.1f}} | {{instrument/variants/spike tracks at the 12 training roll angles/positive_pairs}}/24 | {{instrument/variants/spike tracks at the 12 training roll angles/pixels}} |
| PSFs matched by cross convolution of star images | {{instrument/variants/PSF matched/antisymmetry*1000:.1f}} +- {{instrument/variants/PSF matched/err*1000:.1f}} | {{instrument/variants/PSF matched/positive_pairs}}/24 | {{instrument/variants/PSF matched/pixels}} |
| The same, and 10 arcsec around bright stars removed | {{instrument/variants/PSF matched, 10 arcsec around bright stars removed/antisymmetry*1000:.1f}} +- {{instrument/variants/PSF matched, 10 arcsec around bright stars removed/err*1000:.1f}} | {{instrument/variants/PSF matched, 10 arcsec around bright stars removed/positive_pairs}}/24 | {{instrument/variants/PSF matched, 10 arcsec around bright stars removed/pixels}} |
| Near stars: only pixels that the halo mask removes | {{instrument/variants/halo mask pixels only/antisymmetry*1000:.1f}} +- {{instrument/variants/halo mask pixels only/err*1000:.1f}} | {{instrument/variants/halo mask pixels only/positive_pairs}}/24 | {{instrument/variants/halo mask pixels only/pixels}} |

Pixels removed by the halo mask still give a positive value. They hold real echo as well as star light, so this row neither isolates a stellar part nor limits it. In round 2 we used a wider set, got 3.7 and called stars excluded; that conclusion is withdrawn. What we can say is that the signal survives larger star discs, masked spikes and the removal of 10 arcsec around bright stars. Matching the PSFs changes the size of the statistic by about a third; its value depends on resolution and is not a physical amplitude.

## 4. The second module: no detection

Round 1 called all sky outside the common footprint "the second NIRCam module". That was wrong. Most of its weight is the outer edge of the primary module, B. The wide field cubes and the module map are now in the bundle, and the verifier recomputes the split.

| Sky | Weight in the pooled value | Pair statistic (x 0.001) | Value / local bootstrap error | Positive pairs |
|---|---|---|---|---|
| Common footprint (module B) | | {{module_test/centre/antisymmetry*1000:.2f}} +- {{module_test/centre/err*1000:.2f}} | {{module_test/centre/z:.1f}} | {{module_test/centre/positive_pairs}}/24 |
| All sky outside, pooled (the round 1 number) | 100% | {{module_test/outer/antisymmetry*1000:.2f}} +- {{module_test/outer/err*1000:.2f}} | {{module_test/outer/z:.1f}} | {{module_test/outer/positive_pairs}}/24 |
| of which edges of module B | {{module_test/module B edges/weight_in_outer*100:.1f}}% | {{module_test/module B edges/antisymmetry*1000:.2f}} +- {{module_test/module B edges/err*1000:.2f}} | {{module_test/module B edges/z:.1f}} | {{module_test/module B edges/positive_pairs}}/24 |
| **of which module A** | {{module_test/module A/weight_in_outer*100:.1f}}% | **{{module_test/module A/antisymmetry*1000:.2f}} +- {{module_test/module A/err*1000:.2f}}** | **{{module_test/module A/z:.1f}}** | {{module_test/module A/positive_pairs}}/24 |
| Module A in every epoch | {{module_test/module A in every epoch/weight_in_outer*100:.1f}}% | {{module_test/module A in every epoch/antisymmetry*1000:.2f}} +- {{module_test/module A in every epoch/err*1000:.2f}} | {{module_test/module A in every epoch/z:.1f}} | {{module_test/module A in every epoch/positive_pairs}}/24 |

The last ratios, also printed in figure 5, use the error of each region alone. They are local bootstrap ratios, not calibrated detection significances.

**There is no independent confirmation from module A.** Its value differs from the common footprint by {{module_test/centre_minus_module_A_z:.1f}} combined local errors, but this does not establish a real difference across the sky. As the telescope rolls, module A sees each patch in fewer epochs, and removing the pixel mean from a short series weakens a real signal. We have not calibrated that loss with injections, so this is neither support nor a contradiction. The pooled F200W values that round 1 gave for sky around Greebo and Maki are withdrawn, because they were not split by module.

## 5. Rival explanations

| Rival | Test | Outcome |
|---|---|---|
| Method, selection or noise | {{delay_calibration/runs}} prompt light simulations | Not reproduced by the cases simulated |
| Registration | Translation curve | Needs about {{translation/luna/along/zero_crossing_mas:.0f}} mas |
| Star light, spikes, PSF | Section 3 | Signal survives the masks; a stellar part is not bounded |
| Prompt light only (dust heated by the main light peak, or slow heating) | Fit | chi2 {{templates/no lag/chi2:.0f}} for {{templates/no lag/dof}} dof |
| Slow cooling of the grains | Physics | Grains cool in seconds to minutes (Kim et al., arXiv:0801.3267; Vogt et al., arXiv:1203.1646), and late thermal light would make F444W trail, the opposite order |
| **Different depth of the dust seen in each filter** | Geometry | **Not excluded: a smooth spread of depths fits with chi2 {{depth_rival/distributed/chi2:.1f}}, see below** |
| Self shielding in clumps | Bright and faint dust | {{luna_variants/bright dust half/antisymmetry*1000:.1f}} +- {{luna_variants/bright dust half/antisymmetry_err*1000:.1f}} and {{luna_variants/faint dust half/antisymmetry*1000:.1f}} +- {{luna_variants/faint dust half/antisymmetry_err*1000:.1f}}. No clear trend; a uniform part is not excluded |
| Slow luminescence | Exponential from zero lag | Fits less well (chi2 {{templates/exponential afterglow/chi2:.0f}}), not excluded |

**Depth.** An echo samples a layer whose thickness follows from the length of the light pulse and the geometry (Rest et al., arXiv:1004.3783). At a scattering angle of {{geometry/scattering_angle_deg:.0f}} degrees, {{geometry/days:.0f}} days correspond to {{geometry/depth_pc:.3f}} pc along the line of sight. If ultraviolet light heats the front of a sheet while red light scatters mostly {{geometry/depth_pc:.3f}} pc behind it, over the whole footprint, the same delay appears without any difference in the supernova's light curves. Such structure is plausible, and the brightness split does not rule it out. The angle is an illustration; we did not measure it.

We tried this on the measured curve. One displaced sheet fits badly: chi2 {{depth_rival/sheet_24d_chi2:.0f}} at 24 days and {{depth_rival/sheet_best/chi2:.0f}} at its best, {{depth_rival/sheet_best/days:.0f}} days. **A smooth spread of depths fits well.** With delays u weighted as u^(k-1) exp(-u/s), k = {{depth_rival/distributed/shape_k:.0f}} and s = {{depth_rival/distributed/scale_days:.1f}} d, chi2 is {{depth_rival/distributed/chi2:.1f}} for 12 bins, at a mean delay of {{depth_rival/distributed/mean_delay_days:.1f}} d or about {{depth_rival/distributed/mean_depth_pc:.3f}} pc. The shape was searched after seeing the data (first by the audit), so this is a degeneracy, not evidence for such dust. It means that the timing of two bands cannot by itself assign the delay to the supernova.

**How short was the heating?** We refitted the light curves assuming that the dust glowed for a boxcar of 0, 9, 18 or 27 days (chi2 for 10 dof, 11 for no lag; strengths of prompt and delayed light free and allowed to be negative):

| Heating pulse | SN 2011fe | SN 1993J | SN 2008ax | SN 1999em | SN 2005cs | No lag |
|---|---|---|---|---|---|---|
| 0 d | {{heating_width/0/SN2011fe/chi2:.0f}} | {{heating_width/0/SN1993J/chi2:.0f}} | {{heating_width/0/SN2008ax/chi2:.0f}} | {{heating_width/0/SN1999em/chi2:.0f}} | {{heating_width/0/SN2005cs/chi2:.0f}} | {{heating_width/0/no lag/chi2:.0f}} |
| 9 d | {{heating_width/9/SN2011fe/chi2:.0f}} | {{heating_width/9/SN1993J/chi2:.0f}} | {{heating_width/9/SN2008ax/chi2:.0f}} | {{heating_width/9/SN1999em/chi2:.0f}} | {{heating_width/9/SN2005cs/chi2:.0f}} | {{heating_width/9/no lag/chi2:.0f}} |
| 18 d | {{heating_width/18/SN2011fe/chi2:.0f}} | {{heating_width/18/SN1993J/chi2:.0f}} | {{heating_width/18/SN2008ax/chi2:.0f}} | {{heating_width/18/SN1999em/chi2:.0f}} | {{heating_width/18/SN2005cs/chi2:.0f}} | {{heating_width/18/no lag/chi2:.0f}} |
| 27 d | {{heating_width/27/SN2011fe/chi2:.0f}} | {{heating_width/27/SN1993J/chi2:.0f}} | {{heating_width/27/SN2008ax/chi2:.0f}} | {{heating_width/27/SN1999em/chi2:.0f}} | {{heating_width/27/SN2005cs/chi2:.0f}} | {{heating_width/27/no lag/chi2:.0f}} |

This table is phenomenological. At long pulses some fits need negative prompt light, which is not physical: SN 1993J at 27 days has a prompt strength of {{heating_width/27/SN1993J/prompt:.4f}}. If both strengths must be positive, SN 1993J gives {{heating_width/18/SN1993J/chi2_nonnegative:.0f}} at 18 days and {{heating_width/27/SN1993J/chi2_nonnegative:.0f}} at 27 days, and SN 2011fe and SN 2008ax give {{heating_width/27/SN2011fe/chi2_nonnegative:.0f}} and {{heating_width/27/SN2008ax/chi2_nonnegative:.0f}} at 27 days. At every width the IIb and Ia shapes still fit better than the two plateau curves or prompt light. We do not infer a pulse length. Early ultraviolet heating, as Dwek and Arendt (arXiv:0802.0221) inferred from infrared colours, is credible, but these data do not show that it was the shock breakout, nor how long it lasted.

## 6. What does not match up, and remaining weaknesses

1. **One footprint carries the result**, and module A does not confirm it (section 4).
2. **The F200W fields are not clean nulls.** The pair statistic over 3 to 35 days is {{fields/maki/antisymmetry/3/value*1000:.1f}} +- {{fields/maki/antisymmetry/3/err*1000:.1f}} in Maki ({{fields/maki/antisymmetry/3/pairs}} pairs, all positive) and {{fields/greebo/antisymmetry/3/value*1000:.1f}} +- {{fields/greebo/antisymmetry/3/err*1000:.1f}} in Greebo ({{fields/greebo/antisymmetry/3/pairs}} pairs, all negative). F200W follows F444W so closely that these values react strongly to position: a shift of {{translation/maki/along/zero_crossing_mas:.0f}} mas along the echo motion cancels Maki, and less than 50 mas the other way cancels Greebo. Star offsets of a few mas do not explain that. Scattered light should also trail at 2 microns. Scaling from Luna, we can only bracket that trailing part between {{expected_f200w/trailing/0*1000:.0f}} and {{expected_f200w/trailing/1*1000:.0f}}. Fits with a prompt part and an SN 1993J light curve give {{two_part/maki/trailing*1000:.0f}} +- {{two_part/maki/trailing_err*1000:.0f}} in Maki, inside the range, and {{two_part/greebo/trailing*1000:.0f}} +- {{two_part/greebo/trailing_err*1000:.0f}} in Greebo, outside it.
3. **The size of the statistic varies.** Splits and filter choices give {{luna_variants/high pass 1.5 arcsec/antisymmetry*1000:.1f}} (1.5 arcsec filter) to {{luna_variants/east half/antisymmetry*1000:.1f}} +- {{luna_variants/east half/antisymmetry_err*1000:.1f}} (east half), against {{luna_variants/west half/antisymmetry*1000:.1f}} +- {{luna_variants/west half/antisymmetry_err*1000:.1f}} in the west half. All are positive.
4. **Choices were made on these data.** Bin width, masks and activity cut were tuned on Luna in round 1. The first version of the frozen procedure (section 8) used training means only and had no rule for artefacts of a new epoch. With it, 2 of 11 training epochs fell outside the interval: o046 far below, because of artefacts, and o043 slightly above. We changed both points, so the 11 passes in section 8 are not independent evidence.
5. **The simulations share one sky.** They reuse the same F070W images in seven orientations, so they are not {{delay_calibration/runs}} independent skies, and no tail probability follows from them.
6. **The scattered echo is not visible by eye** in any F070W frame. It exists only as a correlation.
7. PID 5451 has three F070W epochs of another field, too noisy to test this. F200W is assumed to be thermal because it tracks F444W; no spectrum was used.

## 7. Data closure

Pixels of the 1088 x 1088 grid (0.125 arcsec). Raw equals the sum of the other columns, and the verifier recomputes every row.

| Field | Raw | Outside common footprint | Static source | Artefact | Star halo | Low dust activity | Used |
|---|---|---|---|---|---|---|---|
| Luna | {{fields/luna/ledger/raw}} | {{fields/luna/ledger/outside_common_footprint}} | {{fields/luna/ledger/static_source}} | {{fields/luna/ledger/artefact}} | {{fields/luna/ledger/star_halo}} | {{fields/luna/ledger/low_dust_activity}} | {{fields/luna/ledger/used}} |
| Greebo | {{fields/greebo/ledger/raw}} | {{fields/greebo/ledger/outside_common_footprint}} | {{fields/greebo/ledger/static_source}} | {{fields/greebo/ledger/artefact}} | {{fields/greebo/ledger/star_halo}} | {{fields/greebo/ledger/low_dust_activity}} | {{fields/greebo/ledger/used}} |
| Maki | {{fields/maki/ledger/raw}} | {{fields/maki/ledger/outside_common_footprint}} | {{fields/maki/ledger/static_source}} | {{fields/maki/ledger/artefact}} | {{fields/maki/ledger/star_halo}} | {{fields/maki/ledger/low_dust_activity}} | {{fields/maki/ledger/used}} |

**Epochs.** Luna: 12 used, o027 (2025-07-14) held out. Greebo: 12 used. Its observation o028 of 14 July has F070W with F444W, not F200W, and is not used; the series starts with o017 of 28 July, which has F200W. Maki: 13 used. Round 1 left out the Maki observation o031 of 2025-07-14 and said that it added no series. That was wrong: it covers the same footprint and adds two short pairs. It is now included. The epochs of 2025-12-28 and 2026-01-13 are still proprietary and were not used. The 76 mosaics, with S3 keys, units, header dates, coordinates, roll angles and SCI array hashes, are in `raw_inputs/provenance.json`.

**Processing order.** Level 3 mosaics go to one north up grid. Then: subtract the map median; mask static sources, one epoch artefacts, and star halos with radii set by the true star brightness; apply the high pass filter (3 arcsec box) on the remaining sky only; remove each pixel's time mean; clip F070W. The 30 percent of clean pixels where F444W varies most are kept.

## 8. Predictions that can fail

`prospective/spec.json` was first frozen in round 2 and **amended on 2026-12-22 (amendment 1), before either epoch is public**. It alone now sets visits, times, partners, grid, windows and limits: the evaluator and the builder read it, and the replay compares it with the training cubes but never writes it. The filter width and noise multipliers are described there and written in the code; the verifier pins the digests of both. SHA-256 `{{prospective/spec_sha256}}`. Visits, training epochs, thresholds and hypotheses did not change.

| Luna epoch | Observed (UTC) | Public (UTC) | Test 1: 3 to 35 d | Test 2: 35 to 50 d below 3 to 20 d |
|---|---|---|---|---|
| o044 | 2025-12-28 19:42:15 | 2026-12-29 10:01:20 | with o043 and o042, inside 9.3 to 17.0 (x 0.001), ends included | value with o041 below value with o043 |
| o045 | 2026-01-13 08:30:23 | 2027-01-13 14:40:09 | the same with o044 and o043 | value with o042 below value with o044 |

What the amendment repairs:

- **Grid.** The round 2 file gave RA 350.863 because of display rounding, 985 mas from the grid that the code used. The file now holds 350.8625, checked digit for digit against the training cubes.
- **Eligibility before arithmetic.** Each required pair needs at least 80 percent of the {{held_out_epoch/forecast_pixels}} frozen pixels finite in both filters of both epochs, and a finite positive denominator. Only then is a ratio formed. Each test needs exactly the partners above. Otherwise it returns NO VERDICT with the reason.
- **Identity.** The builder checks programme, visit, target, filter, unit, data type, projection and the times of both filters before reading pixels, and records keys, headers and digests. The evaluator checks both times again (within 0.05 d of the public schedule, 0.01 d of each other).
- **Artefacts.** The outlier maps of both filters come from the same finite pixels, and their union is grown once.

Unchanged: masks and pixels from the 12 training epochs only, July nowhere, time mean over the 12 training epochs plus the new one, F070W clipped at the frozen limit, sum of numerators over sum of denominators. The two verdicts are separate; a mixed outcome is reported as mixed.

**Rehearsal.** `prospective/rehearse.py` runs boundary cases on public or synthetic maps; {{prospective/rehearsal_ok}} of {{prospective/rehearsal_count}} behave as written, and the replay stops if one does not. Among them: no usable pixel, one pixel under the limit, 70.3 percent joint coverage from two maps with 85.1 percent each, o044 at 44.6 percent blocking o045, times wrong by +1 and -8 days, and neighbouring outliers in different filters. `prospective/test_build_epoch.py` tests the builder on synthetic mosaics. The builder has not been run on a live file since the amendment; the header names it expects follow the public calibration 3.0.0 products.

We applied the procedure to each of 11 training epochs in turn, freezing everything from the other 11, now including the map of bright stars. Test 1 passed {{prospective/training/verdict_1_pass}} of {{prospective/training/runs}} times, with values from {{prospective/training/primary_min*1000:.1f}} to {{prospective/training/primary_max*1000:.1f}} and a mean of {{prospective/training/primary_mean*1000:.1f}} +- {{prospective/training/primary_sd*1000:.1f}} (scatter). Test 2 passed {{prospective/training/verdict_2_pass}} of {{prospective/training/verdict_2_possible}} times. The July epoch gives {{held_out_epoch/evaluator/short/primary*1000:.1f}} and passes both. Two rules were changed after seeing training results (section 6, point 4), so these counts do not calibrate how often a real signal would fail.

Both tests ask whether the signal repeats. They do not separate early heating from different depths. For that, a deeper series in two scattered bands is needed: if the supernova's light curve sets the delay, blue light should fade faster than red.

To run: `python prospective/build_epoch.py o044 o044.npz` (online, needs astropy and requests), then `python -B prospective/evaluate.py o044.npz`. For o045 give both files.

## 9. Answers to the audits

**Round 2**

| Finding | Answer |
|---|---|
| Frozen test: written and used grid differ, coverage and partners unchecked | One authoritative spec in full precision; all checks precede division; boundary cases rehearsed (section 8) |
| Empirical upper bound and blanket exclusion | Removed. 0 of {{delay_calibration/runs}} is reported with its rank resolution; the Gaussian ratio is an illustration; module ratios are local (sections 1 and 4) |
| Four metadata changes passed the verifier | Units, sky coordinates (1 mas against a frozen record, 60 mas between filters), template counts and references, and search counts are now checked. All four are in `tamper_suite.py` |
| July image influenced the forecast | Forecast made on all training pixels before July is opened (section 1) |
| Star map shared by the training rehearsal | Recomputed for each fold (section 8) |
| Spike control used 13 roll angles | 12 training angles only: {{instrument/variants/spike tracks at the 12 training roll angles/pixels}} pixels (section 3) |
| Star wing control | Restricted to the halo mask, exclusion claim withdrawn (section 3) |
| Template provenance, signed coefficients | Limits stated (sections 2 and 5) |
| Distributed dust depth | Reproduced and reported as a rival that fits (section 5) |
| Greebo July filter | Stated (section 7) |

**Round 1**

| Finding | Answer |
|---|---|
| P0-1 verifier | Every number is derived again from raw inputs; report and figures are regenerated and compared; altered copies are rejected (`tamper_log.txt`) |
| P0-2 significance | Response and delay are separated; the delay is compared with prompt light simulations (section 1) |
| P0-3 second module | Withdrawn, and resolved by module from bundled raw data (section 4) |
| P1 cancellation shift | Measured curve: {{translation/luna/along/zero_crossing_mas:.0f}} mas (section 3) |
| P1 star masks and PSF | Order and star brightness corrected (section 3) |
| P1 Maki o031 | Included (section 7) |
| Minor | Plot offsets in figure 2 and the centroid window in figure 4 are labelled |

## 10. Prior art (Gate V0)

Our queries of 2026-12-22 are in `raw_inputs/gate_v0_prior_art.json` (arXiv, OpenAlex, Zenodo, SkyDex). We found no public measurement of a delay between bands in the PID 8527 or 5451 echo images, and neither did the audit, whose OpenAlex search was cut short by quota limits. The programme teams have had these data longest, and related work is in preparation (arXiv:2602.02691). We claim only that we found no public report.

## 11. Reproduce

`python -B -W error::RuntimeWarning -W error::DeprecationWarning run_all.py 4`, then `python -B verify_bundle.py`, `python -B prospective/rehearse.py` and `python -B tamper_suite.py 8`. Python 3.12 with numpy, scipy and matplotlib; no pandas, no network. The figure check compares pixels, so it needs matplotlib 3.10.8. The verifier's full derivation uses the same scripts as the replay; a second code path in the verifier recomputes the pixel ledgers, delay curves and pair statistics. The module split, simulations, forecast and frozen test have no second code path here. The round 2 audit rebuilt the module split, the simulations, the forecast and the depth rival independently, and our values agree with it. The verifier checks the supplied record; it does not authenticate the archive.

Figures: `figures/fig1_echo_movie.png`, `figures/fig2_response.png`, `figures/fig3_lightcurves.png`, `figures/fig4_robustness.png`, `figures/fig5_calibration.png`. Cubes were made with `scripts/as_run/`. The round 1 internal review is in `INTERNAL_CRITIQUE.md` and `referee_r1/`.
