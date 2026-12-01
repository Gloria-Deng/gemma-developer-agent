from pathlib import Path
from sys import argv
from zipfile import ZIP_DEFLATED, ZipFile


def main(source, target):
    prompt_name = "prompts/system.md"
    edits = (
        (
            "Those literals must appear verbatim in your fix. Then name the single most likely file.",
            "Preserve literals the issue explicitly requires. Start with the most likely source path.",
        ),
        (
            "- Calls 7-10: you MUST have edited a source file by call 10. If you have not, stop exploring and make your best-guess edit in the most likely place now; more reading does not help.",
            "- By call 10, aim to edit the branch that explains the reported behavior. If the branch is unclear, trace one concrete input through its caller before editing.",
        ),
        (
            "- Apply the change to every parallel implementation the repository carries: sync and async variants, Client and AsyncClient, backends, overload stubs, __init__ re-exports and __all__.",
            "- Follow the changed behavior through the affected callers you already found. If they share the repaired code, one edit covers them. Update a sibling implementation only if it has its own copy of the affected logic.",
        ),
    )

    with ZipFile(source) as original:
        prompt = original.read(prompt_name).decode("utf-8")
        for before, after in edits:
            if prompt.count(before) != 1:
                raise ValueError(f"Expected one occurrence of: {before}")
            prompt = prompt.replace(before, after)

        output = Path(target)
        with ZipFile(output, "w", ZIP_DEFLATED) as candidate:
            for name in original.namelist():
                content = prompt.encode("utf-8") if name == prompt_name else original.read(name)
                candidate.writestr(name, content)
    print(output)


if __name__ == "__main__":
    main(*argv[1:])
