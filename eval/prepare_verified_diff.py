from pathlib import Path
from shutil import copyfile, copytree

from prepare_issue_feedback import package


scope_agent = Path("agents/v18-issue-scope")
diff_agent = Path("agents/v17-git-apply")
candidate = Path("agents/v19-verified-diff")
copytree(scope_agent, candidate, dirs_exist_ok=True)
copyfile(diff_agent / "agent.yaml", candidate / "agent.yaml")

prompt_path = candidate / "prompts/system.md"
prompt = prompt_path.read_text(encoding="utf-8")
diff_prompt = (diff_agent / "prompts/system.md").read_text(encoding="utf-8")

finish_heading = "## Finish the fix completely"
edit_start = prompt.index("## edit_file discipline")
edit_end = prompt.index(finish_heading, edit_start)
diff_start = diff_prompt.index("## Apply source edits as a unified diff")
diff_end = diff_prompt.index(finish_heading, diff_start)
diff_instructions = diff_prompt[diff_start:diff_end].replace(
    "If it applies, inspect the relevant change with `git diff -- path` before deciding what to verify.",
    "After it applies, run the focused check for the reported behavior.",
)
prompt = prompt[:edit_start] + diff_instructions + prompt[edit_end:]

scratch_prefix = "- Scratch files, repro scripts and backups"
scratch_start = prompt.index(scratch_prefix)
scratch_end = prompt.index("\n", scratch_start)
scratch_instruction = next(line for line in diff_prompt.splitlines() if line.startswith(scratch_prefix))
prompt = prompt[:scratch_start] + scratch_instruction + prompt[scratch_end:]
prompt = prompt.replace("## Never stop early", "## Submit the tested source edit")

prompt_path.write_text(prompt, encoding="utf-8")
package(candidate)
