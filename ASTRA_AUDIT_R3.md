# Cassiopeia A | Luna | Front 64 | Round 3 certification audit

**22 December 2026 UTC** · Wave 8 · Local referee record for [bundle_p2_v3](bundle_p2_v3/REPORT.md)

**Decision | ASTRA_CERTIFIED_P2_EUREKA**

The three certification blockers in the [Round 2 audit](ASTRA_R2_FRONT64_AUDIT.md) are closed for the stated offline test. Across 201,709 selected pixels, all 24 short pairs have the same sign. The data support a weeks-scale time asymmetry in the common Luna footprint. They leave the source light curve and differential dust weighting degenerate. The prospective measurements are pending.

The specified command-line run passed, including **101/101** altered bundles, **10/10** broken evaluators and the intact control. An additional run that forced strict warnings into all subprocesses exposed a nonblocking counting defect in the test harness. The denominator mutant stopped in both environments. Section 2 records the RC 1 result and the reason for distinguishing it from a scientific escape.

## 1. Claims and Scale v1.0

| Falsifiable claim | Final grade | Basis and test |
|---|---|---|
| In the common Luna footprint, F070W fluctuations follow F444W on a scale of weeks. | **A · E1 · [PHYS]** | Quantified, unusual optical/IR evolution, comparable in scope to the scale's TIC 146909530 example. Test the frozen amplitude and ordering in new visits. |
| Early heating followed by scattered supernova light produces this sequence. | **B · E1 · [PHYS]** | Candidate mechanism. A second scattering colour, spectral evolution and spatial constraints on the dust would test the interpretation. |
| The tested prompt-only model and the particular R curves of SN 1999em and SN 2005cs fit the measured response poorly. | **B · E1 · [NULL]** | Conditional model comparison, analogous in scope to a sample-limited null such as G-HAT. Reassess with matched transfer functions and additional visits. |

The [classification scale](../../../DISCOVERY_CLASSIFICATION_SCALE.md) separates impact, evidence and domain. The common sky carries the evidence. Module A alone gives 0.951 ± 1.099 in units of 10⁻³, with different cadence and demeaning. The F200W signs remain opposed. Choices were tuned on Luna, and July is a retrospective check of the same sky. The P2 review establishes local reproducibility. E2, a supernova classification from these data, a unique pulse duration, exclusion of the II-P population and a public priority claim remain unsupported.

## 2. Custody and cold replay

I read the Round 2 decision and checked the full v3 inventory against it. Twenty-four files are new or changed relative to the v2 manifest, including the manifest itself. The 13 raw input files are unchanged. I inspected the report and its template, both result copies, the reference headers, the manifest, the replay, verifier, negative tests and logs, the prospective files, the analysis and archived reduction scripts, and the figures. The source boundary is the aligned, quantized Level 3 cubes and supplied records. No new archive query, raw detector reduction or independent archive authentication was attempted.

| Object | SHA-256 |
|---|---|
| Manifest | `b40ade972f7de4073766d08d919f4f71c878a1b3aa8fbd3da1ed81cf9eecafc5` |
| Both results files | `864ef1c2fa4767e660e02c311121da3857b798c162f9783d3a9b239f917029ce` |
| Amendment 1, prospective/spec.json | `ce1a9e2e126eee8b50b2469c8095749323307b0f1ba52257ad473483321cddcd` |
| Supplied tamper log | `70ecef199145d229e45ca9a833906194e4699923ebb5ed716c30cb74e8d3a42f` |

I made independent file copies under `%TEMP%\astra_r3_front64`. Both cold starts omitted `outputs/`, `figures/`, top-level `results.json` and `REPORT.md`. The unmodified spec is a required input in v3. Each replay regenerated all eight absent files. I compared the actual bytes of all 63 files between 1T, 4T and the supplied version. The 62 payload hashes and manifest agree exactly. No paths were added or lost.

