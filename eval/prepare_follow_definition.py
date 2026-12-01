from pathlib import Path
from shutil import copytree
from sys import argv

from prepare_issue_feedback import package


LOCALIZATION = """## Locate within 6 calls
- Search for the issue's most distinctive identifier or quoted message in tracked files. Use one `git grep` call for related names, with a package path if known and limited output. Use named source files from the issue when available.
- When a caller delegates the behavior, search the package for the implementation, its imports and the relevant callers together. For example, `git grep -nE 'def SYMBOL|class SYMBOL|import.*SYMBOL' -- '*.py' | head -30`. Open the implementation and the branch reached by the failing input. Skip a second search for an identifier whose location the first search already returned.
- Read only the relevant region. If you need two small regions, print both line ranges in one command. Find the closest existing test by searching for the affected symbol or comparing filenames.
- Fix package source or executable documentation examples. Search inside the repository only. If a test dependency is missing, verify the reported behavior with a small direct reproduction when possible.

"""


def main(source="agents/v20-think-1024", target="agents/v21-follow-definition"):
    candidate = Path(target)
    copytree(source, candidate, dirs_exist_ok=True)
    prompt_path = candidate / "prompts/system.md"
    prompt = prompt_path.read_text(encoding="utf-8")
    start = prompt.index("## Locate within 6 calls")
    end = prompt.index("## Budget:", start)
    prompt_path.write_text(prompt[:start] + LOCALIZATION + prompt[end:], encoding="utf-8")
    package(candidate)


if __name__ == "__main__":
    main(*argv[1:])
