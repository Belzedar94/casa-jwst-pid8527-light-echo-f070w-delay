# Internal critique (round 1, kept as history)

This review and its answers refer to the round 1 bundle. Three of its statements were later corrected by the external audit and are answered in section 9 of `REPORT.md`: the "outer module" is mostly the edge of the primary module, the 1350 mas shift was an extrapolation, and the 10.9 sigma measures the response, not the delay. Scripts of this review are in `referee_r1/`.

One fresh adversarial referee (a separate model instance given only the bundle) reviewed the version of 2026-12-22 before sealing. Its scripts and outputs are in `referee_r1/`. The review is quoted in full after our answers. Line numbers in it refer to the reviewed version.

## Answers

| Finding | Decision | What changed |
|---|---|---|
| 1 (P1) template ranking | Accepted | Claim withdrawn. Fits now use all covered bins, free prompt light and the bootstrap covariance. Only plateau shapes and no lag are disfavoured; class B, E1 |
| 2 no lag rival | Accepted | Rival is now prompt light split over the two bins next to zero; the -15 to 0 day bin is in the table |
| 3 title and mechanism | Accepted | Title and section 1 reworded; breakout and early ultraviolet light are not separated |
| 4 pair statistic and static light | Accepted, with a consequence | Each pixel's mean is now removed. The outer Luna signal fell from 6.3 +- 1.7 to 3.0 +- 1.1 (x 0.001), so the claim that other dust agrees was withdrawn and is now weakness 1. Pixels of that sky are still not bundled |
| 5 F200W anomaly | Accepted | Model free values, shift test and an order of magnitude expectation at 2 microns added. The anomaly remains unexplained |
| 6 significance | Accepted | Bootstrap value quoted (10.9 sigma); ringing from injections stated |
| 7 class | Accepted | Lowered to A, E1 |
| 8 predictions | Accepted | Two sided interval and a lag dependence are frozen |
| 9 held out epoch | Accepted in wording | Called held out in time, not independent sky. The kernel uncertainty is not propagated into the prediction |
| 10 mean lag | Accepted | Called a window dependent centroid |
| 11 verifier scope | Accepted | Stated in the verifier and in section 9 |
| 12 prior art | No change needed | |

Before this review our own verifier found that mask thresholds lay exactly on the storage grid, so ties were decided by rounding. They were moved off the grid. The referee saw the corrected version.

These answers were not sent back to the referee for a second round.

## Review as received

**Verdict: major revision.** The Luna delay is real; I could not break it. Claim 2 (extended envelope type IIb preferred) does not survive the report's own two part model. The title also states a mechanism the data do not isolate.

My scripts and outputs are in `referee_r1/` (`t1.py` to `t4.py`, `o1_*.txt`, `o2_*.txt`). Values are x 0.001 unless noted.

## Tests the main claim survived

- **Reproduction:** kernel, ledger and two part values reproduced; `verify_bundle.py` passes.
- **Model free asymmetry:** any zero lag linear relation gives a symmetric covariance in expectation, even after demeaning. Luna's antisymmetry is 9.8 +- 0.9 at 3 to 20 d and 12.4 +- 1.0 at 20 to 35 d (11 and 13 sigma by block bootstrap). It needs no autocovariance model. Swapping filters flips its sign by construction, so that is not an independent test.
- **Zero lag injection** (scaled F444W plus F070W from shifted sky): antisymmetry 0.4 +- 0.6, trailing part 1.8, against 31.7 observed. A 0.8 pixel blur changes nothing (0.5 +- 0.6).
- **Known lag injections:** 10, 20 and 40 d peak in the correct bins. Peak amplitudes are 8 to 34 percent high, with ringing up to 8.
- **Registration:** the star offset between filters in Luna is 0.3 and 2.0 mas. Moving F070W by 0.25 pixel changes the antisymmetry (11.0) by at most 0.5. Even 3 pixels (375 mas) leaves it at 4.2 or more.
- **Time consistency:** all 24 main footprint epoch pairs are positive (7.0 to 19.1).

## Findings

**1. P1, claim 2 only: the template ranking collapses once prompt light is included.**
- `REPORT.md` line 25 finds a prompt part of 5.9 +- 0.9. The template fit (`analyze.py` lines 219 to 229) omits it and drops the -15 to 0 d bin.
- A pure zero lag signal splits equally between the -15 to 0 and 0 to 15 bins, so prompt light contaminates the first light curve point.
- Refit on all 12 bins with a prompt term and bootstrap covariance:

