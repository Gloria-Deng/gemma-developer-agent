<p align="right">
  <a href="README_zh.md">
    <img src="https://img.shields.io/badge/Language-%E4%B8%AD%E6%96%87-blue?style=for-the-badge" alt="Switch to Chinese">
  </a>
</p>

# Gemma-4 Autonomous Software Engineering Repair Agent Configurations & Evaluation Suite

System-prompt engineering, finite step-budget control strategies, and a multi-dimensional ablation evaluation toolchain built for the **Kaggle Gemma-4 Developer Agent** automated codebase bug-fixing challenge, running quantized `gemma-4-31b-it-qat-w4a16-ct` inside an isolated code sandbox for fault localization, minimal patch authoring, and verified submission.

---

## Key Results & Iteration History

| Agent Configuration | Key Mechanism | Public LB Resolve Rate |
|---|---|---|
| **`v1-reserve-test`** | Enforces localization and first edit within the first half of a 24-step budget while reserving margin for regression testing (Rank **514 / 7,214**) | **0.20** (Sub `58029183`) |
| **`v1-symbol-callers`** | Explicitly reinforces symbol-definition and direct-caller correlation discipline | — |
| **`v12-w24lean`** | Streamlined reasoning and per-step action-density optimization configuration | — |
| **`v25-focused-repair` (Dec 2)** | 6-minute timeboxed focused editing retaining `edit_file` and unit-test re-checks | Public `0.15` / Private **`0.13`** (Sub `59249201`) |
| Extended skill combos & other iterations | Prompt-structure and repair-guidance ablation baselines | `0.18` (`58586274`) / `0.15` (`59139983`) |

---

## Original Engineering Highlights

1. **Strict Phased Action-Budget Discipline (`agents/v1-reserve-test`, `v1-symbol-callers`, `v12-w24lean`)**:
   - Caps each task window at 24 tool calls: steps `1–6` perform precise traceback localization and parallel search, while steps `7–10` mandate entering source edits to eliminate budget exhaustion from open-ended read-only exploration;
   - Introduces an upfront **Issue Contract**: before the first tool call, the agent must state the exception type, exact return contract, and most likely module in 2–3 sentences.
2. **Zero-Tolerance Targeted Verification & Non-Destructive Guardrails**:
   - Prohibits running the full test suite (`pytest .`), requiring file-scoped targeted regression checks that also verify sync/async client parity and `__all__` export consistency;
   - Restricts all temporary reproduction scripts to `/tmp` and requires a clean `git status --short` working-tree check prior to `submit_patch`.
3. **Controlled-Variable Ablation Preparation Suite (`eval/prepare_*.py`, `eval/evaluate.py`)**:
   - Provides automated controlled pipelines covering affected-path priors, related code neighborhoods, definition tracing, failure-feedback repair, and thinking budgets, paired with local DTK/ROCm operator patches (`patches/`) to accelerate inference verification.

---

## Repository Structure

```text
gemma-developer-agent/
├── agents/
│   ├── v1-reserve-test/       # Best 0.20 config: strict localize-edit timebox & test-reserve policy
│   ├── v1-symbol-callers/     # Enhanced symbol-definition & direct-caller context variant
│   └── v12-w24lean/           # Streamlined low-redundancy context prompt configuration
├── eval/
│   ├── evaluate.py            # Batch sandbox task evaluation & patch-generation orchestrator
│   ├── choose_cpu_mode.py     # Local CPU inference parameter mode selector
│   ├── focused_repair.md      # Attribution specification for targeted repair failure cases
│   └── prepare_*.py           # Ablation sample builders for context-injection & feedback mechanisms
├── patches/
│   ├── llama_dtk_rms_norm.patch
│   └── llama_dtk_softmax.patch
├── requirements.txt
└── LICENSE
```

---

## Quick Start

```bash
pip install -r requirements.txt

# Check local inference mode selection and agent evaluation CLI options
python eval/choose_cpu_mode.py --help
python eval/evaluate.py --help
```
