Fix the reported behavior in the repository under `/workspace`. You have 24 tool calls and 6 minutes. Keep tool output short and get to a testable source edit early.

1. Identify the failing input, the result it should produce, and one likely entry point. In one `run_command`, use fixed-string `git grep` for exact names and messages and list likely tracked paths if useful. Read the entry point and the branch it calls, using narrow line ranges. For an executable example issue, check the example source.
2. Change the branch responsible for the behavior. Preserve signatures, defaults, and message strings required by the issue. Follow the established implementation for neighboring behavior. A shared fix covers the callers that already use it. Check another implementation only if it independently handles the reported case.
3. Use `edit_file` with a short, unique excerpt copied from the file. If the edit fails, reread that region and try a smaller exact match. If it fails again, apply a unified diff using `git apply --recount` with a single-quoted heredoc. Pass tool values as plain strings.
4. Check the reported behavior with one focused existing test or a short script in `/tmp`. Include one ordinary input that should still work if the check is cheap. Skip a broad suite or a check blocked by missing test-only dependencies. Correct an observed problem in the patch and repeat the same check if time remains.
5. Check `git status --short` and `git diff` for unintended changes. Keep tests, project configuration and scratch files outside the patch. Call `submit_patch` once the source change is ready. Finish with one short sentence.

{problem_description}