| Template | chi2 / dof |
|---|---|
| SN 2011fe (Ia) | 8.1/10 |
| SN 1993J | 11.6/10 |
| SN 2013df | 12.0/7 |
| SN 2008ax (compact) | 14.2/10 |
| SN 2011dh | 16.0/10 |
| SN 2016gkg | 19.1/10 |
| SN 1994I | 46.3/8 |
| SN 2013ej | 63.9/10 |
| SN 1999em | 207/10 |
| SN 2005cs | 236/10 |

- Fitting the 12 x 12 covariance directly, compact SN 2008ax beats SN 1993J in 94 percent of bootstraps.
- **Fix:** withdraw claim 2 and "time domain match" (line 69). Supported wording: "plateau light curves are disfavoured; IIb and Ia shapes are not separated." Class at most B, E1.

**2. P2: the "no lag" rival is misspecified.** It uses only the 0 to 15 d bin (`analyze.py` line 230). The correct zero lag kernel over 12 bins gives chi2 about 275 for 11 dof, so the conclusion strengthens. Replace the row, and add the omitted -15 to 0 d value (2.2) to the section 2 table. "Switches on at zero lag" is too sharp for 15 d bins.

**3. P2: the title overreaches.** The kernel is measured relative to F444W, whose pulse is limited only indicatively to about 27 d. This cannot separate shock breakout (hours) from cooling or early ultraviolet light (days). Line 79 also admits luminescence is not excluded. **Fix:** "0.7 micron light trails the 4.4 micron echo by weeks, as expected if early ultraviolet light heated the dust." Change "it agrees" (line 41) to "is consistent with".

**4. P2: the pair statistic is not "immune to static sources" (line 31).** For static short wave light S, x0\*y1 - x1\*y0 leaves (x0 - x1)\*S. In my main footprint version, 14.8 splits into 12.5 real, 1.2 static F070W and 1.1 static F444W. The outer result (6.3 +- 1.7) could carry similar leakage. Only block sums are bundled, so nobody can check it offline. **Fix:** delete "immune", subtract epoch means or use triplets, and bundle the outer cubes or call the result uncheckable.

**5. P2: the F200W anomaly is under diagnosed.**
- The model free antisymmetry is significant in both fields: Maki +10.6 +- 2.1, Greebo -7.0 +- 1.3 at 3 to 20 d.
- The F200W statistic is very sensitive to position. A 0.17 pixel (21 mas) shift nulls Greebo; Maki needs roughly 50 to 80 mas.
- Measured star offsets are only about 4 mas, so simple registration does not explain either field.
- Luna is insensitive to such shifts, so line 103's "additive error of that size could" is too pessimistic for registration errors.
- Scattered light should also trail at 2 microns, where extinction is lower. Greebo's -6.5 +- 2.5 needs a quantitative expectation.
- **Fix:** add the shift test and an extinction and albedo estimate.

**6. P2: the headline significance uses the more favourable error.** 13.3 sigma uses the sky shift scatter; the block bootstrap gives 10.9 (28.5 +- 2.6). Sixty shifts alone support only p of about 1/61. Quote "about 11 sigma by bootstrap; none of 60 shifts comes close". Add a systematic of about 2 to 3 per bin: zero lag injections ring at that level in Luna.

**7. P2: class S is not argued.** The scale (section 2, steps 2 and 3) requires an explicit anchor comparison and a named reference or prediction that changes. The report gives neither, and ties go to the lower class. Use `A · E1 · [PHYS]` unless this is supplied. E1 is correct.

**8. P2: the predictions are lenient.** Every existing main footprint pair exceeds the failure threshold of 5, and Maki F200W (13.3) would pass too. The test checks repeatability, not mechanism. Freeze an interval (for example 10 to 20) and a predicted lag dependence.

**9. P3: held out epoch.** It is a good test: zero lag predicts 0, and 6.95 +- 0.90 is observed. It shares sky and four partner epochs with the training set, so call it "held out in time, not independent sky". Include the kernel uncertainty.

**10. P3: mean lag.** The 30.1 d value uses only 0 to 90 d and mixes prompt with trailing light. Label it a windowed centroid, not a physical delay.

**11. P3: verifier scope.** `verify_bundle.py` does not recompute the null draws or bootstrap errors. State this.

**12. P3: prior art.** The wording is suitably cautious; keep it.

## Not checked

- Original mosaics, hashes, public release dates, and the literature or prior art searches (offline).
- Outer module pixels, template photometry and explosion dates.
- The flash length estimate, PID 5451, and `tamper_suite.py`.
- A physical radiative transfer model. My 2 micron expectation is qualitative.
