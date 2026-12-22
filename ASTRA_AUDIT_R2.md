# Cassiopeia A, Luna | Front 64 | Round 2 certification audit

**22 December 2026 UTC** · Wave 8 · Local referee record for `bundle_p2_v2` · No public release authorized

**Decision | ASTRA_NEEDS_FIX**

The F070W time asymmetry survives. There are 24 positive pairs in the 3 to 35 day window in the common Luna footprint. The independent module does not confirm the signal. The empirical tail claim, gaps in the scientific metadata checks and conflicts between the prospective specification and its implementation block certification. A strictly training-only calculation predicts the July measurement nearly as well as the reported one.

## Scope and scale

I applied the repository's `DISCOVERY_CLASSIFICATION_SCALE.md` v1.0, `PLAYBOOK_PRE_RELEASE_FORENSICS.md`, the Front 64 rules and the 22 December Round 1 audit. I reviewed the full bundle, including the archived internal critique and historical reduction and referee scripts. The original science input boundary is the aligned, quantized Level 3 data plus metadata. The independent raw-mosaic results quoted for comparison are from Round 1. This round did not download SCI arrays, repeat a detector reduction or revalidate Level 2 DQ flags.

| Precisely scoped claim | Scale v1.0 | Reason and test |
|---|---|---|
| In the common Luna footprint, F070W fluctuations follow F444W on a scale of weeks | **A · E1 · [PHYS]** | Quantified, unusual optical/IR evolution, comparable in scope to the scale's TIC 146909530 anchor. Test the fixed ordering and amplitude in genuinely unseen visits. |
| Earlier heating followed by delayed scattered supernova light | **B · E1 · [PHYS]** | A candidate mechanism. Spectral or colour evolution in another scattered band must distinguish it from dust weighting. |
| The tested SN 1999em and SN 2005cs R curves and the tested prompt-only model are disfavoured | **B · E1 · [NULL]** | A conditional constraint, like the scale's sample-limited G-HAT null. Reassess with matched transfer functions and new epochs. |

The impact grade applies to the measured phenomenon. E1 reflects one useful footprint, choices made after inspection, the unresolved F200W signs and the pending prospective test. No evidence here establishes a unique explosion timescale, supernova type, global exclusion of plateau events, E2 or public priority.

## Closure register

| Round 1 finding | Round 2 status |
|---|---|
| P0-1, scientific verifier | **Partial, P0 remains.** All 12 historical mutations rejected. Four fresh changes to scientific metadata passed, including incompatible units and an astrometric shift. |
| P0-2, delay calibration | **Open P0.** The two observables are separated correctly. The claimed empirical bound and blanket exclusion still exceed the tests. |
| P0-3, module identity | **Closed.** The outer split is reproducible and independent corroboration has been withdrawn. |
| P1, cancellation shift | Closed with a small interpolation-support qualification. |
| P1, frozen July prediction | Open. The hold-out affects the sky used to fit the predictor. The corrected test succeeds. |
| P1, star masks and PSF | Primary mask and order fixed. Spike and wing control descriptions need revision. |
| P1, Maki and F200W | Closed. Clarify the Greebo July filter in the prose. |
| P1, templates, dates and transfer | Sensitivity and physical rival included. Source-level reproducibility and signed coefficients need qualification. |
| P1, prospective test | **Escalated to a certification blocker.** The written grid and executable grid differ, and both pair coverage and partner validation fail in controlled cases. |
| Minor, Figure 2 and Figure 4 | Both annotation requests closed. |

## 1. Custody and cold reproduction

The starting inventory contained 58 files comprising 175,475,470 bytes. All 57 SHA-256 manifest entries matched, with no omitted or additional payload files. The manifest's own SHA-256 is `2f8d267b389b946284440a87cae30d21071dbce3b577f14fcdc4ef8f63107dd2`. Both results files hash to `fc76271c583e2a42502c818f968bfe7c3c68fe0dc61f3f336fcf232c742a8ae5`.

Both separate pristine copies started without `outputs/`, `figures/`, top-level `results.json`, `REPORT.md` or `prospective/spec.json`. I used bare Windows CPython 3.12.0, no importable pandas, NumPy 2.3.5, SciPy 1.18.0, Matplotlib 3.10.8 and Pillow 12.0.0. I set `http_proxy`, `https_proxy` and `ALL_PROXY` to `http://127.0.0.1:9` and cleared `NO_PROXY`. I set the warning policy in the environment for subprocesses as well as on the command line. The one- and four-worker runs use the bundle's single-threaded BLAS settings. Wall times include concurrent audit workloads.

| Command after `python -B -W error::RuntimeWarning -W error::DeprecationWarning` | Wall time | RC | Stderr | Result |
|---|---:|---:|---:|---|
| `run_all.py 1` | 329.3 s | 0 | 0 B | 57/57 byte-exact |
| `run_all.py 4` | 227.4 s | 0 | 0 B | 57/57 byte-exact |
| `verify_bundle.py --threads 4` | 273.9 s | 0 | 0 B | PASS |
| `tamper_suite.py 3` | 532.6 s | 0 | 0 B | 73/73 rejected, intact control accepted |

