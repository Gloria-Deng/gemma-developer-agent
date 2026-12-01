import json
from pathlib import Path
import re
import sys


folder = Path(sys.argv[1])
timing = re.compile(r"(?<!prompt )\beval time\s*=\s+([\d.]+) ms /\s+(\d+) tokens")
results = {}
for mode in ("mapped", "resident", "mtp"):
    response = folder / f"{mode}.response"
    server_output = folder / f"{mode}.server"
    if not response.is_file() or not server_output.is_file():
        continue
    try:
        reply = json.loads(response.read_text())
    except json.JSONDecodeError:
        continue
    matches = timing.findall(server_output.read_text())
    if not reply.get("choices") or not matches:
        continue
    milliseconds, tokens = map(float, matches[-1])
    code = reply["choices"][0]["message"]["content"]
    if code and tokens and milliseconds:
        results[mode] = (code, 1000 * tokens / milliseconds)

mode = "mapped"
if mode in results:
    reference = results[mode][0]
    matching = {name: speed for name, (code, speed) in results.items() if code == reference}
    mode = max(matching, key=matching.__getitem__)
    print(f"CPU modes with matching output: {matching}", file=sys.stderr)
print(mode)
