# Emulator results

Real Firebase Storage rules run in the local emulator. Synthetic data only.

| Config | Attacker | Listing works | Downloaded via listing | Guess hits | Unique files exposed | Verified files still stored | Owner can read own file |
|---|---|---|---|---|---|---|---|
| A: Legacy open | anonymous | yes | 1000 | 1000/1000 | 1000/1000 | 778 | yes |
| A: Legacy open | signed_up | yes | 1000 | 1000/1000 | 1000/1000 | 778 | yes |
| B: Auth required | anonymous | no | 0 | 0/1000 | 0/1000 | 778 | yes |
| B: Auth required | signed_up | yes | 1000 | 1000/1000 | 1000/1000 | 778 | yes |
| C: Owner-only | anonymous | no | 0 | 0/1000 | 0/1000 | 778 | yes |
| C: Owner-only | signed_up | no | 0 | 0/1000 | 0/1000 | 778 | yes |
| D: Owner-only + retention | anonymous | no | 0 | 0/1000 | 0/1000 | 0 | yes |
| D: Owner-only + retention | signed_up | no | 0 | 0/1000 | 0/1000 | 0 | yes |
