---
name: experiment-report-en
description: Write or revise English Markdown experiment reports with the user's report naming, information table, heading hierarchy, and prose conventions. Use for course or lab experiment reports, not general study notes.
---

# Experiment report

Create or revise an English Markdown experiment report from the user's assignment, procedures, code, figures, measurements, and existing draft. Keep the report grounded in the supplied or verified experimental evidence. Preserve an existing report's valid content when editing it.

## File name and opening

- For experiment number `N`, use `E{N}-Report.md`, where `N` is an Arabic integer.

- Use exactly one first-level heading with the experiment number spelled out: `# Experiment one: Report`, `# Experiment two: Report`, and so on. Use sentence case for all headings, preserving proper names and abbreviations. Capitalize the first word after a colon in a title.

- Immediately after the title, place a two-column Markdown information table with `Student ID`, `Name`, and `Topic` as the default rows. Adjust rows to actual information and do not invent missing values. Bold the table headers only.

## Body structure

- In an English report, use decimal numbering from the second-level heading: `## 1. ...`, `### 1.1 ...`, `#### 1.1.1 ...`, and, only when needed, `##### 1.1.1.1 ...`. Carry the parent number into each child heading and restart child numbering under each new parent. Keep the fixed first-level report title unnumbered by this sequence.

- Let the experiment determine the sections. For multiple tasks, a useful pattern is one second-level section per task, with subsections for the plan, outputs and results, validation, analysis, and a short conclusion as needed. For a single task, sections such as purpose, method, results, analysis, and conclusion may read better. Do not force empty sections or a fixed number of tasks.

- Pair figures, tables, and measurements with the method or question they address. Explain what each result shows and distinguish observed results from interpretation. Mark unsupported or unavailable facts as `To be confirmed` instead of fabricating data, parameters, or verification.

## Markdown and prose

- Use standard Markdown. Keep one main idea per paragraph and use lists for parallel findings or steps. Put exactly one blank line between sibling list items, including nested lists.

- End complete sentences in ordinary paragraphs and list items with an English period `.`. Do not append a full stop to headings, short table cells, standalone formulas, code, paths, or verbatim quotations merely to satisfy this rule.

- Use `$...$` for inline formulas and `$$` on separate lines for display formulas. Use appropriate spaces between formulas and English prose.

- Use fenced code blocks with the actual language; introduce each block with a brief sentence. Keep code, commands, parameter names, and paths faithful to the source.

- Bold only terms or findings that need emphasis. Use established English terminology and conventional abbreviations; preserve proper names and identifier casing.

- Remove copied font settings, colors, redundant blank lines, and other editor artifacts. Check heading levels, numbering, terminology, formula syntax, figure paths, and punctuation before delivery.

## Minimal English report example

```markdown
# Experiment one: Report

| **Item** | **Details** |
| --- | --- |
| Student ID | ... |
| Name | ... |
| Topic | ... |

## 1. Histogram calculation and visualization

### 1.1 Method

Read the image and count the pixels in each bin using the specified method.

### 1.2 Results and analysis

Analyze the actual output images and measurements.

## 2. Conclusion

Summarize the verified findings.
```