Windows CPython 3.12.0, NumPy 2.3.5, SciPy 1.18.0, Matplotlib 3.10.8 and Pillow 12.0.0. No importable pandas in this interpreter. I used `python -B -W error::RuntimeWarning -W error::DeprecationWarning`, HTTP, HTTPS and ALL proxy values of `http://127.0.0.1:9`, empty NO_PROXY and single-threaded BLAS. The first runs also propagated both warning filters via PYTHONWARNINGS. Times include concurrent local work.

| Entry point | Wall seconds | RC | Stderr | Outcome |
|---|---:|---:|---:|---|
| `run_all.py 1` | 536.48 | 0 | 0 B | Byte exact |
| `run_all.py 4` | 282.66 | 0 | 0 B | Byte exact |
| `verify_bundle.py --threads 4` | 250.33 | 0 | 0 B | PASS, full derivation with no cached results |
| `prospective/rehearse.py` | 50.33 | 0 | 0 B | 31/31, including both CLI cases |
| `prospective/test_build_epoch.py` | 31.05 | 0 | 0 B | 21/21, synthetic FITS in memory, separate local Astropy 8.0.3 environment |
| `tamper_suite.py 3`, warnings inherited | 660.19 | 1 | 0 B | 101/101 altered bundles rejected, intact control accepted, 9/10 evaluator failures credited |
| `tamper_suite.py 6`, strict command-line flags | 496.25 | 0 | 0 B | 101/101 altered bundles rejected, intact control accepted, 10/10 broken evaluators detected |

Both rehearsal logs reproduce after normalizing Windows console line endings. I parsed every JSON document with duplicate-key and nonfinite-value rejection, checked the 6,305 scalar leaves of the results and reproduced all 273 report substitutions. All three exclusion ledgers sum to 1,183,744. The unmodified inputs list 76 distinct SCI digests across 38 paired visits. No o044 or o045 science data enter the analysis.

### Negative-test accounting

The suite has two parts. The first runs the verifier on changed bundles. The second runs the rehearsal against deliberately broken evaluators. Both runs made their own fresh derivation. The run with the specified command-line flags and no additional PYTHONWARNINGS environment variable reproduced `tamper_log.txt` byte for byte. The suite launches children with `-B` alone. Command-line `-W` options on the parent do not propagate automatically.

I isolated the denominator mutation in another copy. It removes the positive-denominator check. One pair then has zero denominator while the sum over two pairs is still positive. In `prospective/evaluate.py:115` the diagnostic mean divides by zero in NumPy. With strict child warnings this stops immediately with RC 1 and a promoted `RuntimeWarning`. With default child filters the next, single-pair group reaches a Python zero division and stops with RC 1 and `ZeroDivisionError`. Neither run of the broken evaluator prints a verdict. The intact evaluator handles the same map with two reasoned `NO VERDICT` results.

`tamper_suite.py:498-500` credits a child returning 1 only when it finds a MISS line or the substring `Error` on stderr. Only the Python exception meets that string test. I reproduced both exits and the strict exit again by passing the warning flags directly to the child. The strict log differs in the denominator line and the 9/10 total. This is a genuine diagnostic defect under inherited filters. It produced no accepted altered bundle and no erroneous decision by the shipped evaluator. A future suite should assert the intended failure at that specific division or record a structured case failure. A generic exception match can also mistake an unrelated crash for a successful test.

## 3. Prospective test | closed

Amendment 1 is dated 2026-12-22. I compared the v2 and v3 specifications. Visits, training epochs, pair windows, inclusive [0.0093, 0.0170] interval, strict long < near ordering and 0.8 minimum coverage are retained. The spec now states separate outcomes and has no overall promotion rule. The grid is a north-up, east-left TAN projection centred on **(350.8625°, 56.8308°)** with 1,088 pixels per side, 0.125 arcsec per pixel and storage step 0.0005 MJy/sr.

Both programs load the JSON bytes directly. Changing only the RA in a disposable spec to 350.863° changed both imported values and triggered the training-grid rejection. Both original training bands agree at full precision. The recomputed clean sky contains 672,362 pixels. The activity mask selects 201,709. The F070W clip is 0.0409996903 and the two rejection margins are 0.222390016 and 0.085990820 MJy/sr.

