from pathlib import Path
from shutil import copytree
from sys import argv

from prepare_issue_feedback import package


GRAPH_GUIDANCE = (
    "- If the first search finds a known symbol but leaves its upstream caller or "
    "implementation unclear, call `get_code_neighbors` once for that symbol "
    "with `max_neighbors=8`. Use returned names to locate tracked source and "
    "read the relevant branch. If the graph returns nothing useful, continue "
    "with the source search.\n"
)


def main(source, target):
    candidate = Path(target)
    copytree(source, candidate)

    agent_path = candidate / "agent.yaml"
    agent = agent_path.read_text(encoding="utf-8")
    agent = agent.replace("  - get_status\n", "  - get_status\n  - get_code_neighbors\n")
    agent_path.write_text(agent, encoding="utf-8")

    prompt_path = candidate / "prompts/system.md"
    prompt = prompt_path.read_text(encoding="utf-8")
    position = prompt.index("- Read only the relevant region.", prompt.index("## Locate within 6 calls"))
    prompt_path.write_text(prompt[:position] + GRAPH_GUIDANCE + prompt[position:], encoding="utf-8")

    package(candidate)


if __name__ == "__main__":
    main(*argv[1:])
