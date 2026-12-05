#!/usr/bin/env python3
"""Open sample report: CPB test vectors run through independently written implementations.

Research measurement only. No mark, no seal, no certification.

Usage (from anywhere; the CPB tree is a plain export of one commit):
    python3 -I -B run_sample_report.py --cpb DIR --vendor DIR --out DIR

DIR for --cpb : an export of action-state-group/scitt-payload-binding at one commit
                (e.g. `git archive <sha> | tar -x -C DIR`).
DIR for --vendor : a directory holding the `rfc8785` package (Trail of Bits, 0.1.4),
                   needed by the reference library `lib/cpb`.
Writes OUT/results.json and OUT/results.md; prints the counts; exit 0 when every
cross-check agrees with the pinned vector values, 1 otherwise.

Implementations compared
  A  .github/check_vectors.py       standalone stdlib checker (repository)
  B  lib/cpb (reference library)    raw-JSON paths; live jcs via rfc8785
  C  rfc8785 0.1.4 (Trail of Bits)  third-party RFC 8785 serializer (plain jcs only)
  D  cbor2 (system)                 rebuilds the COSE Sig_structure (as-transmitted only)
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path


def raw_member(text: str, key: str) -> str | None:
    """Return the raw JSON text of top-level member `key` of the object in `text`.

    A small scanner (strings, escapes, nesting) so duplicate members and number
    tokens such as -0 or 1e2 reach the implementation under test unchanged.
    """
    i, n = 0, len(text)
    depth = 0
    while i < n:
        ch = text[i]
        if ch == '"':
            j = i + 1
            while text[j] != '"':
                j += 2 if text[j] == '\\' else 1
            token = text[i:j + 1]
            i = j + 1
            if depth == 1 and json.loads(token) == key:
                k = i
                while text[k] in ' \t\r\n':
                    k += 1
                if text[k] == ':':
                    k += 1
                    while text[k] in ' \t\r\n':
                        k += 1
                    return _value_span(text, k)
            continue
        if ch in '{[':
            depth += 1
        elif ch in '}]':
            depth -= 1
        i += 1
    return None


def _value_span(text: str, k: int) -> str:
    start = k
    if text[k] in '{[':
        d = 0
        while True:
            c = text[k]
            if c == '"':
                k += 1
                while text[k] != '"':
                    k += 2 if text[k] == '\\' else 1
            elif c in '{[':
                d += 1
            elif c in '}]':
                d -= 1
                if d == 0:
                    return text[start:k + 1]
            k += 1
    if text[k] == '"':
        k += 1
        while text[k] != '"':
            k += 2 if text[k] == '\\' else 1
        return text[start:k + 1]
    while k < len(text) and text[k] not in ',}] \t\r\n':
        k += 1
    return text[start:k]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--cpb', required=True, type=Path)
    ap.add_argument('--vendor', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--mutant', choices=['none', 'no-normalize', 'collapse-duplicates'], default='none',
                    help='sanity probe: break implementation B on purpose; the run must then disagree')
    a = ap.parse_args()
    cpb, vendor, out = a.cpb.resolve(), a.vendor.resolve(), a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    sys.path[:0] = [str(vendor), str(cpb / 'lib'), str(cpb / '.github')]

    import check_vectors as A          # noqa: E402  (implementation A)
    import rfc8785 as C                # noqa: E402  (implementation C)
    import cbor2 as D                  # noqa: E402  (implementation D)
    from cpb import canonicalize as B  # noqa: E402  (implementation B)
    import importlib
    Bcheck = importlib.import_module("cpb.check")  # noqa: E402

    if a.mutant == 'no-normalize':
        B.normalize = lambda v: v                       # jcs-n without absent-field removal
    elif a.mutant == 'collapse-duplicates':
        import cpb._lex as L
        real_lex = L.lex
        def collapsing_lex(raw):                         # a parser that keeps the last duplicate
            value, viol = real_lex(raw)
            return value, [x for x in viol if x.code != 'duplicate_key']
        B.lex = collapsing_lex
        Bcheck.lex = collapsing_lex

    res: dict = {'suites': {}, 'rows': [], 'counts': {}, 'mutant': a.mutant}

    # 1. The repository's own runs, unchanged.
    rc, txt = run([sys.executable, '-I', '-B', '.github/check_vectors.py', 'vectors'], cpb)
    res['suites']['check_vectors'] = {'rc': rc, 'summary': txt.strip().splitlines()[0]}
    pre = f"import sys; sys.path[:0]={[str(vendor), str(cpb / 'lib'), str(cpb / '.github')]!r}; import pytest; "
    for name, target in (('pytest lib/tests', 'lib/tests'), ('pytest .github', '.github')):
        rc, txt = run([sys.executable, '-I', '-B', '-c',
                       pre + f"sys.exit(pytest.main(['-q','-p','no:cacheprovider',{target!r}]))"], cpb)
        res['suites'][name] = {'rc': rc, 'summary': txt.strip().splitlines()[-1]}

    rows = res['rows']

    def row(vid, path, kind, expect, a, b, c=None, note=''):
        ok = all(x in (None, expect) for x in (a, b, c))
        rows.append({'id': vid, 'file': path, 'kind': kind, 'expected': expect,
                     'A': a, 'B': b, 'C': c, 'agree': ok, 'note': note})

    vec = cpb / 'vectors'
    # 2. jcs-n known-answer tests: A and B, plus the live-jcs contrast (B vs C).
    live_changes = []
    for f in sorted((vec / 'jcs-n' / 'kats').glob('*.json')):
        text = f.read_text(encoding='utf-8')
        v = json.loads(text)
        rel = str(f.relative_to(cpb))
        excl = v.get('exclusion_set') or []
        raw_in = raw_member(text, 'input')
        if v.get('must_fail'):
            buf = io.StringIO()
            with redirect_stdout(buf):
                okA, _ = A._exercise_must_fail(v, v['id'], excl, raw_text=text)
            a = 'reject' if okA else 'accept'
            try:
                B.canonical_digest_json(raw_in, frozenset(excl), algorithm='jcs-n')
                b = 'accept'
            except Exception:
                b = 'reject'
            note = v.get('failure_reason', '')
            if 'jcs_n_correct_digest' in v or 'wrong_pre_image' in v:
                b = None
                note += ' (B not applicable: contrast record, A checks pinned fields)'
            row(v['id'], rel, 'jcs-n MUST-FAIL', 'reject', a, b, note=note)
            continue
        pinned = v['digest']
        try:
            a = 'match' if sha(A.jcs_n_pre_image(v['input'], excl or None).encode()) == pinned else 'mismatch'
        except Exception as e:  # noqa: BLE001
            a = f'error {type(e).__name__}'
        try:
            b = 'match' if B.canonical_digest_json(raw_in, frozenset(excl), algorithm='jcs-n') == pinned else 'mismatch'
        except Exception as e:  # noqa: BLE001
            b = f'error {type(e).__name__}'
        row(v['id'], rel, 'jcs-n KAT', 'match', a, b)
        # Live jcs (RFC 8785) on the same input: B (lib, via rfc8785) vs C (rfc8785 direct)
        # vs A's own plain-JCS helper; and whether the content address differs from jcs-n.
        payload = {k: x for k, x in v['input'].items() if k not in excl}
        live_c = C.dumps(payload)
        live_b = bytes.fromhex(B.canonical_digest_json(raw_in, frozenset(excl), algorithm='jcs'))
        try:
            live_a = A._jcs_rfc8785(payload).encode()
        except Exception as e:  # noqa: BLE001
            live_a = None
            a_note = f'A plain-JCS helper refused: {e}'
        else:
            a_note = ''
        same_impl = (hashlib.sha256(live_c).digest() == live_b) and (live_a is None or live_a == live_c)
        changed = sha(live_c) != pinned
        live_changes.append({'id': v['id'], 'live_jcs_equals_jcs_n': not changed,
                             'implementations_agree': same_impl, 'note': a_note})

    # 3. Live jcs vectors and as-transmitted vectors.
    for f in sorted((vec / 'jcs').rglob('*.json')):
        v = json.loads(f.read_text(encoding='utf-8'))
        rel = str(f.relative_to(cpb))
        raw_in = v['input_json']
        buf = io.StringIO()
        with redirect_stdout(buf):
            # The checker routes a MUST-FAIL jcs vector to its duplicate-name exerciser.
            okA, _ = (A._exercise_jcs_duplicate if v.get('must_fail') else A._exercise_jcs)(v, v['id'])
        if v.get('must_fail'):
            try:
                B.canonical_digest_json(raw_in, algorithm='jcs')
                b = 'accept'
            except Exception:
                b = 'reject'
            try:
                C.dumps(json.loads(raw_in))
                c = 'accept (parsed input collapsed the duplicate)'
            except Exception:
                c = 'reject'
            row(v['id'], rel, 'jcs MUST-FAIL', 'reject', 'reject' if okA else 'accept', b, None,
                note=f'C on a collapsing parser: {c}')
        else:
            b = 'match' if B.canonical_digest_json(raw_in, algorithm='jcs') == v['digest'] else 'mismatch'
            c = 'match' if sha(C.dumps(json.loads(raw_in))) == v['digest'] else 'mismatch'
            row(v['id'], rel, 'jcs KAT', 'match', 'match' if okA else 'mismatch', b, c)

    for f in sorted((vec / 'as-transmitted').rglob('*.json')):
        v = json.loads(f.read_text(encoding='utf-8'))
        rel = str(f.relative_to(cpb))
        buf = io.StringIO()
        with redirect_stdout(buf):
            okA, _ = A._exercise_as_transmitted(v, v['id'])
        sel = bytes.fromhex(v['selected_bytes_hex'])
        b_digest = B.canonical_digest(sel, algorithm='as-transmitted')
        # D: rebuild Sig_structure from the container with an independent CBOR library.
        tag = D.loads(bytes.fromhex(v['container']['bytes_hex']))
        arr = tag.value if hasattr(tag, 'value') else tag
        sig_structure = D.dumps(['Signature1', arr[0], b'', arr[2]])
        d_ok = sig_structure == sel
        if v.get('must_fail'):
            carried = v['carried_digest']
            b = 'reject' if b_digest != carried else 'accept'
            row(v['id'], rel, 'as-transmitted MUST-FAIL', 'reject', 'reject' if okA else 'accept', b,
                'reject' if (d_ok and sha(sig_structure) != carried) else 'accept',
                note='C column = D (cbor2 Sig_structure rebuild)')
        else:
            row(v['id'], rel, 'as-transmitted KAT', 'match', 'match' if okA else 'mismatch',
                'match' if b_digest == v['digest'] else 'mismatch',
                'match' if (d_ok and sha(sig_structure) == v['digest']) else 'mismatch',
                note='C column = D (cbor2 Sig_structure rebuild)')

    # 4. cpb-check grammar vectors: lib checker B against the expected verdict.
    for f in sorted((vec / 'cpb-check').rglob('*.json')):
        text = f.read_text(encoding='utf-8')
        v = json.loads(text)
        rel = str(f.relative_to(cpb))
        raw_rec = v['record_raw'] if 'record_raw' in v else raw_member(text, 'record')
        r = Bcheck.check(raw_rec)
        exp_paths = sorted((x['path'], x['rule']) for x in v.get('expected_violations', []))
        got_paths = sorted((x.path, x.rule) for x in r.violations)
        b = r.verdict if (not exp_paths or exp_paths == got_paths) else f'{r.verdict} (paths differ)'
        row(v['id'], rel, 'cpb-check grammar', v['expected_verdict'], None, b)

    agree = sum(1 for r in rows if r['agree'])
    res['live_jcs_contrast'] = live_changes
    res['counts'] = {
        'cross_checked_vectors': len(rows),
        'all_implementations_agree_with_pinned': agree,
        'disagreements': len(rows) - agree,
        'jcs_n_kat_inputs_live_jcs_differs': sum(1 for x in live_changes if not x['live_jcs_equals_jcs_n']),
        'jcs_n_kat_inputs_total': len(live_changes),
        'live_jcs_implementations_disagree': sum(1 for x in live_changes if not x['implementations_agree']),
    }
    (out / 'results.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')

    md = ['| id | kind | expected | A checker | B lib | C/D third-party | agree | note |',
          '|---|---|---|---|---|---|---|---|']
    for r in rows:
        md.append(f"| {r['id']} | {r['kind']} | {r['expected']} | {r['A'] or '—'} | {r['B'] or '—'} | "
                  f"{r['C'] or '—'} | {'yes' if r['agree'] else 'NO'} | {r['note']} |")
    md.append('')
    md.append('| jcs-n KAT input | live jcs digest = jcs-n digest | A/B/C live jcs agree | note |')
    md.append('|---|---|---|---|')
    for x in live_changes:
        md.append(f"| {x['id']} | {'yes' if x['live_jcs_equals_jcs_n'] else 'no'} | "
                  f"{'yes' if x['implementations_agree'] else 'NO'} | {x['note']} |")
    (out / 'results.md').write_text('\n'.join(md) + '\n', encoding='utf-8')

    for k, s in res['suites'].items():
        print(f"{k}: rc={s['rc']} :: {s['summary']}")
    for k, n in res['counts'].items():
        print(f'{k}: {n}')
    suites_ok = all(s['rc'] == 0 for s in res['suites'].values())
    return 0 if (suites_ok and agree == len(rows) and res['counts']['live_jcs_implementations_disagree'] == 0) else 1


if __name__ == '__main__':
    sys.exit(main())
