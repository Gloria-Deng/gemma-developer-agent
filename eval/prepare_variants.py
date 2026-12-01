from pathlib import Path, PureWindowsPath
from zipfile import ZipFile

root = Path.cwd()
edits = {
    "v1-symbol-callers": (
        "- Search the most specific identifiers",
        '- Start at the exact file, line, or symbol named in the error or traceback. Read the deepest relevant repository frame and inspect its direct caller when the failure depends on the caller’s inputs. If there is no usable frame but the issue names the failing function or method, go directly to its definition and inspect the direct caller when its inputs matter. Otherwise search for the exact symbol or quoted error with `git grep -nF "text" -- \'*.py\' | head -20`. Batch searches and `git ls-files` into one call.',
    ),
    "v1-reserve-test": (
        "- Calls 11-15: one targeted verification",
        "- Calls 11-15: leave enough time for one focused check of the reported behavior. As soon as the first complete fix is in place, spend the next call on that check. Rerun the issue reproduction if available. Otherwise run one relevant existing test or a short reproduction. Use remaining calls through call 15 to correct and recheck a related failure.",
    ),
}
with ZipFile(root / "assets" / "_archive_v1_v11.zip") as archive:
    members = {
        Path(*parts[1:]): archive.read(member)
        for member in archive.namelist()
        if (parts := PureWindowsPath(member).parts)[0] == "v1"
    }
for version in ("v1", *edits):
    for path, content in members.items():
        destination = root / "agents" / version / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        if version in edits and path == Path("prompts/system.md"):
            prefix, replacement = edits[version]
            lines = content.decode("utf-8").splitlines(keepends=True)
            index, = [i for i, line in enumerate(lines) if line.startswith(prefix)]
            old = lines[index]
            ending = old[len(old.rstrip("\r\n")):]
            lines[index] = replacement + ending
            content = "".join(lines).encode("utf-8")
        destination.write_bytes(content)
