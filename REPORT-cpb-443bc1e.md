# Test-vector measurement: Canonical Payload Binding at commit 443bc1e

Tyche Institute, Tallinn, Estonia. Research note, 5 December 2026.

This is a research measurement. It is not a certification, a conformity assessment or an audit, and it carries no mark. A passing result says only that the listed implementations produced the pinned values for the listed test vectors on the stated date.

## 1. What was measured

- **Specification.** Canonical Payload Binding (CPB), the Internet-Draft series `draft-mih-sokolov-scitt-payload-binding` for SCITT (Supply Chain Integrity, Transparency and Trust, an IETF working group). The repository holds the posted revisions `-00` to `-06` (`spec/README.md`: `-06` posted 25 October 2026); the top-level README links `-03`, and the reference library README cites `-03` for its mechanisms. The vectors carry their own `spec_ref` per file (from `-00` to `-03`).
- **Test vectors and code.** Repository `action-state-group/scitt-payload-binding`, commit `443bc1ea7021a75f21dade54a3c65d7244998966` (3 December 2026, "ci: move pull_request_target workflows to pull_request"), BSD-3-Clause. Taken from the local mirror's `origin/main`, last updated by a fetch on 5 December 2026 at 18:44 UTC. The GitHub API was not consulted during the measurement; afterwards, at 23:25 UTC the same day, GitHub showed this commit in the public repository.
- **Implementations compared.**
  - **A** — `.github/check_vectors.py`, the repository's stand-alone checker (Python standard library only).
  - **B** — `lib/cpb`, the repository's reference library, version 0.2.0, driven through its raw-JSON entry points (`canonical_digest_json`, `canonical_digest`, `cpb.check.check`), so duplicate members and number tokens reach it unchanged.
  - **C** — `rfc8785` 0.1.4 (Trail of Bits), a third-party RFC 8785 serializer, for plain `jcs` only. Files: `rfc8785/__init__.py` sha256 `fa44927a…d154`, `rfc8785/_impl.py` sha256 `c25bc3a0…2cec`; both match the package's own RECORD.
  - **D** — `cbor2` 6.1.3, an independent CBOR library, used to rebuild the COSE `Sig_structure` for the `as-transmitted` vectors.
- **Environment.** Python 3.12.3, pytest 9.1.1, Linux; every interpreter started with `-I -B`.

A and B live in the same repository and share authors; they were written as separate code paths (A carries its own JCS and normalization code). C and D are maintained by others. No vendor product was tested.

**Disclosure.** This measurement was made at Tyche Institute. Anton Sokolov of Tyche Institute is a co-author of the CPB Internet-Draft and a contributor to the repository under test, including A and B. This is a measurement by a party to the work under test, not an independent assessment; only C and D are written by others.

## 2. Results

| Run | Result |
|---|---|
| Repository vector checker A, `vectors/` | 58 pass/exercised, 5 diverged, 1 informative, 28 no-check, **0 failed** (exit 0) |
| Reference library tests, `lib/tests` | **328 passed** |
| Checker self-tests, `.github` | **112 passed** |
| 56 vectors compared with their pinned values: 35 in A and B; 3 in three implementations (the `jcs` KAT in A, B and C; the 2 `as-transmitted` vectors in A, B and D); 18 in one only (4 jcs-n contrast records in A, 14 grammar vectors in B); none in all four | **56 of 56 agree with the pinned values; 0 disagreements** |
| Mutation probe 1: B without absent-field normalization | 6 disagreements (jcs-n KATs 02, 03, 04, 06, 07, 14), exit 1 |
| Mutation probe 2: B with a duplicate-collapsing parser | 4 disagreements (jcs-n-kat-37, jcs-fail-01, cpb-check 09 and 10), exit 1 |

The probes show that the cross-check can fail: a broken implementation is caught by the vectors that target its fault.

Continuity: the same checker at the older commit `11fa7c0` (5 September 2026) still gives 51 pass/exercised, 5 diverged, 1 informative, 27 no-check, 0 failed. Between the two commits 7 vector files were added that the checker exercises (2 `as-transmitted`, 2 `jcs`, 2 `typed-refs/pass`, 1 `typed-refs/fail`), plus 1 grammar vector (`cpb-check/non-conforming/11-unsafe-integer`) that it does not.

Per-vector rows: `results-443bc1e/results.md`; machine-readable: `results-443bc1e/results.json`; console: `results-443bc1e/run-console.txt`.

## 3. Findings

1. **The pinned values reproduce in every implementation that applies.** 25 jcs-n known-answer tests (KATs) match in A and B; 13 jcs-n MUST-FAIL vectors are rejected by A, and the 9 of them that carry an input are also rejected by B (the other 4 are contrast records whose pinned fields A checks); the `jcs` KAT agrees in A, B and C; the `jcs` MUST-FAIL vector is rejected by A and B (C does not apply to it, see finding 3); and the `as-transmitted` pair agrees in A, B and D.
2. **Moving from the withdrawn jcs-n to live jcs changes the content address for 6 of the 25 KAT inputs** (KATs 02, 03, 04, 06, 07, 14): the inputs that carry null, empty-array or empty-object members, which jcs-n removes and RFC 8785 keeps. For the other 19 inputs the two digests are equal. A, B and C produce the same live-jcs bytes for all 25. A record digested under jcs-n before the 18 August 2026 withdrawal therefore cannot be re-verified by recomputing under jcs when it carried such members; this is consistent with the library README, which keeps jcs-n for historical evaluation only.
3. **A collapsing JSON parser in front of an RFC 8785 serializer accepts a MUST-FAIL input.** For `jcs-fail-01` (`{"a":1,"a":2}`), C applied to the output of Python's `json.loads` returns a canonical form, because the duplicate was lost before serialization. A and B reject the raw text. The rejection must happen at the raw-text layer; a serializer alone cannot see it.
4. **Coverage gaps of the vector runner.** Checker A does not exercise 23 vector files beyond its 5 "diverged" ones: the 14 `cpb-check` grammar vectors, 4 `registry` files, 2 `jcs-n/derived-id`, 2 `typed-refs/pass` and 1 `profile-independence/pass`. This measurement adds the 14 grammar vectors through B (14 of 14 verdicts and violation paths as expected). Whether the remaining 9 are exercised in the pytest suites was not checked file by file.

## 4. Limits

- The two implementations in the repository share authors, so agreement between A and B is weaker evidence than agreement between unrelated teams. C covers plain jcs only; D covers the 2 `as-transmitted` vectors only.
- The number of vectors is small: 56 compared with pinned values, 35 of them in A and B, 3 in three implementations, 18 in one only, none in all four. Passing them does not show that an implementation is free of defects.
- The mirror may lag GitHub: it was last updated on 5 December 2026 at 18:44 UTC, and the branch head on GitHub was not compared.

## 5. Reproduce

```
git -C <mirror of scitt-payload-binding> archive 443bc1ea7021a75f21dade54a3c65d7244998966 | tar -x -C CPB
# VENDOR holds the rfc8785 0.1.4 package (PyPI: rfc8785==0.1.4)
python3 -I -B run_sample_report.py --cpb CPB --vendor VENDOR --out OUT
python3 -I -B run_sample_report.py --cpb CPB --vendor VENDOR --out OUT-M1 --mutant no-normalize
python3 -I -B run_sample_report.py --cpb CPB --vendor VENDOR --out OUT-M2 --mutant collapse-duplicates
```

Exit 0 means every cross-check agreed and every suite passed; each mutant run must exit 1.