The regenerated `tamper_log.txt` is byte-identical to the supplied log. Its SHA-256 is `fe1ee1b212037a2fcee63382ad8c92b6eba6e23ac85c4a3b9f722ebd7373ee3e`.

Nine generated files matched, including the five PNGs. The JSON files parsed with rejection of nonfinite constants and duplicate keys. The three pixel ledgers close independently to 1,183,744 each. The 76 public input records cover 38 filter pairs with 76 distinct SCI digests and units of MJy/sr. I found no science pixels for o044 or o045 in the inputs. The offline replay has no dependency on the online builder.

### Independent resealed cases

I recovered the actual Round 1 mutation definitions and outcomes from the prior Front 64 execution record. I translated the retired pair-block table, injection and shift fields to their Round 2 equivalents. Every case used a separate copy. I rewrote both results files and regenerated the report and specification where applicable, rebuilt the manifest and verified the reseal before running the verifier. For byte-identical raw inputs I used the verifier's documented `--derived` path with a fresh cold result. Changed raw inputs went through its ordinary uncached path.

| Historical mutation | Outcome |
|---|---|
| Negative pair minimum of -0.002 and 23/24 positive | Rejected |
| Pooled outer error divided by three, z recomputed | Rejected |
| Response error halved, bootstrap ratio recomputed | Rejected |
| Cancellation set to 5 mas | Rejected |
| Held-out prediction set to 8.30 × 10⁻⁵ | Rejected |
| o044 observation changed to 31 December 2025 | Rejected |
| Prompt-injection maximum set to 19 × 10⁻³ | Rejected |
| F070W centre shifted by 0.001° and pixel spacing doubled | Rejected |
| Held-out F070W timestamp moved four days earlier | Rejected |
| Figure 3 replaced by Figure 2 | Rejected |
| All sky-shift draws sign reversed | Rejected |
| First epoch identifier collapsed to the first visit throughout the central and outer pair tables | Rejected |

Both historical positive controls also failed verification, as intended. These moved the first training F070W time by four days and multiplied the first positive-lag kernel bin by 1.5. I additionally repeated the date-only report substitution and the isolated prediction edit. Both were rejected. These duplicates are excluded from the counts.

**Fresh resealed cases, 8/12 rejected.** The verifier caught an earlier o044 release date, 60% minimum coverage, substituting o027 for a training member, reversing a known-lag injection, multiplying differential depth by ten, claiming 24 positive pairs on A, setting the shifted SN 1999em χ² to 11 and claiming all 201,709 pixels survived July. The following four ordinary, uncached verifications each returned RC 0 and PASS.

| Resealed metadata change | Interpretation |
|---|---|
| Change every Luna F070W BUNIT from MJy/sr to Jy/pixel | A dimensionally incompatible calibration passes. The authentic files use the expected unit. |
| Move only o027 F070W CRVAL1 by +0.0005° | About 985 mas projected. Sparse footprint containment cannot certify relative registration. No pixel array was displaced in this metadata test. |
| Set SN 1999em raw point count to zero and erase its explosion reference in one case | The scientific citation and count contract is incomplete. |
| Set the first prior-art query count to zero with 11 entries retained | Internal search evidence is unchecked. |

Overall, **20/24 distinct independent cases rejected** across the historical and fresh groups. `verify_bundle.py:163-218` should enforce unit consistency, validate cross-field counts and source references, and bind per-band WCS to an independent frozen header or recorded registration tie points with a tolerance in mas. Apply strict exact grid checks before display rounding. Preserve a clear distinction between verifying the supplied record and independently authenticating the archive.

The full verifier reruns the analysis and renders the report and figures. Its second implementation checks the small-field ledgers, kernel and pair statistics. The simulation, module and forecast derivations reuse the production code. Agreement with a generator cannot establish that the generator implements the written scientific protocol.

## 2. Delay, response and uncertainty

All pair and response values below are in units of 10⁻³ unless otherwise specified. The pair statistic sums xᵢyⱼ − xⱼyᵢ over the selected pixels and ordered pairs, then divides by the sum of (xᵢ − xⱼ)²/2. Here x is F444W, y is F070W and i is earlier. The 24 pairs share 12 epochs. A binomial 24-trial sign test would be inappropriate.

| Quantity | Observed | Prompt-only trials |
|---|---:|---:|
| Pair statistic, 3 ≤ Δt < 35 d | 12.9701 ± 0.9098 | -0.0393 ± 0.5908 |
| Sum of response, 0 to 60 d | 29.0160 ± 2.3887 | 28.5987 ± 1.4470 |
| Positive minus negative response over 60 d | 26.0831 ± 2.5586 | -0.4323 ± 1.5664 |
| Positive pairs | 24/24 | At most 19/24 |

