# Test-vector measurement: Canonical Payload Binding at commit 443bc1e

This repository is a research record. It holds one measurement and the script that made it: the test vectors of the Canonical Payload Binding (CPB) Internet-Draft series for SCITT (Supply Chain Integrity, Transparency and Trust, an IETF working group) at commit `443bc1e` of [`action-state-group/scitt-payload-binding`](https://github.com/action-state-group/scitt-payload-binding), compared with their pinned values. Four implementations take part, but each vector ran in one, two or three of them, never in all four (see below).

It is a research measurement. It is not a certification, a conformity assessment or an audit, and it carries no mark. A passing result says only that the listed implementations produced the pinned values for the listed test vectors on 5 December 2026.

Prepared at Tyche Institute, Tallinn, Estonia. Contact: Anton Sokolov, ORCID [0000-0003-2452-7096](https://orcid.org/0000-0003-2452-7096).

**Disclosure.** Anton Sokolov of Tyche Institute is a co-author of the CPB Internet-Draft and a contributor to the repository under test, including the checker A and the library B named below. This is a measurement by a party to the work under test, not an independent assessment; only C and D are written by others.

## What it found

- The repository's own checker: 58 vectors pass, 5 diverged, 1 informative, 28 without a check, 0 failed. The two test suites: 328 and 112 tests passed.
- Cross-check: all 56 vectors gave their pinned values, with 0 disagreements. 35 vectors ran in A and B; 3 in three implementations (the `jcs` known-answer test in A, B and C; the 2 `as-transmitted` vectors in A, B and D); 18 in one only (4 `jcs-n` contrast records in A, 14 grammar vectors in B). No vector ran in all four. Two deliberately broken variants of the reference library are caught (6 and 4 disagreements), so the cross-check can fail.
- Moving from the withdrawn `jcs-n` to live `jcs` changes the content address for 6 of the 25 known-answer inputs.
- A JSON parser that drops duplicate members, placed in front of an RFC 8785 serializer, accepts an input the specification says must fail. The rejection has to happen on the raw text.

The report gives the details, the limits and the commands: [`REPORT-cpb-443bc1e.md`](REPORT-cpb-443bc1e.md) (also as [PDF](REPORT-cpb-443bc1e.pdf)).

## Implementations compared

- **A** — `.github/check_vectors.py`, the CPB repository's stand-alone checker.
- **B** — `lib/cpb` 0.2.0, the CPB repository's reference library.
- **C** — `rfc8785` 0.1.4 (Trail of Bits), for plain `jcs` only.
- **D** — `cbor2` 6.1.3, to rebuild the COSE `Sig_structure` for the `as-transmitted` vectors.

A and B share authors; C and D are maintained by others. No vendor product was tested.

## Files

| Path | What it is |
|:--|:--|
| `REPORT-cpb-443bc1e.md`, `REPORT-cpb-443bc1e.pdf` | The report: what was measured, results, four findings, limits, how to reproduce. |
| `run_sample_report.py` | The script. It runs the checker, both test suites and the cross-check; `--mutant` breaks the reference library on purpose. |
| `results-443bc1e/results.md`, `results-443bc1e/results.json` | Per-vector results and the `jcs-n` against `jcs` comparison. |
| `results-443bc1e/run-console.txt` | Console output of the main run and the two mutant runs, with times (UTC). |
| `LICENSE` | Apache License 2.0. |

## Reproduce

Python 3.12 with `pytest`, `cbor2` and `rfc8785==0.1.4`:

```
git clone https://github.com/action-state-group/scitt-payload-binding CPB-REPO
git -C CPB-REPO archive 443bc1ea7021a75f21dade54a3c65d7244998966 | (mkdir CPB && tar -x -C CPB)
python3 -I -B run_sample_report.py --cpb CPB --vendor VENDOR --out OUT
```

`VENDOR` is a folder that holds the `rfc8785` package. Exit 0 means every cross-check agreed and every suite passed. The two mutant runs (`--mutant no-normalize`, `--mutant collapse-duplicates`) must exit 1.

## Licence

The script, the report and the results are under the Apache License 2.0. The CPB test vectors are not copied here; they stay in their repository under its BSD-3-Clause licence.

## Corrections

- 5 December 2026, 23:51 UTC: added the disclosure above and in the report (section 1), gave the coverage of each implementation instead of "56 vectors across A, B, C, D", and corrected the time the local mirror was last updated (5 December 2026, 18:44 UTC, not 1 December). The first version of the report PDF (sha256 `442c921608c17805d9039eb2f825b3ffacf34b510fbf31ff8b88d5d36d93eac6`) did not have these corrections.
- 6 December 2026, 00:01 UTC: stated the coverage exactly (35 vectors in A and B; 3 in three implementations; 18 in one only; none in all four) here, in the report (sections 2, 3 and 4) and in the repository description, which had said the vectors were "run through four implementations". The report PDF before this correction had sha256 `08e1b7a76c94a7ab92f784659bf730d62bf18428f5110d4035141c8f0b812c6c`.
