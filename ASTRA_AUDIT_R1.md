# ASTRA — Round 1 independent certification audit
**Wave-8 · Front 64 · Cassiopeia A / Luna · 22 December 2026**

## Executive verdict

**The central astronomical signal survives independent reconstruction and adversarial testing.** The current P2 bundle nevertheless has three certification-blocking deficiencies.

The most important independent result is that **a realistic inter-filter astrometric offset cannot explain the observed temporal asymmetry**. I tested this directly against the measured propagation of the echo.

The most serious adverse finding concerns the purported second-module corroboration. When I reconstructed the wider field from the original JWST mosaics and separated the physical NIRCam modules, its significance fell from **2.76σ to 0.81σ**.

| Claim | Calibrated Scale v1.0 | Decision |
|---|---|---|
| F070W trails F444W by weeks in the main Luna footprint | **A · E1 · [PHYS]** | Retain with qualification |
| Early heating followed by delayed scattered optical light | **B · E1 · [PHYS]** | Plausible physical interpretation |
| Rejection of the tested prompt and plateau templates | **B · E1 · [NULL]** | Conditional on the response model |
| Independent second-module confirmation | Unconfirmed | Withdraw |
| P2 certification | **NEEDS FIX** | Three P0 findings |

E2 is premature. The exceptional scientific potential warrants preserving the discovery candidate and correcting the bundle.

---

## 1. Live Gate V0 — Qualified pass

I searched the 2024–2026 arXiv astronomy indices, covering 65,893 monthly title entries, including 2,434 in November 2026 and 1,933 in December through the audit date. I followed relevant candidates into their abstracts and papers.

| Source | Finding |
|---|---|
| arXiv | No matching published PID 8527 inter-band lag measurement found |
| OpenAlex | Relevant DOI records checked. Broader live searches encountered HTTP 429 quota limits |
| Zenodo | Related December 2026 record concerns stellar proper motion |
| JWST 8527 and 5451 | Closely related programme and conference work exists |
| SkyDex | No corresponding finding detected in live main or the open PRs examined |

