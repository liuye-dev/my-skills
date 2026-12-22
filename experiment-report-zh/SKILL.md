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

- Do not append English translations to Chinese headings. If a technical term first appears in a heading, keep the heading in Chinese and give its established English equivalent when first defining the term in the body immediately below.

- Begin the body at the second-level heading. Number its sections `## 一、...`, `## 二、...`, `## 三、...`, continuing in Chinese numerals. The first-level heading is the report title and does not consume the first section number.

- Within each section, use `### (一) ...`, `### (二) ...` within each second-level section, then `#### 1. ...`, `#### 2. ...` if another level is needed. Use `##### (1) ...` only when a fifth level is genuinely useful. Restart each sequence under its parent heading.

- Let the experiment determine the sections. For multiple tasks, a useful pattern is one second-level section per task, with subsections for the plan, outputs and results, validation, analysis, and a short conclusion as needed. For a single task, sections such as purpose, method, results, analysis, and conclusion may read better. Do not force empty sections or a fixed number of tasks.

- Pair figures, tables, and measurements with the method or question they address. Explain what each result shows and distinguish observed results from interpretation. Mark unsupported or unavailable facts as `待确认` instead of fabricating data, parameters, or verification.

## English capitalization and figures

- Follow [Google's capitalization guidance](https://developers.google.com/style/capitalization) for sentence case. Capitalize the first word of sentences and standalone headings or phrases; preserve proper names and conventional abbreviations. In headings, capitalize the first word after a colon and omit a terminal period. In ordinary prose, lowercase the ordinary word after a colon even when a complete clause follows; preserve the exceptions for proper names, quotations, headings, and labels such as `Note:` or `Caution:`. For an initial hyphenated word, capitalize only the first element unless a later element is a proper noun or proper adjective.

- Where title case is required below, follow [Microsoft's title-style capitalization](https://learn.microsoft.com/en-us/style-guide/capitalization#title-style-capitalization). Capitalize the first and last words and major words, including verbs such as `Is`. Lowercase interior articles (`a`, `an`, `the`), prepositions of four or fewer letters, and `and`, `but`, `or`, `nor`, `yet`, `so`. Capitalize a subtitle's first word after a colon. Apply the same word rules to hyphenated components; capitalize a final component at the end of a title. Examples: `Learning with Examples`, `Learning Through Examples`, `Task-Specific Head`, and `Copy-and-Paste Support`.

- In newly created or edited English figures, use title case for short titles, node names, labels, and legends, such as `Convolutional Layer`. Use sentence case for complete explanatory sentences. This figure-label convention is the user's preference, rather than Google's recommendation. A title-case label does not make adjacent explanatory prose title case; apply the sentence-case prose rules to that explanation.

- Preserve the original capitalization of quotations, externally supplied work titles, and interface text. Preserve official or conventional spelling of names, abbreviations, code, identifiers, paths, and mathematical symbols; do not transform forms such as `macOS`, `PyTorch`, `CNN`, or `batch_size` to fit a casing style.

- Use Microsoft title case for established English equivalents introduced with Chinese technical terms. Preserve conventional abbreviations and names. Complete English explanatory sentences use sentence case.

## Markdown and prose

- In prose, tables, and figure labels, use ASCII commas to group the integer part of numbers with four or more integer digits in threes from the right. Write `8,495` and `123,456,789` in plain text and `$8{,}495$` and `$123{,}456{,}789$` in LaTeX. Never group fractional digits. Preserve years, identifiers, version numbers, code, commands, configuration values, and verbatim quotations.

- Follow SI spacing conventions in prose, tables, and figure labels. Leave one space between a number and its unit symbol, including for information units, as in `4 s`, `3 MiB`, `100 Mbit/s`, and `25 °C`. Keep prefixes attached to units. For plane angles, attach °, ′, and ″ directly to the number, as in `30°22′8″`. In LaTeX, use a thin space and upright unit symbols, as in `$4\,\mathrm{s}$`. Preserve literal syntax in code, command-line arguments, and configuration values such as `timeout=4s`.

- Use standard Markdown. Keep one main idea per paragraph and use lists for parallel findings or steps. For ordered and unordered lists, choose one style for all sibling items at each nesting level. Use a tight list (no blank lines between items) for simple enumerations of short items. If any item includes an explanation, a continuation paragraph, a formula, an image, a code block, or a nested list, use a loose list (exactly one blank line between items). Preserve indentation and keep supporting blocks attached to their parent item.

- End complete sentences in ordinary paragraphs and list items with a Chinese full stop `。`. Do not append a full stop to headings, short table cells, standalone formulas, code, paths, or verbatim quotations merely to satisfy this rule.

- Add appropriate spaces between Chinese text and adjacent English words, numbers, inline code, and inline formulas. Use `$...$` for inline formulas and `$$` on separate lines for display formulas.

- Use fenced code blocks with the actual language; introduce each block with a brief sentence. Keep code, commands, parameter names, and paths faithful to the source.

- Bold only terms or findings that need emphasis. When first defining a Chinese technical term, give its established English equivalent and a conventional abbreviation when useful; do not invent translations. Use Title Case for ordinary English term translations, such as `Data Structure` and `Virtual Memory`; preserve hyphens and apply the Microsoft title-case rules above to each component, as in `Read-Only` and `Copy-and-Paste Support`. Preserve the conventional spelling and capitalization of proper names, abbreviations, code identifiers, parameters, paths, and commands, such as `macOS`, `LaTeX`, `CPU`, and `read_file()`.

- Remove copied font settings, colors, redundant blank lines, and other editor artifacts. Check heading levels, numbering, terminology, formula syntax, figure paths, and punctuation before delivery.

