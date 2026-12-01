from pathlib import Path
from shutil import copytree
from zipfile import ZIP_DEFLATED, ZipFile


def package(candidate):
    output = Path("out") / candidate.name / "submission.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in sorted(candidate.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(candidate).as_posix())
    print(output)


def main():
    candidate = Path("agents/v15-issue-feedback")
    copytree("agents/v1", candidate, dirs_exist_ok=True)
    prompt_path = candidate / "prompts/system.md"
    prompt = prompt_path.read_text(encoding="utf-8")
    start = prompt.index("## Verify cheaply, never broadly")
    end = prompt.index("## Keep every step small", start)
    verification = """## Check the behavior the issue reports
- After the first complete edit, run one cheap check with a concrete expected result from the issue. Use its reproduction when available. Otherwise choose one existing test that exercises the changed behavior, or write a short Python reproduction under /tmp. Cover the reported failing input and, if cheap, one ordinary input that should still work.
- If a broad test or an unrelated existing test passes, it does not establish that this behavior is fixed. Use a focused check instead. If pytest cannot collect because of a missing test-only dependency, try the shortest direct reproduction through the public API. Leave test and test configuration files untouched.
- If the check exposes a failure related to the issue, use the failing input and actual output to make one focused correction, then rerun that same check. When the behavior matches, review git diff and submit promptly.

"""
    prompt_path.write_text(prompt[:start] + verification + prompt[end:], encoding="utf-8")
    package(candidate)


if __name__ == "__main__":
    main()
