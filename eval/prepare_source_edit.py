from pathlib import Path
from shutil import copytree

from prepare_issue_feedback import package


candidate = Path("agents/v16-source-edit")
copytree("agents/v1", candidate, dirs_exist_ok=True)

config = candidate / "agent.yaml"
config.write_text(config.read_text(encoding="utf-8").replace("  - write_file\n", ""), encoding="utf-8")

prompt_path = candidate / "prompts/system.md"
prompt = prompt_path.read_text(encoding="utf-8")
start = prompt.index("- Scratch files, repro scripts and backups")
end = prompt.index("\n", start)
file_writes = (
    " Create and run a temporary reproduction in one run_command call."
    " If the fix requires a new source module, create it with run_command."
)
prompt_path.write_text(
    prompt[:end] + file_writes + prompt[end:],
    encoding="utf-8",
)
package(candidate)
