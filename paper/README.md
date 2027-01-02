# ScopePatrol 课程论文工作稿

[阅读 PDF](main.pdf) · [编辑 LaTeX](main.tex) · [论文交接](../docs/PAPER-HANDOVER.md) · [GPU 命令](../docs/HANDOVER.md)

§5.1 和表 4 汇总 M0–M2 的三种子配对消融。M2 相对 M1 的内镜头端 AP50 在三个种子上均有提升，三类器械平均 AP50 仍低于 M0。§5.3 和表 7 区分候选覆盖、固定阈值 F1 和误报预算下的召回率。M3 仅完成 CPU 实现检查。

## CVPR 2027 排版

使用课程提供的 CVPR 2027 v1 LaTeX 套件，保留原始 cvpr.sty、preamble.tex 和 ieeenat_fullname.bst。当前使用署名版，暂列项目组与学校，提交前核对成员姓名、学号及排序。当前 PDF 共 8 页，正文 7 页、参考文献 1 页。

在 paper 目录执行以下命令。Overleaf 选择 main.tex 和 pdfLaTeX，参考文献由 BibTeX 生成。

```bash
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

编辑参考文献请修改 main.bib。若本地 MiKTeX 缺包，检查 silence、cleveref 和 grfext。图 1–3 来自 [12_paper_figures.py](../pipeline/12_paper_figures.py)，图 4、5 在 LaTeX 正文绘制。
