from pathlib import Path
from shutil import copytree

from prepare_issue_feedback import package


def main():
    candidate = Path("agents/v20-think-1024")
    copytree("agents/v1", candidate, dirs_exist_ok=True)
    sampling = candidate / "configs/sampling.yaml"
    config = sampling.read_text(encoding="utf-8")
    old_budget = "thinking_budget: 2048"
    if old_budget not in config:
        raise ValueError("Expected the v1 thinking budget of 2048")
    sampling.write_text(config.replace(old_budget, "thinking_budget: 1024", 1), encoding="utf-8")
    package(candidate)


if __name__ == "__main__":
    main()
