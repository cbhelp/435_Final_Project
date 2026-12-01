"""Turn results/emulator_rows.jsonl into results/emulator_results.md."""

import json

NAMES = {"A": "A: Legacy open", "B": "B: Auth required",
         "C": "C: Owner-only", "D": "D: Owner-only + retention"}

rows = [json.loads(line) for line in open("results/emulator_rows.jsonl")]
lines = [
    "| Config | Attacker | Listing works | Downloaded via listing | Guess hits "
    "| Unique files exposed | Verified files still stored | Owner can read own file |",
    "|---|---|---|---|---|---|---|---|",
]
for r in rows:
    lines.append(f"| {NAMES[r['config']]} | {r['attacker']} | {r['list']} | {r['listed_dl']} "
                 f"| {r['guess_hits']} | {r['exposed']} | {r['retained']} | {r['owner_ok']} |")
table = "\n".join(lines)
print(table)
with open("results/emulator_results.md", "w") as f:
    f.write("# Emulator results\n\nReal Firebase Storage rules run in the local emulator. "
            "Synthetic data only.\n\n" + table + "\n")
print("\nSaved to results/emulator_results.md")
