# Benchmark run: anthropic / claude-sonnet-5-5 / suite hard

- Solved **12/12** (100%)
- Passed visible tests but failed hidden tests: 0
- Median steps when solved: 6.0
- Mean tokens per task: 9014
- Localisation: off; bug report given: no
- By difficulty: {'hard': '12/12'}

| Task | Category | Difficulty | Solved | Hidden tests | Steps | Tokens | Seconds |
|---|---|---|---|---|---|---|---|
| h01_misleading_price_parse | misleading-traceback | hard | yes | pass | 7 | 9210 | 7.6 |
| h02_two_bugs_template | two-bugs | hard | yes | pass | 6 | 8488 | 8.16 |
| h03_issue_only_slugify | issue-only | hard | yes | pass | 7 | 7061 | 8.24 |
| h04_issue_only_cursor_ties | issue-only | hard | yes | pass | 6 | 7575 | 10.74 |
| h05_performance_dedupe | performance | hard | yes | pass | 5 | 6897 | 9.48 |
| h06_large_project_decoy | large-project | hard | yes | pass | 10 | 16185 | 10.25 |
| h07_timezone_misleading | misleading-traceback | hard | yes | pass | 7 | 13214 | 7.7 |
| h08_cache_invalidation | state | hard | yes | pass | 6 | 7952 | 6.79 |
| h09_chunk_checksum | misleading-traceback | hard | yes | pass | 6 | 7337 | 5.49 |
| h10_spec_parse_bool | spec-from-docstring | hard | yes | pass | 5 | 7267 | 5.7 |
| h11_shared_class_state | state | hard | yes | pass | 5 | 8689 | 8.01 |
| h12_two_bugs_currency | two-bugs | hard | yes | pass | 7 | 8290 | 8.08 |