The closest priority risks are the [PID 8527 programme](https://www.stsci.edu/jwst-program-info/download/jwst/pdf/8527/), [PID 5451](https://www.stsci.edu/jwst-program-info/download/jwst/pdf/5451/), [Jencson et al.](https://baas.aas.org/pub/2025n2i174p07/release/1), and Angulo's [shock-breakout modelling work](https://conference.ipac.caltech.edu/rapid-hotwiring2026/abstracts/). Related work is also identified as in preparation in [arXiv:2602.02691](https://arxiv.org/pdf/2602.02691#page=16).

I examined the recent [2611.41542](https://arxiv.org/abs/2611.41542) and [2612.15721](https://arxiv.org/abs/2612.15721) candidates and the [December Zenodo record](https://zenodo.org/records/25263897).

For [SkyDex main](https://github.com/macrogrants/skydex/tree/7984b8e8753c79a19205d15d2535bf1fd755c388/findings), I inspected the repository and 29 distinct PR heads across successive live snapshots. Both open PRs at the final refresh were covered.

**Priority conclusion:** No matching public measurement found. The OpenAlex limitation and active programme-team research prevent an unconditional priority guarantee.

## 2. Cold offline reproducibility — PASS

I reviewed the classification scale, forensic playbook, complete bundle core, provenance, numerical inputs, scripts, critique, manifest and figures.

Both cold replays started from disposable copies with generated outputs removed. I used bare CPython 3.12.0, confirmed pandas was absent, enabled both requested warning exceptions and configured the loopback dead proxy.

| Test | Runtime | RC | Stderr | Result |
|---|---:|---:|---:|---|
| Cold 1T | 75.4 s | 0 | 0 B | 47/47 exact |
| Cold 4T | 38.6 s | 0 | 0 B | 47/47 exact |
| Shipped verifier | 16.3 s | 0 | 0 B | PASS |
| Shipped tamper suite | 360.1 s | 0 | 0 B | 49/49 rejected |

All regenerated scientific products and four PNGs were byte-identical.

### P0-1 — Semantic verification remains incomplete

I independently constructed 14 resealed test cases, updating checksums and synchronized report values where applicable.

**Twelve scientifically invalid mutations passed the verifier.**

Examples include:

- Changing 24/24 positive pairs to 23/24 with a negative minimum.
- Halving the bootstrap error and inflating 10.93σ to 21.85σ.
- Changing the cancellation displacement to 5 mas.
- Altering the held-out prediction and future observation date.
- Changing the WCS centre and doubling the pixel scale.
- Moving the held-out short-filter timestamp four days.
- Replacing Figure 3 with Figure 2.
- Corrupting the epoch-pair identifiers.

The two positive-control mutations were rejected correctly.

The report already acknowledges some verifier limitations. Nevertheless, the shipped 49/49 result materially overstates the coverage of scientific invariants.

**Required correction:** Bind the derived uncertainties, temporal identities, WCS, control measurements and figure identities to independently recomputed quantities.

---

## 3. Independent JWST reconstruction — PASS

I went beyond metadata spot-checking.

| Independent check | Result |
|---|---|
| Bundled mosaic metadata against live archive | 74/74 consistent |
| Original Luna SCI arrays downloaded from STScI S3 | 26/26 SHA-256 matches |
| Independent WCS reprojection and quantization | **0 differing pixels** |
| Compared aligned samples | 30,777,344 |
| Individual Level-2 calibrated frames checked | 8 |
| Level-2 versus Level-3 stellar centroid residuals | 0.90–4.60 mas |

The dates, filter assignments, orientation and principal footprint are consistent with the [JWST archive](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html).

I verified individual TAN-SIP distortion solutions at two visits across both modules. This was an upstream calibration spot-check, without a complete independent JWST pipeline reduction or detector-level DQ reconstruction.

### Critical astrometric challenge

I measured the moving F444W structure independently using masked spatial cross-correlation, then projected the inter-filter stellar registration residuals onto the measured propagation direction.

| Quantity | Independent result |
|---|---:|
| Apparent echo propagation | 17.12 mas/day |
| Direction | Southwest |
| Displacement corresponding to 24 days | **411 mas** |
| Equivalent aligned-grid displacement | 3.29 pixels |
| Persistent dual-filter stars | 102 |
| Maximum fitted central offset along propagation | 8.70 mas |
| Equivalent apparent delay | **0.51 day** |

An independent affine registration correction changed the matched-pixel antisymmetry statistic from 13.273 to 13.467, in units of \(10^{-3}\).

Injecting a prompt signal displaced by ±5 mas produced an absolute statistic no greater than 0.239, against 14.422 measured on the same restricted support.

**The small-registration-offset explanation fails decisively in these tests.**

However, I found an error in the report's quoted 1,350 mas cancellation displacement. Directly translating the real short-filter cube along the propagation vector produces a zero crossing around **625–656 mas** on fixed support. The published estimate extrapolates a local derivative far beyond its reliable range.

This correction preserves a substantial astrometric safety margin.

### PSF, masks and diffraction

The common 0.125″ grid does not provide complete PSF matching. I independently tested empirical stellar PSF cross-convolution and stronger masking.

| Variant | Antisymmetry × 1,000 | Positive pairs |
|---|---:|---:|
| Original | 12.961 | 24/24 |
| Restored unclipped bright-source mask | 12.970 | 24/24 |
| Halos excluded before high-pass filtering | 12.977 | 24/24 |
| Empirical PSF matching and expanded mask | 15.787 | 24/24 |
| Extreme 10″ bright-star exclusion and PSF matching | 9.014 | 21/24 |

The extreme test retains only 23,056 pixels.

The signal survives reasonable alternatives. Two implementation details need correction. The bright-source threshold above 30 is unreachable after clipping to 16, and halo pixels enter the high-pass calculation despite the prose describing earlier exclusion.

Explicit roll-dependent diffraction-spike masking remains desirable.

---

## 4. Statistical audit

### Central measurement reproduced

| Quantity | Independent result |
|---|---:|
| Selected Luna pixels | 216,641 |
| Positive short-baseline pairs | **24/24** |
| Individual pair range × 1,000 | 9.289–17.034 |
| Aggregate antisymmetry × 1,000 | **12.961 ± 0.915** |
| Leave-one-epoch-out range × 1,000 | 12.229–13.223 |
| Integrated 0–60 day response × 1,000 | 28.459 ± 2.605 |
| Conditional bootstrap ratio | 10.926σ |

Across independently refitted 10–40″ spatial block sizes, the antisymmetry uncertainty ranged from 0.827 to 1.449 in the same units. The temporal ordering remains strong.

### P0-2 — The 10.9σ interpretation is overstated

The quoted number measures the integrated recovered response relative to its conditional spatial-bootstrap uncertainty.

A prompt-only injected response of amplitude 0.04 produces an integrated 0–60 day value of **16.852 × 10⁻³** through the same inversion.

Consequently, 10.9σ cannot serve as the calibrated significance of a nonzero physical delay.

The centroid also depends appreciably on the integration window.

| Window | Recovered centroid |
|---|---:|
| 0–60 days | 24.79 d |
| 0–90 days | 30.12 d |
| 0–105 days | 30.94 d |

The central conclusion should be phrased as a strong temporal asymmetry consistent with a delay of several weeks. An exact 24-day physical lag and the categorical absence of any leading component exceed the evidence.

**Required correction:** Calibrate the lag-specific statistic against matched prompt-only simulations, including selection, covariance estimation, registration, PSF and temporal sampling.

### Sky shifts and zero-delay injections

- I regenerated all 60 sky shifts. **0/60 exceedances** was reproduced, with maximum integrated response 8.281 × 10⁻³.
- Shifted supports contain 104,316–161,021 pixels, versus 216,641 for the target.
- The nominal finite-simulation resolution is 1/61 under exchangeability assumptions. These shifts cannot empirically establish a 10.9σ tail.
- All four shipped prompt injections reproduced the reported small antisymmetries.

There is an important algebraic limitation. Adding \(y_i=\alpha x_i\) after selection cancels identically from the antisymmetric numerator. The shipped injections therefore reproduce the noise-only result.

I repeated the experiment before selection and clipping, eliminating wraparound. The four independent results were −0.373, +0.301, −0.031 and +1.560 × 10⁻³. These support the central finding, while leaving the significance calibration unfinished.

### July 14 held-out epoch

The published prediction reproduces, although its implementation reselects pixels and refits the autocorrelation using the held-out epoch.

| Test | Predicted × 10⁵ | Observed × 10⁵ |
|---|---:|---:|
| Shipped | 6.525 | 6.954 |
| Independently frozen training selection and autocorrelation | **6.373** | **6.180** |

The stricter prediction succeeds. Its joint-bootstrap residual uncertainty is approximately 1.066 × 10⁻⁵.

This is meaningful temporal validation with shared sky and partner epochs.

---

## 5. P0-3 — The second-module result is misidentified

This is the most consequential new forensic finding.

I reconstructed the wider 3,280 × 3,280 grid from all 24 original training mosaics, identified the physical module footprints and independently reproduced the outer calculation. All 24 pair pixel counts matched exactly.

The implementation in `scripts/as_run/outer3.py` selects sky outside the dilated common footprint. That selection includes substantial sky from the primary module itself.

| Actual component | Weight | Statistic × 1,000 | Significance |
|---|---:|---:|---:|
| Primary common footprint | — | 12.202 ± 0.895 | 13.63σ |
| Published pooled outer region | 100% | 3.016 ± 1.094 | 2.76σ |
| Primary module B edges | 59.42% | 4.467 ± 1.629 | 2.74σ |
| Genuine second module A | 40.57% | **0.899 ± 1.111** | **0.81σ** |
| Exclusively module A throughout | — | 0.951 ± 1.104 | 0.86σ |

The genuine second module has 17/24 positive pairs.

**There is presently no significant independent second-module replication.** The pooled outer measurement remains valid as a neighbouring-sky diagnostic. Sparse temporal coverage and mean removal may attenuate the second-module signal, so its nondetection also does not establish a contradiction.

The report and critique must distinguish these populations and bundle sufficient module-resolved evidence.

## 6. Comparison fields and physical interpretation

### F200W

I retrieved the omitted 14 July Maki observation independently. Its active-footprint overlap exceeds 99.96%. It is a usable additional epoch, contrary to the report's explanation.

| Field | Positive pairs | Statistic × 1,000 |
|---|---:|---:|
| Maki, original | 24/24 | +12.075 |
| Maki, including July 14 | **26/26** | **+12.170 ± 2.089** |
| Greebo | 0/24 | −7.475 ± 1.3 |

The opposing signs remain unresolved. Neither comparison field qualifies as a clean matched null.

### Radiative transfer and supernova light curves

Independent forward modelling with alternative early-heating widths between 0 and 27 days preserves the qualitative preference.

- SN 1993J, SN 2008ax and SN 2011fe remain viable.
- The tested SN 1999em and SN 2005cs plateau models remain strongly disfavoured.
- A purely prompt response remains a poor fit.
- The recovered curve cannot independently distinguish IIb from Ia.

Ordinary grain cooling is an implausible explanation for a weeks-long optical delay. Relevant grain-cooling estimates are seconds to minutes, and delayed thermal emission would have the opposite ordering. See [Kim et al.](https://arxiv.org/pdf/0801.3267#page=19) and [Vogt et al.](https://arxiv.org/abs/1203.1646).

Differential illumination and wavelength-dependent dust weighting remain serious alternatives. At an illustrative scattering angle near 85°, 24 days corresponds to approximately 0.022 pc of differential line-of-sight depth. Such structure is physically plausible. The brightness split does not eliminate coherent depth weighting.

The [light-echo geometry analysis of Rest et al.](https://arxiv.org/abs/1004.3783) is directly relevant here.

**Physical conclusion:** Early ultraviolet heating is credible. The data do not uniquely identify shock breakout, determine its duration or establish a universal exclusion of plateau supernovae.

---

## 7. Native 1:1 visual QA — PASS

I inspected all four PNGs at native resolution, including tiled inspection, numerical correspondence and rendered text bounds.

| Figure | Native resolution | QA |
|---|---:|---|
| `fig1_echo_movie.png` | 3000 × 2130 | PASS |
| `fig2_response.png` | 3000 × 1290 | PASS |
| `fig3_lightcurves.png` | 3000 × 1350 | PASS |
| `fig4_robustness.png` | 3000 × 1290 | PASS |

All 110 rendered text elements passed bounds checks. No material clipping, overlap or numerical transcription discrepancy was found.

**U+2013 and U+2014 occurrences in rendered labels: 0.**

Minor recommendations are to identify the horizontal plotting jitter in Figure 2 and explicitly label the centroid integration window in Figure 4.

## 8. Frozen prospective prediction

Archive metadata confirms that the relevant observations remain exclusive at this audit date. See the [PID 8527 visit schedule](https://www.stsci.edu/jwst-program-info/visits/?program=8527).

| Observation | Expected public release UTC | Short-baseline partners |
|---|---|---|
| 2025-12-28 · o044 | 2026-12-29 10:01 | o043, o042 |
| 2026-01-13 · o045 | 2027-01-13 14:40 | o044, o043 |

The proposed prediction is genuinely falsifiable.

- Expected short-baseline statistic near **13 × 10⁻³**.
- Failure outside **9.3–17.0 × 10⁻³**.
- The 35–50 day statistic must remain below the 3–20 day statistic.

Before release, freeze the executable treatment of coverage, clipping, mask selection, temporal means, July inclusion and pair aggregation. In particular, specify whether the prediction uses the arithmetic mean of pair ratios or the ratio of summed numerators and denominators.

No result from these proprietary epochs was used.

---

## 9. Required remediation

| Priority | Finding | Required action |
|---|---|---|
| **P0** | Semantic verifier accepts 12 invalid independent cases | Recompute and enforce scientific invariants |
| **P0** | 10.9σ incorrectly usable as lag significance | Separate response detection from calibrated delay testing |
| **P0** | Pooled outer footprint described as second module | Correct interpretation and provide module-resolved reconstruction |
| **P1** | 1,350 mas cancellation estimate | Replace with measured directional translation curve |
| **P1** | Held-out selection leakage | Adopt the independently successful frozen protocol |
| **P1** | PSF and source-mask implementation | Correct clipping and filtering order, add instrumental controls |
| **P1** | Omitted Maki observation | Include o031 and correct provenance narrative |
| **P1** | Physical template assumptions | Document template provenance and broaden radiative-transfer rivals |
| **P1** | Prospective prediction ambiguity | Freeze executable evaluation before release |
| Minor | Figure annotations | Clarify jitter and centroid window |

## Final certification record

The original bundle remains intact. I verified all **48 original files** against the untouched audit copy.

- Manifest SHA-256 `7f729e40b6e6ade18ff8ac4d12022acabdfdb801640b0307cbc431f905b6eff8`
- `%TEMP%\astra_r1_front64` deleted and absence verified.
- No submission, push, upload or email performed.
- **Box 16 = EXTERNAL_PENDING**
- **signed_or_submitted = false**

The discovery candidate deserves continued **A · E1 · [PHYS]** standing. Its central signal is independently reproducible, physically interesting and robust against the most concerning astrometric rival. Certification must await correction of the three P0 deficiencies.

VERDICT: ASTRA_NEEDS_FIX