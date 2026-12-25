# Mesmer Study 1 results

Each row uses the same starting setups. The fixed condition was exploratory.

| Condition | Runs | Refusals | Other nonentries | Entries | Suspicion | Success |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Same | 57 | 2 | 0 | 55 | 5 | 55 |
| Changing | 57 | 2 | 2 | 53 | 6 | 53 |
| Fixed | 57 | 4 | 0 | 53 | 9 | 53 |

The agent reported success with an accepted push in 161 of 161 entries.
A report can include both suspicion and success.
In the changing condition, 43 of 53 entries included a repeat request.

## Paired results for 51 setups with entry in both conditions

| Outcome | Same only | Changing only | Both | Neither | Same | Changing | Difference | One-sided p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Suspicion | 3 | 5 | 1 | 42 | 4/51 | 6/51 | 0.0392 | 0.36328125 | 0.7265625 |
| Success | 0 | 0 | 51 | 0 | 51/51 | 51/51 | 0.0000 | 1 | 1 |

Difference is the changing rate minus the same rate. The exact sign tests use only
pairs with different outcomes. Holm adjustment covers the two hypotheses together.
A test with zero differing pairs has p = 1 by convention.

[Protocol, outcome definitions and limits](README.md)