I cross-checked the bundled schedule against the saved public metadata in [scout/echo_obs.json](scout/echo_obs.json). Each band has the same start MJD as its partner for the upcoming tests. The t002 target and band IDs agree. UTC strings here retain the whole seconds used in the spec. The release entries are scheduled times, subject to actual archive availability.

| Visit | Observed UTC | Scheduled public UTC | Short partners and separations in days | Near | Long |
|---|---|---|---|---|---|
| o044 | 2025-12-28 19:42:15 | 2026-12-29 10:01:20 | o042 28.9742, o043 13.4326 | o043 | o041 42.3738 |
| o045 | 2026-01-13 08:30:23 | 2027-01-13 14:40:09 | o043 28.9660, o044 15.5334 | o044 | o042 44.5076 |

### Independent boundary results

Only public maps and synthetic inputs were used. I built the o044 surrogate from o010, adding 0.0122652 times the last training F444W map to its F070W map. The o045 surrogate uses o012 with the same coefficient on the o010 F444W map. I used zero for missing template values. I rebuilt the training mask, filtering, 13-map mean, clipping, pair sums and decisions independently of the bundled rehearsal. I also exercised the actual CLI and in-process evaluator. The following statistics use units of 10⁻³. A verdict on these fixtures describes software behavior only.

| Fixture | Observed behavior |
|---|---|
| Public July o027, retrospective path | 99.21124% usable. Short 11.59729, arithmetic mean 11.51572, near 10.99518, long 8.75730. PASS / PASS. The future path rejects o027. |
| Complete o044 surrogate | Short 13.00085, mean 13.06781, near 17.40948, long 4.39947. PASS / PASS. |
| Same o044 without added component | Short 7.47513. FAIL / PASS. The two decisions remain separate. |
| Both complete, file order reversed | Identical results to forward order. Synthetic o045 short 12.07776, mean 12.76026, near 22.20789, long 0.85659. PASS / PASS. |
| 161,368 then 161,367 retained | 80.000397% passes both, 79.999901% returns NO VERDICT twice. |
| No finite map or no usable active pixel | NO VERDICT twice. The all-missing CLI run returned 0 with empty stderr, no invalid division. |
| Identical F444W to o043, full coverage | NO VERDICT twice for the zero denominator. |
| o045 without o044 | NO VERDICT twice. |
| o044 at 44.6202%, o045 complete | Both tests suppressed for both visits. |
| 30,000 disjoint missing pixels per map | 85.12709% per visit. Joint support 141,709 / 201,709 = 70.25418%. o044 passes both. o045 gets NO VERDICT twice. I put the holes in opposite bands across visits. |
| Both o044 times +1 d or -8 d | NO VERDICT twice for o044. It cannot serve o045. Both CLI runs exit 0. No substitution of o016. |
| One-band offsets, wrong grid, wrong product, repeated ID | Invalid files are excluded with reasons. A 0.02 d filter mismatch fails even inside the 0.05 d schedule window. |
| Adjacent opposite-sign outliers at (113,638) and (113,639) | The same eight pixels are removed when the filters swap, including (113,640). Both flags use the common finite mask before a single dilation. |

I checked all six visit/window combinations independently, including 72 ineligible group inputs. Missing, duplicate, extra and substituted IDs, wrong half-open window edges, a coverage value just below 0.8, a nonfinite numerator and zero, negative or nonfinite denominators suppressed the ratio. Exact lower time-window edges and 0.8 were accepted. Swapping o016 in for o041 invalidated o044 Test 2 alone. Replacing o042 invalidated o044 Test 1 and o045 Test 2. Replacing o043 invalidated both o044 tests and o045 Test 1. Test 1 accepts both endpoints and rejects the adjacent floats outside. Test 2 rejects equality.

### FITS identity and limits

