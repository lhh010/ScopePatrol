# ScopePatrol 课程论文工作稿

[阅读 PDF](main.pdf) · [编辑 LaTeX](main.tex) · [论文交接](../docs/PAPER-HANDOVER.md) · [GPU 命令](../docs/HANDOVER.md)

本版以固定预测网格下的上下文引导细节融合为主线。§5.1 已列 PR #16 的 M0–M2 单种子结果，M3 仅报告实现检查。正式消融出结果后，按论文交接清单更新摘要、实验和结论。

在 paper 目录连续执行两次 `pdflatex -interaction=nonstopmode -halt-on-error main.tex`。当前采用双栏 article 排版。提交前迁移至课程指定的 CVPR 2027 模板，确认作者信息及正文页数。图 1–3 来自 [12_paper_figures.py](../pipeline/12_paper_figures.py)，图 4 是 LaTeX 绘制的结构图，图 5 直接在 LaTeX 中按主表差值绘制。
