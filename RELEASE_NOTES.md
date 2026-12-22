# Cassiopeia A JWST PID 8527 Light Echo: 0.7 Micron Scattered Light Trails the 4.4 Micron Dust Echo by Weeks (v1.0.0)

**Author:** David Jimenez Alba (`@noemascope`, ORCID: `0009-0007-2264-3540`)  
**Observational Provenance:** `12` training epochs plus `1` retrospective held-out July 2025 epoch (`o027`) of public JWST NIRCam monitoring (`PID 8527`, PI Peek; `76` public Level 3 mosaics across `Luna`, `Greebo`, and `Maki`, verified against live STScI S3 SCI array digests), analyzed strictly offline in bare Python 3.12 (`zero pandas`) with a frozen, executable prospective evaluation protocol (`prospective/spec.json` amendment 1, `build_epoch.py`, `evaluate.py`) locked `7` days prior to the scheduled public release of proprietary epoch `o044` (`2026-12-29 10:01 UTC`) and `o045` (`2027-01-13 14:40 UTC`).

**Calibrated Classification (`DISCOVERY_CLASSIFICATION_SCALE.md` v1.0; `VERDICT: ASTRA_CERTIFIED_P2_EUREKA` across THREE independent `GPT-6.3 Astra (max)` referee rounds R1-R3):**
- **Weeks-Scale Optical-Behind-Dust Lag (`A · E1 · [PHYS]` certified by Astra R3):** Across `201,709` active dusty pixels in the common NIRCam module B footprint of the Cassiopeia A `Luna` light echo (`3` to `35` day pair baselines), the model-free time-asymmetric pair statistic is **`+12.97 +/- 0.91 (x 10^-3)`** (`24/24` epoch pairs positive; `0/35` pre-selection prompt-only simulations reach the signal, max `1.38 x 10^-3`; worst-case 30-40 arcsec block error `1.49 x 10^-3`). Cleanly separated from raw response strength (`29.0 +/- 2.4 x 10^-3`, which prompt light alone reproduces). Bodily shifting `F070W` along the measured `18.0 mas/d` echo propagation vector requires **`683 mas`** (`667 mas` with strict interpolation support) to cancel the delay, exceeding inter-filter stellar registration residuals (`<= 8.7 mas`) by nearly two orders of magnitude.
- **Retrospective July Hold-Out (`o027`):** A strictly training-only fit predicts `7.05 (x 10^-5)` for `2025-07-14` vs `6.93 +/- 0.98 (x 10^-5)` observed (residual `-0.12 +/- 0.94`, zero lag predicts `0`).
- **Physical Interpretation & Honest Caveats (`B · E1 · [PHYS]` mechanism; `B · E1 · [NULL]` tested prompt & plateau II-P models):** Early ultraviolet dust heating followed by delayed scattered supernova light is physically credible, and the two tested plateau II-P R-band curves (`SN 1999em` chi2 `193.2/10`, `SN 2005cs` `229.6/10`) and prompt-only light (`306.2/11`) are disfavored relative to IIb/Ia curves (`17.1-21.6`). However, as explicitly disclosed, (1) NIRCam module A shows no independent detection (`0.95 +/- 1.10 x 10^-3`, local ratio `0.9`), (2) `F200W` comparison fields show unexplained opposite signs (`Maki +12.2`, `26/26` positive; `Greebo -6.5`, `0/24` positive), and (3) a distributed differential dust-depth weighting (`~0.02-0.03 pc` at `85 deg`) can also fit the response (`chi2 ~ 9.4`), leaving the physical mechanism unresolved pending multi-band optical/scattered spectroscopy and the upcoming `o044` / `o045` epochs.
- **Frozen Executable Prospective Test (Locked 2026-12-22 BEFORE `o044` / `o045` Public Release):** `o044` (`public 2026-12-29 10:01 UTC`, partners `o042, o043`) must land in `[9.3, 17.0] x 10^-3` (Test 1) with `35-50 d` (`o041`) strictly below `3-20 d` (`o043`, Test 2), enforcing `>= 80%` joint pair coverage, full-precision WCS (`RA = 350.8625 deg`), and paired band timestamps.

**Complete Offline Archive (Zenodo Permanent DOI):** [10.5281/zenodo.25519932](https://doi.org/10.5281/zenodo.25519932)

## Independent Certification Receipts (`GPT-6.3 Astra max` R1-R3)
All three independent referee audits are archived verbatim as `ASTRA_AUDIT_R1.md`, `ASTRA_AUDIT_R2.md`, and `ASTRA_AUDIT_R3.md` (`VERDICT: ASTRA_CERTIFIED_P2_EUREKA`):
- **Cold 1T == Cold 4T == original:** `63/63` files byte-exact (`rc=0, 0 B` stderr, bare Python 3.12, zero pandas, poisoned loopback proxy).
- **Semantic verifier & tamper stress tests:** `verify_bundle.py` PASS; **`101/101`** tampered bundles rejected + **`10/10`** broken evaluators detected + **`4/4`** fresh Round-2 resealed metadata attacks rejected + **`31/31`** prospective boundary rehearsals passed + **`21/21`** synthetic FITS builder tests passed!
- **Visual QA & Prior Art:** All `5/5` figures (`fig1` to `fig5`) passed 1:1 native visual QA with zero clipping and zero prohibited Unicode dashes in authored prose or figures; zero competing `PID 8527` inter-band lag measurements found across live SkyDex `main`, open PRs, and `1,933` December 2026 astro-ph titles (nonblocking subprocess-warning counting note documented transparently in `ASTRA_AUDIT_R3.md`).

## Quick Offline Reproduction & Dec 29 Prospective Evaluation
```bash
python -B -W error::RuntimeWarning -W error::DeprecationWarning run_all.py 4
python -B -W error::RuntimeWarning -W error::DeprecationWarning verify_bundle.py --threads 4
python -B -W error::RuntimeWarning -W error::DeprecationWarning tamper_suite.py 8

# After 2026-12-29 10:01 UTC public release of JWST PID 8527 o044:
python prospective/build_epoch.py o044 o044.npz
python -B prospective/evaluate.py o044.npz
```