The adopted 201,709 pixels give pair ratios from 8.869 to 18.395. The windowed centroids are 24.52, 29.19 and 32.32 days when integrated to 60, 90 and 105 days. The sum at −75 to −15 d is −0.335 ± 1.793, while the bin immediately before zero is +2.689 ± 1.038. Finite resolution and covariance across zero matter. The data support a characteristic delay of weeks. The fitted 0 to 60 day sum divided by its conditional bootstrap error is 12.15. Prompt signals produce nearly the same sum. The distinction is clear in §1 of the report, in the separate results fields and in the left panel of Figure 5.

I independently rebuilt all 35 transformations with seed 41, ran the shared masking and clipping routines anew for each synthetic sky, and recomputed the pixel sums without blocks and the response with the verifier’s separate least-squares path. The prompt scale was 0.0680870. A common shift of 5 mas rms per coordinate, 10 mas rms per visit and a variable blur enter before selection. The code uses a first-order image gradient for subpixel shifts. The maximum absolute null statistic was 1.38478. The largest disagreement with any stored pair statistic was 0.0000045 in the displayed units. The transformed skies retained 171,896 to 188,304 pixels, fewer than the target. Four injections in each direction gave the correct signs for ±24 d. At an injected coefficient of 30 the positive pair statistic ranged from 21.53 to 22.63, and the negative from −23.03 to −19.67. These test the sign of a known lag. They do not measure recovery of a 24 d centroid. A further 14 trials with seed 641 and bilinear shifts yielded +0.182 ± 0.737, maximum absolute 1.945. I keep this stress test separate from the original ensemble.

| Block side | Populated blocks | Bootstrap error | Two-sided sign flips reaching the data, out of 20,000 |
|---:|---:|---:|---:|
| 10 arcsec | 130 | 0.871 | 0 |
| 20 arcsec | 43 | 1.168 | 0 |
| 30 arcsec | 23 | 1.491 | 1 |
| 40 arcsec | 15 | 1.414 | 3 |

The largest shipped error occurs at **30 arcsec**. The report's rounded 1.5 over the range is correct. At 40 arcsec the largest block contributes 35.5% of the denominator. The inverse sum of squared normalized weights is only 5.21. Enumerating all 32,768 sign configurations gives 8 at least as extreme as observed, conditional on independent sign symmetry of whole blocks. Adjacent dust can violate that assumption. An exploratory 4 × 4 grid of quarter-block origin offsets with 5,000 bootstraps per origin raised the largest 40 arcsec error to 1.937. The same quadrature formula would then give 6.43.

**P0-2.** `REPORT.md:34,107` and `scripts/analyze.py:277,333` need a narrower statistical statement. The reported 8.10991 is arithmetically correct under the chosen quadrature rule. The report explicitly mentions Gaussian tails. The two scatter estimates use the same sky, the procedure was tuned retrospectively and seven orientations are reused. Neither independence nor the Gaussian tail was demonstrated. The 22.02 null-scatter ratio in JSON and the 14.0 module-panel ratio should not be read as calibrated detection significances.

A count of 0/35 gives a nominal plus-one rank of 1/36 = 0.0278 under exchangeability. It supplies no general upper bound of p < 0.03. Even for independent Bernoulli draws, the one-sided 95% upper limit is 1 − 0.05^(1/35) = 0.0820. A true rate of 3% would give zero successes 34.4% of the time. Replacing the result by another numerical bound would also require defensible assumptions. Report 0/35, label the rank resolution and retain the Gaussian ratio only as an illustrative calculation. Limit the exclusion to the tested prompt simulations. A constant linear prompt response cancels algebraically. An epoch-dependent gain need not cancel. A ±10% linear ramp on the centred prompt series produced +0.552 in my diagnostic, well below the observed signal.

## 3. Module identity, other fields and instrumental controls

I rebuilt the wide-field split from the two 12 × 3,244 × 2,696 cubes, crop origin (0, 584), restored the saved large pixel values and independently projected the NIRCam gap with each mosaic's tangent-plane WCS. All 29,800,783 usable two-filter pixel-epochs agreed with their module labels. F070W disagreements outside its usable footprint do not affect any pair. No common-footprint pixel was assigned to A. I independently reconstructed the masks, pair sums and 500 spatial resamples with seed 7. All 124 region/pair identifiers and counts matched. The largest absolute difference in an individual dimensionless ratio was 4.62 × 10⁻⁷ from stored rounding.

| Region | Pixel-pair count | Estimate × 10³ | Positive pairs |
|---|---:|---:|---:|
| Common region, wide estimator | 5,487,490 | 12.199 ± 0.869 | 24/24 |
| Pooled outside | 2,973,650 | 3.053 ± 1.087 | 18/24 |
| B edges | 1,529,045 | 4.494 ± 1.626 | 17/24 |
| A | 1,443,921 | 0.951 ± 1.099 | 17/24 |
| A throughout coverage | 1,437,176 | 1.003 ± 1.086 | 16/24 |

