from pathlib import Path
from shutil import copytree

from prepare_issue_feedback import package


candidate = Path("agents/v18-issue-scope")
copytree("agents/v15-issue-feedback", candidate, dirs_exist_ok=True)

prompt_path = candidate / "prompts/system.md"
prompt = prompt_path.read_text(encoding="utf-8")
start = prompt.index("- Apply the change to every parallel implementation")
end = prompt.index("\n", start)
scope = (
    "- Update every implementation of the behavior specified in the issue."
    " A similar code path is part of the fix only when it implements that same behavior."
    " When the focused check passes and the diff covers the request, submit."
)
prompt_path.write_text(prompt[:start] + scope + prompt[end:], encoding="utf-8")
package(candidate)
