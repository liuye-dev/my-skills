---
name: experiment-report-zh
description: Write or revise Chinese Markdown experiment reports with the user's report naming, information table, heading hierarchy, and prose conventions. Use for course or lab experiment reports, not general study notes.
---

# Experiment report

Create or revise a Chinese Markdown experiment report from the user's assignment, procedures, code, figures, measurements, and existing draft. Keep the report grounded in the supplied or verified experimental evidence. Preserve an existing report's valid content when editing it.

## File name and opening

- For experiment number `N`, name the report `E{N}-实验报告.md`. `N` is an Arabic integer in the file name.

- Use exactly one first-level heading: `# 实验{ChineseNumeral}：实验报告`, such as `# 实验一：实验报告`.

- Immediately after the first-level heading, place a two-column Markdown information table. Use three data rows by default: `学号`, `姓名`, and `主题`. Add or remove rows according to the user's actual information; do not invent missing values. Bold the table headers only.

## Body structure

- Begin the body at the second-level heading. Number its sections `## 一、...`, `## 二、...`, `## 三、...`, continuing in Chinese numerals. The first-level heading is the report title and does not consume the first section number.

- Within each section, use `### (一) ...`, `### (二) ...` within each second-level section, then `#### 1. ...`, `#### 2. ...` if another level is needed. Use `##### (1) ...` only when a fifth level is genuinely useful. Restart each sequence under its parent heading.

- Let the experiment determine the sections. For multiple tasks, a useful pattern is one second-level section per task, with subsections for the plan, outputs and results, validation, analysis, and a short conclusion as needed. For a single task, sections such as purpose, method, results, analysis, and conclusion may read better. Do not force empty sections or a fixed number of tasks.

- Pair figures, tables, and measurements with the method or question they address. Explain what each result shows and distinguish observed results from interpretation. Mark unsupported or unavailable facts as `待确认` instead of fabricating data, parameters, or verification.

## Markdown and prose

- Use standard Markdown. Keep one main idea per paragraph and use lists for parallel findings or steps. Put exactly one blank line between sibling list items, including nested lists.

- End complete sentences in ordinary paragraphs and list items with a Chinese full stop `。`. Do not append a full stop to headings, short table cells, standalone formulas, code, paths, or verbatim quotations merely to satisfy this rule.

- Add appropriate spaces between Chinese text and adjacent English words, numbers, inline code, and inline formulas. Use `$...$` for inline formulas and `$$` on separate lines for display formulas.

- Use fenced code blocks with the actual language; introduce each block with a brief sentence. Keep code, commands, parameter names, and paths faithful to the source.

- Bold only terms or findings that need emphasis. When first defining a Chinese technical term, give its established English equivalent and a conventional abbreviation when useful; do not invent translations. Use Title Case for ordinary English term translations, such as `Data Structure` and `Virtual Memory`; preserve hyphens and capitalize their components, as in `Read-Only`. Preserve the conventional spelling and capitalization of proper names, abbreviations, code identifiers, parameters, paths, and commands, such as `macOS`, `LaTeX`, `CPU`, and `read_file()`.

- Remove copied font settings, colors, redundant blank lines, and other editor artifacts. Check heading levels, numbering, terminology, formula syntax, figure paths, and punctuation before delivery.

