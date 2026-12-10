# Benchmark run: anthropic / claude-haiku-5-5 / suite core

- Solved **20/20** (100%)
- Passed visible tests but failed hidden tests: 0
- Median steps when solved: 5.0
- Mean tokens per task: 7478
- Localisation: on; bug report given: no
- By difficulty: {'easy': '10/10', 'hard': '2/2', 'medium': '8/8'}

| Task | Category | Difficulty | Solved | Hidden tests | Steps | Tokens | Seconds |
|---|---|---|---|---|---|---|---|
| 01_pagination | off-by-one | easy | yes | pass | 5 | 7311 | 5.23 |
| 02_moving_average | off-by-one | easy | yes | pass | 5 | 7252 | 5.04 |
| 03_leap_year | logic | easy | yes | pass | 5 | 6651 | 5.37 |
| 04_merge_intervals | boundary | easy | yes | pass | 5 | 6995 | 5.5 |
| 05_mutable_default | python-gotcha | medium | yes | pass | 5 | 6958 | 5.94 |
| 06_word_count | string-handling | easy | yes | pass | 5 | 6721 | 5.83 |
| 07_binary_search | boundary | medium | yes | pass | 5 | 7027 | 6.18 |
| 08_parse_duration | regex | easy | yes | pass | 5 | 7493 | 5.43 |
| 09_discount_cross_module | cross-module | medium | yes | pass | 7 | 11361 | 6.91 |
| 10_flatten | recursion | easy | yes | pass | 5 | 6684 | 5.72 |
| 11_lru_cache | state | medium | yes | pass | 5 | 7237 | 6.18 |
| 12_retry_swallows_error | error-handling | medium | yes | pass | 5 | 7278 | 5.36 |
| 13_inclusive_days | off-by-one | easy | yes | pass | 5 | 7861 | 5.01 |
| 14_float_ledger | numeric | medium | yes | pass | 5 | 7372 | 6.37 |
| 15_config_merge_aliasing | state | hard | yes | pass | 6 | 8969 | 9.15 |
| 16_top_k | logic | easy | yes | pass | 5 | 6884 | 5.41 |
| 17_csv_quotes | parsing | medium | yes | pass | 5 | 7510 | 6.16 |
| 18_brackets | logic | easy | yes | pass | 5 | 6475 | 4.7 |
| 19_transfer_atomicity | cross-module | hard | yes | pass | 6 | 8410 | 5.9 |
| 20_roman_numerals | logic | medium | yes | pass | 5 | 7112 | 5.65 |
