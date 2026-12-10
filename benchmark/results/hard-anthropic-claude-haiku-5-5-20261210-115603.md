# Benchmark run: anthropic / claude-haiku-5-5 / suite hard

- Solved **11/12** (92%)
- Passed visible tests but failed hidden tests: 1
- Median steps when solved: 6
- Mean tokens per task: 10130
- Localisation: on; bug report given: no
- By difficulty: {'hard': '11/12'}

| Task | Category | Difficulty | Solved | Hidden tests | Steps | Tokens | Seconds |
|---|---|---|---|---|---|---|---|
| h01_misleading_price_parse | misleading-traceback | hard | no | fail | 7 | 9635 | 6.31 |
| h02_two_bugs_template | two-bugs | hard | yes | pass | 6 | 12593 | 9.17 |
| h03_issue_only_slugify | issue-only | hard | yes | pass | 6 | 12313 | 9.27 |
| h04_issue_only_cursor_ties | issue-only | hard | yes | pass | 8 | 11912 | 10.43 |
| h05_performance_dedupe | performance | hard | yes | pass | 5 | 7236 | 10.13 |
| h06_large_project_decoy | large-project | hard | yes | pass | 8 | 9484 | 6.76 |
| h07_timezone_misleading | misleading-traceback | hard | yes | pass | 6 | 10474 | 7.97 |
| h08_cache_invalidation | state | hard | yes | pass | 6 | 8220 | 7.36 |
| h09_chunk_checksum | misleading-traceback | hard | yes | pass | 6 | 7679 | 5.38 |
| h10_spec_parse_bool | spec-from-docstring | hard | yes | pass | 5 | 10241 | 6.64 |
| h11_shared_class_state | state | hard | yes | pass | 5 | 9021 | 6.94 |
| h12_two_bugs_currency | two-bugs | hard | yes | pass | 8 | 12758 | 9.6 |
