from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


COMMAND_EDIT = (
    b"3. Use `run_command` for edits. Apply a unified diff with `git apply --recount` "
    b"inside a single-quoted heredoc. Include the exact surrounding source. If a hunk "
    b"fails, reread that region and correct it. For a one-line change, a short Python "
    b"replacement also works when it matches exactly once.\n"
)


def main(source, target, command_edits):
    prompt = Path(__file__).with_name("focused_repair.md").read_bytes()
    if command_edits:
        prompt = b"".join(
            COMMAND_EDIT if line.startswith(b"3. ") else line
            for line in prompt.splitlines(keepends=True)
        )
    with ZipFile(source) as original, ZipFile(target, "w", ZIP_DEFLATED) as submission:
        budget_name = "eval_config.yaml"
        budget = original.read(budget_name).replace(b"max_time_minutes: 8", b"max_time_minutes: 6")
        for name in original.namelist():
            if name == "prompts/system.md":
                content = prompt
            elif name == budget_name:
                content = budget
            else:
                content = original.read(name)
                if command_edits and name == "agent.yaml":
                    content = content.replace(b"  - edit_file\n", b"")
            submission.writestr(name, content)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("target")
    parser.add_argument("--command-edits", action="store_true")
    options = parser.parse_args()
    main(options.source, options.target, options.command_edits)