B edges carry 59.427% of the outer denominator, A 40.567%, and 684 mixed pixel-pairs about 0.006%. The wide estimator has different support and time centering from the primary one. Round 1's independent raw-mosaic reconstruction gave pooled 3.016 ± 1.094, B edges 4.467 ± 1.629 and A 0.899 ± 1.111. The differences are small. The exclusive-A definitions also differ slightly in whether B coverage or usable B data exclude a location. A gives 0.866 local standard errors in Round 2. There is no independent detection. An eight-error difference between two estimators with different cadence and demeaning does not establish a physical sky gradient until injected signals calibrate the attenuation.

The normal verifier runs `scripts/modules.py` during derivation. It also checks a sampled gap projection and crop consistency. The independent all-pixel check above closes P0-3. The current report, results and Figure 5 withdraw the second-module claim. The pooled F200W outside values have also been withdrawn. Historical material is identifiable as Round 1.

**F200W.** Maki includes o031 on 14 July 2025, 13 epochs, 89,309 pixels, 26/26 positive, +12.208 ± 2.099. The previous independent result was +12.170 ± 2.089. Greebo uses 12 epochs, 136,450 pixels, 0/24 positive, −6.504 ± 1.254. The sign reversal is explicitly reported and remains unexplained. The Maki zero is near +54 mas and the Greebo curve crosses on its negative side within 50 mas. The phrase “single July image” in §7 needs the date and band. Greebo o028 on 14 July has F070W with F444W. The usable 28 July o017 F200W epoch is included.

### Registration

The measured motion is 17.958 mas/day towards PA 226.81°. With the shipped fixed support of 165,780 pixels, I find +0.42054 at 650 mas and −0.22543 at 700 mas. Linear interpolation gives **682.551 mas**. There is no transverse crossing within ±400 mas. The membership check uses nearest pixels with bilinear interpolation of intensities. Requiring all contributing neighbours to be valid at every tested displacement leaves 150,742 pixels and gives **666.633 mas**. The new root sits 27 mas above the top of the Round 1 interval of 625 to 656 mas. The direction and support are different, so this is agreement in scale. The conclusion survives both choices. These displacements dwarf the Round 1 stellar estimate of 8.7 mas projected along the motion. The distance moved in 24 days is about 431 mas. Cancellation of this normalized statistic is a different quantity.

### Stars, roll and resolution

I checked 460 restored Luna bright pixels against the uncapped wide data. There are 287 above 30 MJy/sr and the maximum is about 1,151 MJy/sr. No disagreement crossed the bright threshold. The primary halo mask precedes filtering. Empirical cross-convolution uses 206 F444W and 86 F070W star images. Its amplitude sensitivity warrants retaining the precise instrumental definition.

| Replayed reduction | Pair statistic × 10³ | Positive pairs |
|---|---:|---:|
| Adopted | 12.97 ± 0.91 | 24/24 |
| Old order and cap | 12.96 ± 0.86 | 24/24 |
| Larger discs | 11.71 ± 1.09 | 24/24 |
| Roll-dependent spikes, as shipped | 11.29 ± 1.72 | 23/24 |
| Empirical PSF matching | 17.05 ± 1.51 | 24/24 |
| Matched, excluding 10 arcsec near bright stars | 16.04 ± 2.02 | 24/24 |
| Labelled wing control | 3.73 ± 1.40 | 15/24 |

Two corrections matter in `scripts/controls.py:221-249`.

1. The spike diagnostic reads all **13** F444W roll angles, including July metadata. Restricting this control to the 12 training rolls gives 47,917 pixels instead of 41,498 and 11.760 ± 1.745, 24/24. This metadata issue is confined to the diagnostic.
2. The wing control selects the complement of the entire clean mask within a star neighbourhood. Only **97,751 of 164,154** of its pixels are rejected specifically by the halo step. The other 66,403 include other mask failures. With the shipped control's filtering and clipping, restricting the sums to the halo subset gives **9.785 ± 1.547, 22/24**. The remainder gives 1.883 ± 1.493. Using all 133,017 halo exclusions gives 10.663 ± 1.386, 23/24, with a different spatial population. Genuine echo signal can be present in those regions. This control does not isolate a stellar contribution or bound it. Retain the successful larger-mask tests, drop the categorical wing exclusion and compare activity-matched regions with predicted stellar residuals.

## 4. July 14 hold-out

The July measurement and the future-epoch pair statistic are different tests. For the first, `scripts/analyze.py:163-205` correctly freezes the initial training masks, means and clipping. It then uses finite values from July's two-filter cut to define `ok`, constructs `sel` from that mask, computes training covariance on those pixels and refits the autocovariance and response there. July removes 1,591 pixels, leaving 200,118 of 201,709. There is no direct use of a July flux in a training covariance element, but the fitted forecast depends on the held-out image through selection.