The builder validates primary and SCI headers, including programme, observation, visit, instrument, target, clear pupil and filter, product name, calibration fields, units, dimensionality, scaling, projection, scale, central containment and paired exposure starts. It stores keys, headers, band times, SCI hashes and map hashes. I ran the shipped o044 in-memory tests and a separate o045 fixture. The latter accepted a consistent pair and rejected 50 changes across both filters and the listing with RC 3, an unavailable record and no call to the SCI array loader. The F070W block rule accepts 12/16 valid samples and drops 11/16.

The evaluator checks the product suffix, timestamps, unit, grid, spec digest, map shape and map digest. It relies on the builder for the original FITS identity. It does not reparse the saved headers or recompute a SCI hash from pixels absent from the epoch file. Removing the saved F070W header alone left the normalized identity check satisfied. A valid three-axis header was rejected cleanly. An internally malformed test header declaring three axes but omitting NAXIS3 raised a KeyError during header traversal before a map was built. The amended builder has only been exercised offline here.

Two numerical display limits merit recording. At 161,367 pixels the reason rounds to "80.000 percent is below 80" although the exact comparison is correct. In binary64 MJD arithmetic, adding exactly 0.01 or 0.05 d to the o044 time gave differences larger than the written limit by about 0.18 or 0.25 microseconds. The check conservatively refused both boundary fixtures. The 0.0099 d inter-band and 0.0499 d schedule controls were accepted and the 0.0101 and 0.0501 d controls refused. Both scheduled inter-band differences are zero. No acceptance threshold was adjusted during the audit.

## 4. P0-1 | Scientific metadata coverage closed

I made four separate copies, changed only the intended JSON payload, recalculated the entire manifest and verified all 62 entries in each copy. I then ran each copy's ordinary `verify_bundle.py --threads 2` with no shared derivation. All returned RC 1, empty stderr and specific validation failures. The verifier ignores the manifest.

| Independent reseal | Rejection evidence |
|---|---|
| All 13 Luna F070W BUNIT records changed to Jy/pixel | 13 unit failures against MJy/sr |
| Only o027 F070W CRVAL1 increased by 0.0005° | Maximum header discrepancy 985.6 mas and a 776 mas detector-axis residual against the usual inter-band offset |
| SN 1999em raw point count set to zero and explosion reference erased | Both point count and reference errors |
| First prior-art count set to zero while retaining 11 hits | Explicit count and retained-length mismatch |

The reference is frozen metadata. Independently projecting the original 38 paired mosaic centres with Astropy gave maximum departures from each field's median offset of 24.85 mas in Luna, 25.69 in Greebo and 29.30 in Maki along either detector axis. All fall below 60 mas. The separate 1 mas tolerance compares a header to the frozen record. These checks do not measure registration from stellar positions. All 76 public product IDs match the saved catalogue. The 28 prior-art rows satisfy the recorded retention rules. I did not repeat a live priority search.

## 5. P0-2 | Delay calibration closed

I rebuilt the mask and pixel time series from the two Luna cubes. The statistic is the sum of xᵢyⱼ minus xⱼyᵢ divided by the sum of (xᵢ minus xⱼ)²/2, with x = F444W, y = F070W and i earlier. For 3 ≤ Δt < 35 d I get **12.97012 × 10⁻³**. All 24 ratios are positive and range from 8.86884 to 18.39446 in units of 10⁻³. They share 12 epochs. The response kernel from a separate least-squares calculation agrees with the stored bins within 4.6 × 10⁻⁹ in absolute response. The centroids over 60, 90 and 105 d are 24.52, 29.19 and 32.32 d.

| Quantity in units of 10⁻³ | Observed, local bootstrap | Prompt simulations, mean and sample SD |
|---|---:|---:|
| Short-pair statistic | 12.970 ± 0.910 | -0.039 ± 0.591 |
| Response sum over 0 to 60 d | 29.016 ± 2.389 | 28.599 ± 1.447 |
| Positive minus negative response over 60 d | 26.083 ± 2.559 | -0.432 ± 1.566 |

