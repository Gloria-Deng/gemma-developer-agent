<p align="right">
  <a href="README.md">
    <img src="https://img.shields.io/badge/Language-English-blue?style=for-the-badge" alt="Switch to English">
  </a>
</p>

# Gemma-4 自主软件工程修复智能体配置与评测工程

面向 **Kaggle Gemma-4 Developer Agent（代码库缺陷自动修复挑战赛）** 构建的智能体系统提示词工程、有限步长预算控制策略与多维度消融评测工具链，基于量化版 `gemma-4-31b-it-qat-w4a16-ct` 在隔离代码沙箱中完成缺陷定位、最小补丁编写与验证提交。

---

## 核心成绩与演进

| 智能体配置版本 | 关键机制设计 | 公开榜 Resolve Rate |
|---|---|---|
| **`v1-reserve-test`** | 24 步预算内强制在前半程完成定位与首次编辑并保留测试回归余量（全队第 **514 / 7,214**） | **0.20**（Sub `58029183`） |
| **`v1-symbol-callers`** | 显式强化符号定义与直接调用方关联定位纪律 | — |
| **`v12-w24lean`** | 精简推理与单步动作密度优化配置 | — |
| **`v25-focused-repair`（Dec 2）** | 6 分钟限时聚焦修改并保留 `edit_file` 与单测回查 | Public `0.15` / Private **`0.13`**（Sub `59249201`） |
| 扩展技能组合与其余迭代 | 不同 Prompt 结构与修复引导消融对照 | `0.18`（`58586274`）/ `0.15`（`59139983`） |

---

## 原创工程设计亮点

1. **严格分段动作预算纪律（`agents/v1-reserve-test`、`v1-symbol-callers`、`v12-w24lean`）**：
   - 将单次任务窗口约束在 24 次工具调用内：前 `1–6` 步完成 traceback 精确定位与并行检索，`7–10` 步内强制进入源码修改阶段，杜绝无限只读探索耗尽配额；
   - 引入 **Issue Contract 先行约定**：首步调用前必须用 2–3 句话显式声明异常类型、精确返回契约与最可能模块。
2. **零宽容精确靶向验证与防破坏约束**：
   - 严禁运行全量测试套件（`pytest .`），要求按文件名局部靶向回归并校验并行同步/异步客户端变体与 `__all__` 导出一致性；
   - 规定所有临时复现脚本仅写入 `/tmp` 并依赖 `git status --short` 净树检查后调用 `submit_patch`。
3. **可控变量消融制备套件（`eval/prepare_*.py`、`eval/evaluate.py`）**：
   - 构建围绕“受影响路径先验”、“关联代码邻域”、“定义追踪”、“失败反馈重修”与“思考预算”的自动化受控对照测试流水线，配合本地 DTK/ROCm 算子补丁（`patches/`）加速推理验证。

---

## 仓库结构

```text
gemma-developer-agent/
├── agents/
│   ├── v1-reserve-test/       # 最优 0.20 版本：严格定位-修改时间盒与测试预留策略
│   ├── v1-symbol-callers/     # 符号定义与直接调用方上下文强化版
│   └── v12-w24lean/           # 精简低冗余上下文提示词配置
├── eval/
│   ├── evaluate.py            # 批量沙箱任务评测与补丁生成主控脚手架
│   ├── choose_cpu_mode.py     # 本地 CPU 推理参数模式选择器
│   ├── focused_repair.md      # 定向修复失败样本归因规范
│   └── prepare_*.py           # 各类上下文注入/反馈机制消融样本构建器
├── patches/
│   ├── llama_dtk_rms_norm.patch
│   └── llama_dtk_softmax.patch
├── requirements.txt
└── LICENSE
```

---

## 快速开始

```bash
pip install -r requirements.txt

# 检查本地推理模式与智能体配置合法性
python eval/choose_cpu_mode.py --help
python eval/evaluate.py --help
```