| Calculation, × 10⁻⁵ | Forecast | Measured | Measured minus forecast |
|---|---:|---:|---:|
| Shipped, July-dependent support | 7.06079 ± 0.65499 | 6.92568 ± 0.94970 | −0.13510 ± 0.92006 |
| All training pixels fixed before July | 7.04670 ± 0.67236 | 6.92568 ± 0.97607 | −0.12102 ± 0.93708 |

I projected the autocovariance fitted on all training pixels, keeping the July date and o009 to o012 partners. Its timescale is 16.52982 d instead of 16.52382 d. I bootstrapped the common index of 130 training blocks 300 times with seed 5, held the autocovariance fit fixed per approach and used the surviving July pixels only to measure the observation. The joint residual includes covariance between forecast and measurement.

A direct sensitivity check changed only every 16th row/column intersection of July F070W to 0.5 MJy/sr. Training stayed byte-identical. The shipped forecast moved to 7.02326 with 196,420 pixels. This falsifies the literal zero-leakage claim. The numerical agreement survives a training-only fit. Freeze the forecast and its resampling procedure before reading either held-out array. Describe July as a retrospective, same-sky check.

## 5. Light curves and radiative transfer

The ten template records identify publications, adopted epochs and source counts. They contain 703 half-day bins with median magnitudes attributed to 1,120 underlying measurements. Some sources overlap. The original observation rows, uncertainties, versioned catalogue snapshot and point-to-source crosswalk are absent. The offline audit can verify the fit from the stored curves. It cannot certify point-by-point reconstruction from the original photometry. Preserve the catalogue rows or their identifiers, retrieval version, binning decisions and uncertainty model for a full provenance claim.

I repeated the magnitude interpolation, conversion to flux, 15 day averaging, generalized least squares with the supplied kernel covariance, prompt component and both ±2 d shifts. Across all ten curves the maximum absolute difference in χ² was below 0.001. Numerical checks include the following.

| Curve | χ² at −2 d | Nominal χ² / dof | χ² at +2 d |
|---|---:|---:|---:|
| SN 1999em | 196.84 | 193.23 / 10 | 190.44 |
| SN 2005cs | 232.61 | 229.62 / 10 | 226.35 |
| SN 1993J | 15.63 | 17.45 / 10 | 19.51 |
| SN 2008ax | 23.25 | 21.33 / 10 | 20.23 |
| SN 2011fe | 22.49 | 17.09 / 10 | 14.37 |
| SN 2013df | 14.68 | 17.26 / 7 | 19.66 |
| Prompt only | | 306.18 / 11 | |

