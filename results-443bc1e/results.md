| id | kind | expected | A checker | B lib | C/D third-party | agree | note |
|---|---|---|---|---|---|---|---|
| jcs-n-kat-01 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-02 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-03 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-04 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-05 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-06 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-07 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-08 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-09 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-10 | jcs-n MUST-FAIL | reject | reject | reject | — | yes | float_in_digest_bearing_field |
| jcs-n-kat-11 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-12 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-nfc-contrast-01 | jcs-n MUST-FAIL | reject | reject | — | — | yes | nfc_normalisation_deviation (B not applicable: contrast record, A checks pinned fields) |
| jcs-n-kat-14 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-15 | jcs-n MUST-FAIL | reject | reject | reject | — | yes | float_in_digest_bearing_field |
| jcs-n-kat-16 | jcs-n MUST-FAIL | reject | reject | reject | — | yes | unsafe_integer_in_digest_bearing_field |
| jcs-n-kat-17 | jcs-n MUST-FAIL | reject | reject | reject | — | yes | integer_formatting_divergence |
| jcs-n-kat-18 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-19 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-20 | jcs-n MUST-FAIL | reject | reject | reject | — | yes | representation_mismatch_trailing_newline |
| jcs-n-kat-21 | jcs-n MUST-FAIL | reject | reject | reject | — | yes | representation_mismatch_surrounding_whitespace |
| jcs-n-kat-22 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-23 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-24 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-25 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-26 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-esc-uppercase-contrast | jcs-n MUST-FAIL | reject | reject | — | — | yes | string_escape_uppercase_hex (B not applicable: contrast record, A checks pinned fields) |
| jcs-n-tab-long-form-contrast | jcs-n MUST-FAIL | reject | reject | — | — | yes | string_escape_long_form_for_named_char (B not applicable: contrast record, A checks pinned fields) |
| jcs-n-control-key-escaped-sort-contrast | jcs-n MUST-FAIL | reject | reject | — | — | yes | key_sort_by_escaped_bytes_not_code_units (B not applicable: contrast record, A checks pinned fields) |
| jcs-n-kat-30 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-31 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-32 | jcs-n MUST-FAIL | reject | reject | reject | — | yes | float_in_digest_bearing_field |
| jcs-n-kat-33 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-34 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-35 | jcs-n MUST-FAIL | reject | reject | reject | — | yes | invalid_wire_number_token |
| jcs-n-kat-36 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-n-kat-37 | jcs-n MUST-FAIL | reject | reject | reject | — | yes | duplicate_key |
| jcs-n-kat-38 | jcs-n KAT | match | match | match | — | yes |  |
| jcs-fail-01 | jcs MUST-FAIL | reject | reject | reject | — | yes | C on a collapsing parser: accept (parsed input collapsed the duplicate) |
| jcs-pass-01 | jcs KAT | match | match | match | match | yes |  |
| as-transmitted-fail-01 | as-transmitted MUST-FAIL | reject | reject | reject | reject | yes | C column = D (cbor2 Sig_structure rebuild) |
| as-transmitted-pass-01 | as-transmitted KAT | match | match | match | match | yes | C column = D (cbor2 Sig_structure rebuild) |
| cpb-check-conforming-01 | cpb-check grammar | conforming | — | conforming | — | yes |  |
| cpb-check-conforming-02 | cpb-check grammar | conforming | — | conforming | — | yes |  |
| cpb-check-conforming-03 | cpb-check grammar | conforming | — | conforming | — | yes |  |
| cpb-check-nonconforming-01 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-02 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-03 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-04 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-05 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-06 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-07 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-08 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-09 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-10 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |
| cpb-check-nonconforming-11 | cpb-check grammar | non-conforming | — | non-conforming | — | yes |  |

| jcs-n KAT input | live jcs digest = jcs-n digest | A/B/C live jcs agree | note |
|---|---|---|---|
| jcs-n-kat-01 | yes | yes |  |
| jcs-n-kat-02 | no | yes |  |
| jcs-n-kat-03 | no | yes |  |
| jcs-n-kat-04 | no | yes |  |
| jcs-n-kat-05 | yes | yes |  |
| jcs-n-kat-06 | no | yes |  |
| jcs-n-kat-07 | no | yes |  |
| jcs-n-kat-08 | yes | yes |  |
| jcs-n-kat-09 | yes | yes |  |
| jcs-n-kat-11 | yes | yes |  |
| jcs-n-kat-12 | yes | yes |  |
| jcs-n-kat-14 | no | yes |  |
| jcs-n-kat-18 | yes | yes |  |
| jcs-n-kat-19 | yes | yes |  |
| jcs-n-kat-22 | yes | yes |  |
| jcs-n-kat-23 | yes | yes |  |
| jcs-n-kat-24 | yes | yes |  |
| jcs-n-kat-25 | yes | yes |  |
| jcs-n-kat-26 | yes | yes |  |
| jcs-n-kat-30 | yes | yes |  |
| jcs-n-kat-31 | yes | yes |  |
| jcs-n-kat-33 | yes | yes |  |
| jcs-n-kat-34 | yes | yes |  |
| jcs-n-kat-36 | yes | yes |  |
| jcs-n-kat-38 | yes | yes |  |
