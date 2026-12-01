from pathlib import Path
from shutil import copytree

from prepare_issue_feedback import package


candidate = Path("agents/v17-git-apply")
copytree("agents/v16-source-edit", candidate, dirs_exist_ok=True)

config = candidate / "agent.yaml"
config.write_text(config.read_text(encoding="utf-8").replace("  - edit_file\n", ""), encoding="utf-8")

prompt_path = candidate / "prompts/system.md"
prompt = prompt_path.read_text(encoding="utf-8")
start = prompt.index("## edit_file discipline")
end = prompt.index("## Finish the fix", start)
editing = """## Apply source edits as a unified diff
- Use run_command with `git apply --recount <<'PATCH'` followed by the unified diff and the closing PATCH line. Include the `--- a/path` and `+++ b/path` headers and the `@@` hunk header. Copy the removed lines and two or three lines of unchanged context exactly from the current source.
- If Git rejects a hunk, reread the changed region and update the diff with the current lines. If it applies, inspect the relevant change with `git diff -- path` before deciding what to verify.

"""
prompt_path.write_text(prompt[:start] + editing + prompt[end:], encoding="utf-8")
package(candidate)