Here the sign denotes the shift in the phase argument used for interpolation. Projecting the measured F444W covariance through the response estimator gives χ² 304.98 for an alternative prompt-only check. Refitting the autocovariance in spatial resamples across block sizes preserves the qualitative preference. At 40 arcsec the covariance becomes poorly conditioned, with only 15 blocks for 12 bins. Treat absolute χ² tails cautiously. Curves with different fitted bin counts cannot be ranked by nominal χ² alone. An R curve is only a proxy for the F070W response of the evolving spectrum after scattering and extinction. Spectra already identify the event as IIb [Krause et al.](https://arxiv.org/abs/0805.4557).

### Date audit

- For SN 1999em, HJD 2451475.6 ± 1.4 implies approximately MJD 51475.1 before a small light-time correction. The stored 51475.6 is within the uncertainty. Identify the adopted convention and distinguish it from the date in [Leonard et al.](https://iopscience.iop.org/article/10.1086/324785).
- SN 2005cs at JD 2453549.0 ± 0.5 maps to the stored 53548.5. The annotation “53549 ± 1” is loose. See [Pastorello et al.](https://wwwmpa.mpa-garching.mpg.de/mpa/publications/preprints/pp2009/MPA2479.pdf#page=6).
- 2011 May 31.5 UT for SN 2011dh corresponds to MJD 55712.5, 0.4 day earlier than the stored 55712.9. See [Ergon et al.](https://arxiv.org/pdf/1408.0731#page=2).
- SN 2016gkg discovery at JD 2457651.69028 maps to MJD 57651.19028, consistent with the adopted discovery proxy of 57651.2 [discovery account](https://arxiv.org/pdf/1611.00419#page=3).

The supplied ±2 d exercise covers those offsets. It does not propagate all photometric or explosion-date uncertainties. Six other date citations remain carried forward as disclosed.

### Heating and differential depth

I rebuilt the boxcar autocovariance, refitted the underlying dust covariance for each width and projected the cross-covariance through the observing cadence and estimator. For widths 0, 9, 18 and 27 d the rounded χ² sequences are 19, 26, 35, 31 for SN 1993J, 203, 203, 213, 227 for SN 1999em, 236, 237, 244, 254 for SN 2005cs, and 307, 306, 307, 309 for prompt light. The boxcar and direct template calculations use different forward projections.

The fit allows negative coefficients. SN 1993J at 27 d needs a prompt coefficient of −0.01389 and the underlying autocovariance time reaches its one-day lower limit. Enforcing nonnegative components gives approximately 56.6 and 138.0 for SN 1993J at 18 and 27 d, and 91.2 and 80.2 for SN 2011fe and SN 2008ax at 27 d. Label the signed fit as phenomenological. This sensitivity strengthens the warning against inferring a pulse duration. Early heating is physically credible [Dwek and Arendt](https://arxiv.org/abs/0802.0221). Grain cooling over seconds to minutes is a poor explanation for the observed sign and timescale [Kim et al., Table 1](https://arxiv.org/pdf/0801.3267#page=19) and [Vogt et al.](https://arxiv.org/abs/1203.1646).

The report correctly acknowledges differential dust depth. At a fixed projected position the local line-of-sight separation for a 24 d delay is cΔt/(1 − cos 85°) = 0.02207 pc. The angle is illustrative. Geometry, thickness, scattering and aperture determine the effective light curve [Rest et al.](https://arxiv.org/abs/1004.3783).

**Exploratory counterexample.** Magnitude alone cannot establish that a displaced sheet reproduces the full kernel. I projected a displaced impulse plus a prompt term through the fitted stationary dust autocovariance, the actual 12 dates, temporal demeaning and the same 13-column inverse. I used the supplied 12-bin covariance, the 286/299 precision factor and nonnegative amplitudes. A 24 d impulse gives χ² about 138.7. Scanning 0 to 105 d by 0.25 d gives a best value about 122.2 at 20 d.

A distributed differential weighting does much better. I replaced the shifted impulse by weights proportional to u^(k−1) exp(−u/s) for positive delays u, with quarter-day midpoints to 105 d, k in {1, 1.5, 2, 2.5, 3} and scale s fitted between 1 and 90 d. At k = 2 and s = 17.583 d the prompt and extended coefficients are +0.00667 and +0.02984. The truncated mean delay is 33.54 d, about 0.031 pc at the illustrative angle, and χ² is **9.40**. Extending to 210 d gives 9.29. This is a post hoc transfer-function degeneracy, with additional shape choices and no calibrated preference. It supplies no independent evidence for such a dust distribution. Two-band timing alone cannot uniquely assign the extended response to the supernova. Spectral evolution, a second scattering colour and spatially resolved dust constraints would discriminate the interpretations.

## 6. Frozen prospective experiment

**The evaluator returns two test flags on valid inputs. It can issue verdicts on ineligible pairs.** I reviewed both executables line by line. Only public training and July data, local metadata and synthetic arrays were used. All future-visit values below are software diagnostics.

The locally saved public MAST metadata for [PID 8527](https://www.stsci.edu/jwst-program-info/visits/?program=8527) record the following UTC times in both filters. These scheduled times are not proof that the files will be public on the minute.

| Visit | Observed UTC | Scheduled public UTC | Short partners and separations | Near | Long |
|---|---|---|---|---|---|
| o044 | 2025-12-28 19:42:15 | 2026-12-29 10:01:20 | o043 13.433 d, o042 28.974 d | o043 | o041 42.374 d |
| o045 | 2026-01-13 08:30:23 | 2027-01-13 14:40:09 | o044 15.533 d, o043 28.966 d | o044 | o042 44.508 d |

### Builder review

- `prospective/build_epoch.py:1-30` uses the public STScI endpoint. It requires HTTP 206 and exact byte counts for ranged reads and attempts each range up to six times. Global warning suppression can hide FITS and WCS warnings. Restrict it to known benign cases.
- Lines 31-68 walk FITS headers, fetch the SCI image in chunks as big-endian float32 and require one matching public i2d suffix in a single bucket listing. Validate the product, programme, target, visit, filter, units, dimensionality, BITPIX, scaling and calibration identity. Retain the keys, relevant headers, times and SCI digests. Missing or ambiguous data should be recorded as unavailable.
- Lines 70-94 construct the 1,088², 0.125 arcsec north-up, east-left TAN grid at (350.8625°, 56.8308°). Zero and nonfinite samples are excluded. F070W uses 4 × 4 means, ≥12 of 16 valid. Both bands use bilinear interpolation with a 0.05 bad-weight threshold, median removal, 0.0005 MJy/sr rounding and ±16 storage limits. The bright-star training map is separate.
- Lines 96-101 keep only the long-band EXPSTART. I exercised the real code against an in-memory listing and synthetic FITS byte ranges with Astropy in a separate environment. It accepted 12/16, rejected 11/16 and agreed in the interior to below 10⁻⁷ after allowing for the expected median step. A deliberately one-day mismatch in F070W passed silently. No live S3 science request was made. Check both times, band identity and WCS before writing a product.

**Grid conflict.** The executable builder and `evaluate.SPEC` use RA 350.8625°. Both results files and `prospective/spec.json:49` give **350.863°**. The six-significant-digit serializer in `scripts/analyze.py:397` changes the coordinate. The 0.0005° difference projects to 984.8 mas or 7.878 pixels, larger than the measured cancellation shift. I approximated applying the written grid to both new bands with a bilinear eastward change of grid centre. With the training grid fixed, one synthetic primary value fell from **13.00085 PASS to 5.44612 FAIL** at 99.096% remaining coverage. This is a sensitivity demonstration. The supplied builder uses the correct grid. Freeze the full-precision values in a single authoritative spec and check the written file against the unrounded training WCS.

### Evaluator review

- `prospective/evaluate.py:1-35` defines the specification in code. The evaluator does not load the JSON file. The filter ordering and dates are declared, but the observation dates are not enforced. The training cube loader excludes o027.
- Lines 37-45 freeze 672,362 clean pixels, 201,709 active pixels, time sums, F070W clipping ±0.0409996903 and new-epoch rejection margins 0.222390016 and 0.085990820 MJy/sr. The sky and activity masks come from the 12 training images. The 24-pixel filter spans 3 arcsec.
- Lines 48-60 handle new data. The median removal, masked filtering and joint missing flag work on normal inputs. The second band is tested after the first band's bad-pixel dilation has already changed `ok`. Adjacent outliers can suppress the second dilation. A controlled adjacent F444W and F070W pair left the next pixel at row 113, column 640 valid. Compute both outlier maps from the same finite mask and grow their union once. Also document the noise-estimation support because the training spike test uses the pre-halo mask and the new epoch uses clean sky.
- Lines 62-75 order each pair by time and use half-open separation intervals. The primary aggregation is correctly the ratio of summed numerators and denominators. The arithmetic mean is diagnostic. The ratio is evaluated before the availability checks. An empty set of usable pixels raises `ZeroDivisionError`.
- Lines 78-90 centre the new map and every partner with the mean over the 12 training maps plus the new map under test. When testing o045, o044 is a partner and does not enter that mean. Coverage counts finite new F444W after joint masking. The calculation does **not** check the finite intersection with each partner. This matters when o044 becomes the partner.
- Lines 92 onward sort inputs and check visit membership and shape. Only the short list is checked and that can suppress only Test 1. There is no effective check of the named long partner or the exact near partner for Test 2. Enforce unique identifiers, times and both band headers, then validate each test's full partner list.

### Offline execution results

| Input or perturbation | Result |
|---|---|
| July o027 through the retrospective API with later partners allowed | 99.2112% coverage. Short 11.59729, arithmetic mean 11.51572, near 10.99518, long 8.75730. PASS / PASS. The future-only CLI properly excludes this visit. |
| Synthetic o044 at full coverage | Short 13.00085, mean 13.06781, near 17.40949, long 4.39947. PASS / PASS, RC 0, empty stderr. |
| Same synthetic base without the added correlated component | 7.47513. FAIL / PASS. |
| 161,368 then 161,367 of 201,709 retained | 80.00040% gives PASS / PASS. 79.99990% gives NO VERDICT twice. |
| Zero retained | RC 1, division by zero before coverage can suppress the result. |
| o045 supplied alone | NO VERDICT twice as expected. |
| o044 at 44.62%, o045 at 100% | o044 receives no verdict. It is still used for o045, which receives FAIL / PASS. |
| 30,000 disjoint missing pixels in each new visit | Each visit has 85.127% coverage. Their pair shares **70.254%**. The o045 output is **FAIL / PASS**. Both tests require this pair and should give NO VERDICT. |
| o044 timestamp +1 d | Accepted despite the wrong observing date. |
| o044 timestamp −8 d | Test 1 gives NO VERDICT. Test 2 still passes using **o016 instead of o041**. |

I independently summed the July pairs and recovered the printed values with zero disagreement in the retained pixels. For example, the July short numerator is 2.703965 + 4.060212 and denominator 245.922737 + 337.331932. For the passing fixture I used public o010 maps as surrogates, adding 0.0122652 times the final training F444W image to F070W with missing template values set to zero. The controls deliberately exercise decisions and convey no information about the two proprietary visits.

There is a second, small selection dependency in the rehearsal. `scripts/analyze.py:205-214` passes the single all-12-visit bright-star map into each leave-one-out fold. I reconstructed uncapped second-lowest brightness from each set of eleven via the wide data. Nine of eleven folds changed their final active masks, by up to 92 pixels. The largest change in the primary statistic was about 0.0114 in the displayed units. **All 11/11 interval checks and 9/9 possible ordering checks still passed.** Recompute the map per fold or disclose the shared map. Because the rules were tuned after initial failures, neither the pass count nor a Gaussian estimate of a 5% failure rate is an independent forecast calibration. This issue has no dependence on o044 or o045.

**Repair before the first release.** Preserve this version. In a separately dated and hashed amendment, keep the same visits, training list, thresholds and directional hypotheses. Preserve full-precision grid coordinates. Validate FITS identities and paired times, compute both band cuts independently, and check every required pair for ≥80% joint coverage and a finite positive denominator **before** division. Give each test an explicit NO VERDICT reason if ineligible. Require the exact partner sets above. Keep Test 1 inclusive at [9.3, 17.0] × 10⁻³ and Test 2 strictly long < near. Two distinct verdicts are defined. A single overall rule for a mixed outcome would need to be specified in advance. Rehearse all cases offline and preserve a dated record of the changes before any new pixels are examined.

## 7. Figure audit

I inspected all five original-size rasters as 22 lossless, unscaled tiles. I regenerated them byte-for-byte, recorded the text actually drawn at 300 dpi and checked bounding boxes, legend locations, plotted coordinates and error bars. There were **166 drawn text elements, zero U+2013, zero U+2014, no label collisions and no detected clipping**. The audit excludes invisible Matplotlib tick objects outside the axes.

| File | Dimensions | Drawn labels | Numerical and visual check |
|---|---:|---:|---|
| `fig1_echo_movie.png` | 3000 × 2130 | 8 | F444W days 0, 75, 140 above and 41, 56, 70 below. 240 pixels = 30 arcsec. The 160-pixel bar is 20 arcsec. |
| `fig2_response.png` | 3000 × 1290 | 41 | Correct kernel and uncertainty curves. The 60 sky shifts are a separate control from the 35 prompt trials. Greebo and Maki legend specifies the ±1.2 d display shifts. |
| `fig3_lightcurves.png` | 3000 × 1350 | 33 | Both panels match the stored binned fits and reported χ² and degrees of freedom. |
| `fig4_robustness.png` | 3000 × 1290 | 32 | Explicit 0 to 90 d centroid window and separate 0 to 60 d sum. |
| `fig5_calibration.png` | 3900 × 1320 | 52 | 35 points, observed horizontal error 2.389 and vertical error 1.491. Correct 683 mas crossing and module labels. Clarify that 14.0 is a local ratio. |

Both Round 1 annotation requests are closed. Literal zero overlap of data marks would be inaccurate. Five pairs of comparison markers in Figure 2 approach within a marker diameter including their outlines. In Figure 5 there are 17 close pairs of simulated markers within one disc diameter. Some Figure 3 model steps coincide by construction. None hides a label or changes the tabulated result. Smaller or hollow markers would make individual points easier to count.

## 8. Live Gate V0

At 07:09 UTC on 22 December 2026, the GitHub compare against [Round 1 main at 7984b8e](https://github.com/macrogrants/skydex/commit/7984b8e8753c79a19205d15d2535bf1fd755c388) was identical, zero ahead and zero behind. The [open PR list](https://github.com/macrogrants/skydex/pulls) contained #2925, #2924, #2923, #2922, #2921, #2796 and #2176. I checked titles, descriptions, filenames and available text patches across 40 file changes. The two supernova candidates concern Roman point sources. No matching claim was found.

The live [December astro-ph index](https://arxiv.org/list/astro-ph/2026-12?show=2000) returned 1,933 titles through 2612.31961, the same endpoint as Round 1. I also screened the [500 most recent entries](https://arxiv.org/list/astro-ph/recent?show=500). The Cassiopeia A hit concerns [central unshocked ejecta](https://arxiv.org/abs/2612.15721). A second echo hit concerns [tidal disruption events](https://arxiv.org/abs/2612.16922). The quick public check detected no new matching F070W/F444W timing measurement. It cannot establish priority over unpublished analyses, unindexed manuscripts, titles without search terms or work outside the screened categories.

## 9. Decision and custody

Certification requires a corrected, versioned prospective specification that passes the boundary cases in §6, removal of the empirical upper-bound claim in §2, and scientific metadata checks that reject the four fresh cases in §1. The July fit, stellar controls and transfer-model caveats need the specific corrections above. A new measurement is unnecessary to repair those issues. The observed asymmetry, measured registration curve and conditional discrimination against the two tested plateau templates remain useful at E1.

I compared the final SHA-256, path and last-write timestamp of every original file to the pre-test inventory. All **58/58** matched. All **57/57** manifest entries verified again. No file in the bundle was written. All replay and simulation work was confined to disposable local copies under `%TEMP%\astra_r2_front64`. The scratch tree was deleted and its absence verified. The only delivered artifact is this local referee report beside the bundle. No proprietary science data were accessed. No file, finding, message or submission was sent externally.

**Box 16 = EXTERNAL_PENDING**  
**signed_or_submitted = false**

VERDICT: ASTRA_NEEDS_FIX