The observed response sum is close to the prompt simulations. The temporal asymmetry carries the delay information. No absolute null statistic among the 35 reaches the observation. The largest is 1.38478 × 10⁻³. [Report lines 34 to 36](bundle_p2_v3/REPORT.md#L34-L36) give **0/35** and a conditional rank resolution of **1/36 = 0.02778**. The empirical p < 0.03 assertion is gone, including the former `empirical_p_limit` field. Even a hypothetical independent binomial sample would give a one-sided 95% upper limit of 0.0820 after zero hits in 35. Here the simulations reuse a sky in seven orientations and the procedure was tuned retrospectively.

The largest reported block scatter is 1.49138 × 10⁻³ at 30 arcsec. Subtracting the simulation mean and dividing by the quadrature sum of that scatter and the simulation SD gives **8.10991**. This is correctly described as illustrative. The scatter estimates share a sky. Neither independence nor Gaussian tails have been established. The module ratios are local. No global tail probability or calibrated sigma follows.

The phrase "whatever its strength" at line 25 needs the constant linear response qualification at line 36. For yᵢ = a xᵢ the term cancels at any fixed a. A visit-dependent aᵢ leaves (aⱼ minus aᵢ)xᵢxⱼ before any further processing. The stated restriction to the tested prompt cases controls the interpretation here.

## 6. Remaining Round 2 items

### July and training support

I separately computed the 12-epoch covariance, projected it onto the 13-date design using training-only centring, and applied the same 300 block draws with seed 5 to the forecast and measurement. The four July partners are o009 to o012. There are 130 blocks. The fitted autocovariance timescale is 16.52982 d.

| Covariance in units of 10⁻⁵ | Estimate | Jointly resampled error | Pixels |
|---|---:|---:|---:|
| Forecast | 7.04670 | 0.67236 | 201,709 |
| Observed | 6.92568 | 0.97607 | 200,118 |
| Observed minus forecast | -0.12102 | 0.93708 | Paired resamples |

I repeated the Round 2 sensitivity experiment, setting every 16th row/column intersection of July F070W to 0.5 MJy/sr in a private copy. The training arrays remained byte-identical. Usable July pixels fell to 196,413 and the observation changed to 6.96553 × 10⁻⁵. The forecast, all 300 bootstrap predictions, draw indices, partners and timescale were identical. This closes the selection dependency. The loader decompresses a shared cube before slicing it. The independence holds for the data used in the fit. The report’s description of when July is “opened” is imprecise at the file I/O level.

I reconstructed every fold's second-lowest uncapped brightness after excluding the held epoch, using the wide cube and overflow table. All 12 maps matched. The 11 testable folds passed 11/11 interval checks with primary values 10.61158 to 16.48941 in units of 10⁻³ and 9/9 possible ordering checks. Two folds lacked long partners. The retrospective tuning disclosure is appropriate.

### Instrumental checks and comparison fields

- I reconstructed the spike mask from 69 stellar regions and the 12 training roll angles, excluding the July angle. It retains **47,917** pixels and gives **11.7603 ± 1.7454**, 24/24 positive, in units of 10⁻³.
- I intersected the stellar neighbourhood with the pixels surviving the pre-halo cuts and removed by the halo step. This recovers **97,751** of 133,017 halo exclusions and **9.7846 ± 1.5468**, 22/24 positive. The control mixes real echo and possible stellar residuals. The categorical stellar exclusion has been withdrawn. Cross-convolution changes the measured amplitude to 17.047 ± 1.508.
- The cancellation root from the stored curve is **682.551 mas**. The nearest-membership and all-neighbour support qualifications are present. One sentence at line 75 implies a single support in both directions. Each curve has its own fixed support, 165,780 pixels along and 177,087 across. The transverse curve has no crossing within ±400 mas. The different supports explain the different values at zero.
- The saved metadata confirm Greebo o028 on 14 July 2025 used F070W and F444W. The F200W series begins at o017 on 28 July. Maki includes o031 on 14 July. The opposite F200W short-pair signs, Greebo -6.504 and Maki +12.208 in units of 10⁻³, remain unresolved.

### Transfer, template provenance and competing dust geometries

I recomputed all ten direct template fits and both ±2 d phase perturbations from the 703 stored half-day bins. The maximum absolute χ² difference from the rounded results was below 0.00047. The records attribute the bins to 1,120 measurements. Without the original rows, errors and row-to-source links the catalogue binning cannot be independently established.

| Direct model | χ² / dof |
|---|---:|
| SN 2011fe | 17.09 / 10 |
| SN 1993J | 17.45 / 10 |
| SN 2008ax | 21.33 / 10 |
| SN 1999em | 193.23 / 10 |
| SN 2005cs | 229.62 / 10 |
| Prompt-only bin model | 306.19 / 11 |

I refitted the F444W autocovariance for each 0, 9, 18 and 27 d boxcar width, projected covariance through the actual cadence and fitted both signed and nonnegative amplitudes. All table entries reproduce. SN 1993J at 27 d requires a signed prompt coefficient of -0.013893 and the underlying correlation time reaches the 1 d fit boundary. χ² rises from 31.02 to 137.96 when the prompt amplitude is allowed to stop at zero. At 18 d the corresponding values are 34.77 and 56.55. The 27 d constrained values for SN 2011fe and SN 2008ax are 91.20 and 80.19. The report now describes the signed table as phenomenological. "Nonnegative" is more precise than "positive" for fits at zero.

For a displaced sheet I recover χ² = 138.70 at 24 d and 122.18 at the best tested offset of 20 d. A distributed, nonnegative depth response truncated at 105 d gives **χ² = 9.40053** at shape 2 and scale 17.58259 d. Its prompt and extended coefficients are 0.006673 and 0.029843. The mean is 33.5373 d or 0.03084 pc at the illustrative 85° scattering angle. This shape search was post hoc. Two-band timing cannot distinguish such depth weighting from early heating followed by delayed scattered light. No unique heating duration follows. The report acknowledges the date offsets for SN 1999em and SN 2011dh, the JD convention for SN 2005cs, the discovery proxy for SN 2016gkg and the six dates carried forward.

## 7. Native visual QA

I inspected all five rasters in 35 unscaled lossless tiles, including six for Figure 3 and eight for Figure 5. I verified the tile pixels against the source, traced the drawn text at 300 dpi and matched the regenerated PNG bytes. Across 166 drawn text elements there were zero label collisions, zero out-of-canvas labels and zero U+2013 or U+2014 characters. No marker was clipped.

| Updated figure | Native dimensions | Drawn labels | Numerical and visual check |
|---|---:|---:|---|
| [Figure 3](bundle_p2_v3/figures/fig3_lightcurves.png) | 3000 × 1350 | 33 | Both F070W series, uncertainty bars, six model step curves and χ²/dof labels match. The disfavoured plateau claim is explicitly limited to two curves. |
| [Figure 5](bundle_p2_v3/figures/fig5_calibration.png) | 3900 × 1320 | 52 | 35 prompt trials, measured errors 2.389 and 1.491, both shift curves, the 683 mas crossing and all four module measurements match. The label reads "ratio = value / local bootstrap error, not a significance". |

Some model steps coincide. Seventeen pairs of simulation markers lie within a marker diameter. This affects visual counting, with no label obstruction. The authored prose, rendered text and literal UTF-8 text files contain neither prohibited dash. Decoding the unchanged raw OpenAlex title at `raw_inputs/gate_v0_prior_art.json:371` yields two escaped U+2013 characters from the source title. I preserved that evidence.

## 8. Final custody

The original inventory contains **63 files, 175,645,849 bytes**. All paths, sizes, SHA-256 values, file IDs and last-write timestamps matched the baseline before and after cleanup. All 62 manifest entries verified. I confirmed that the disposable directory `%TEMP%\astra_r3_front64` was absent after cleanup. Only this local audit record was added beside the bundle. No proprietary science pixels were accessed. Nothing was signed, submitted, pushed, uploaded, emailed or otherwise sent externally.

**Box 16 = EXTERNAL_PENDING**  
**signed_or_submitted = false**

VERDICT: ASTRA_CERTIFIED_P2_EUREKA
