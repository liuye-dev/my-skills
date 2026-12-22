---
name: tech-notes-zh
description: Create, revise, and clean up Chinese technical Markdown notes. Use when turning technical material into study notes, standardizing the structure and formatting of existing notes, or removing formatting artifacts copied from note editors.
---

# Technical notes

Turn user-provided technical material into clear, concise, portable Markdown notes for learning and review. Write in Chinese.

## Scope and workflow

1. Identify the requested topic, source material, and delivery format. Return the notes in the conversation or edit the specified file as requested.

2. Choose a structure suited to the content. Concept notes may cover definitions, principles, examples, and common mistakes. Procedures may cover prerequisites, steps, and verification, with rollback instructions when relevant. Troubleshooting notes may cover symptoms, causes, resolution, and verification.

3. Organize the content and normalize formatting while preserving facts and necessary context. Distinguish added explanations, examples, and inferences from the supplied material.

4. Check heading levels, terminology, formulas, code fences, and spacing, and confirm that the result covers the requested scope.

Use only the sections the material needs. Explicit user instructions take precedence over this skill's defaults.

## Content and structure

- When the material supports a clear conclusion, state the most useful finding before explaining it.

- Stay within the requested topic. Mark unconfirmed information as "待确认".

- Give each paragraph one main idea. Use lists for parallel items or sequential steps.

- For sections shorter than roughly 300 Chinese characters, prefer short paragraphs or lists over additional heading levels.

- Preserve supplied commands, code, paths, version numbers, and error messages unless the user requests a correction or modification.

## English capitalization and figures

- Follow [Google's capitalization guidance](https://developers.google.com/style/capitalization) for sentence case. Capitalize the first word of sentences and standalone headings or phrases; preserve proper names and conventional abbreviations. In headings, capitalize the first word after a colon and omit a terminal period. In ordinary prose, lowercase the ordinary word after a colon even when a complete clause follows; preserve the exceptions for proper names, quotations, headings, and labels such as `Note:` or `Caution:`. For an initial hyphenated word, capitalize only the first element unless a later element is a proper noun or proper adjective.

- Where title case is required below, follow [Microsoft's title-style capitalization](https://learn.microsoft.com/en-us/style-guide/capitalization#title-style-capitalization). Capitalize the first and last words and major words, including verbs such as `Is`. Lowercase interior articles (`a`, `an`, `the`), prepositions of four or fewer letters, and `and`, `but`, `or`, `nor`, `yet`, `so`. Capitalize a subtitle's first word after a colon. Apply the same word rules to hyphenated components; capitalize a final component at the end of a title. Examples: `Learning with Examples`, `Learning Through Examples`, `Task-Specific Head`, and `Copy-and-Paste Support`.

- In newly created or edited English figures, use title case for short titles, node names, labels, and legends, such as `Convolutional Layer`. Use sentence case for complete explanatory sentences. This figure-label convention is the user's preference, rather than Google's recommendation. A title-case label does not make adjacent explanatory prose title case; apply the sentence-case prose rules to that explanation.

- Preserve the original capitalization of quotations, externally supplied work titles, and interface text. Preserve official or conventional spelling of names, abbreviations, code, identifiers, paths, and mathematical symbols; do not transform forms such as `macOS`, `PyTorch`, `CNN`, or `batch_size` to fit a casing style.

- Use Microsoft title case for established English equivalents introduced with Chinese technical terms. Preserve conventional abbreviations and names. Complete English explanatory sentences use sentence case.

## Markdown and prose

- In prose, tables, and figure labels, use ASCII commas to group the integer part of numbers with four or more integer digits in threes from the right. Write `8,495` and `123,456,789` in plain text and `$8{,}495$` and `$123{,}456{,}789$` in LaTeX. Never group fractional digits. Preserve years, identifiers, version numbers, code, commands, configuration values, and verbatim quotations.

- Follow SI spacing conventions in prose, tables, and figure labels. Leave one space between a number and its unit symbol, including for information units, as in `4 s`, `3 MiB`, `100 Mbit/s`, and `25 °C`. Keep prefixes attached to units. For plane angles, attach °, ′, and ″ directly to the number, as in `30°22′8″`. In LaTeX, use a thin space and upright unit symbols, as in `$4\,\mathrm{s}$`. Preserve literal syntax in code, command-line arguments, and configuration values such as `timeout=4s`.

- Use standard Markdown by default. Use platform-specific HTML only when explicitly requested.

- Remove copied font settings, colors, fixed font sizes, redundant blank lines, and other formatting artifacts.

- Omit terminal Chinese full stops in ordinary paragraphs and list items. Preserve punctuation in code, original error messages, and verbatim quotations.

- Add a space between Chinese text and adjacent English words, numbers, or inline code where appropriate, as in "读取 3 个文件" and "修改 `config.json` 文件".

- Bold only keywords, commands, operators, risks, or conclusions that need emphasis; avoid bolding entire sentences. Keep bold markers tight: `**关键词**`.

- Separate headings, paragraphs, lists, and code blocks with the blank lines needed for valid Markdown.

## Lists

For ordered and unordered lists, choose one style for all sibling items at each nesting level.

- Use a tight list for simple enumerations of short items. Leave no blank lines between sibling items.

- Use a loose list if any item includes an explanation, a continuation paragraph, a formula, an image, a code block, or a nested list. Leave exactly one blank line between sibling items.

- Preserve indentation and keep supporting blocks attached to their parent item. Do not insert list-spacing blank lines inside fenced code blocks, Markdown tables, or other non-list structures.

## Headings

Use the following hierarchy as needed; do not force every note to use all levels:

```markdown
# 一、主题
## (一) 子主题
### 1. 具体事项
#### (1) 细分事项
```

- Use ASCII parentheses in second- and fourth-level heading numbers, followed by one space.

- Do not add an unnumbered top-level document title unless explicitly requested.

## Note directory and file naming

When creating or reorganizing a note library, use the directory named `Notes/` as the logical root. If it does not exist in the user-specified course or project directory, create it before creating any numbered descendants. Number each level by its depth relative to that root:

| Depth | Naming format | Example |
| --- | --- | --- |
| `Notes/` | Root directory; no number | `Notes/` |
| Level 1 | Chinese numeral + `、` + title | `一、基础知识/` |
| Level 2 | Arabic integer + `. ` + title | `2. 核心概念/` or `2. 核心概念.md` |
| Level 3 and deeper | Parent Arabic number + `.` + local sequence number + one space + title | `2.1 基本定义.md`, `2.1.1 组成要素.md` |

- Number siblings in their logical reading order. Restart the local sequence under a different parent.

- At level 3 and deeper, inherit the complete Arabic numeric prefix of the parent and append the current local sequence number.

- Use one ASCII space after an Arabic numbering prefix. Do not add a space around the Chinese enumeration comma `、`.

- Use a directory when a topic contains multiple subordinate notes; use a Markdown file when the topic is a leaf. A level may therefore contain both numbered directories and numbered `.md` files.

- Keep titles concise and do not repeat ancestor titles in descendant names.

- Name an asset directory after its note by appending `.assets`, for example `1. 基本概念.md` and `1. 基本概念.assets/`. The asset directory does not introduce another numbered level.

- Treat filesystem numbering and the heading hierarchy inside a Markdown file as separate systems. Do not derive one from the other.

- Do not rename or move existing notes solely to enforce this convention unless the user explicitly requests reorganization.

Example:

```text
Notes/
└── 一、基础知识/
    └── 2. 核心概念/
        ├── 2.1 基本定义.md
        ├── 2.2 主要方法.md
        └── 2.3 应用示例.md
```

## English terminology in Chinese notes

- When a technical term is first defined in a note, always append its standard English equivalent; include its conventional abbreviation when useful. Format it as `**中文术语**（English Term，ABBR）：定义`. Bold only the Chinese term, keeping the parentheses, English text, and abbreviation outside the bold markers. Apply the same rule in tables.

- After a technical term has been defined with its English equivalent, do not repeat the English in later occurrences unless repetition is necessary to resolve ambiguity.

- Do not add English translations to headings. If a technical term first appears in a heading, keep the heading in Chinese and provide the English equivalent when defining the term in the immediately following body text.

- Use only standard, established English terminology. Do not invent a translation when uncertain; preserve the source terminology or mark it for confirmation.

- Use Title Case for ordinary English term translations you supply, such as `Data Structure` and `File System`.

- Preserve hyphens and apply the Microsoft title-case rules above to each component, as in `Read-Only` and `Copy-and-Paste Support`.

- Preserve conventional abbreviation and name casing, such as `API` and `CPU`.

- Do not apply prose terminology casing to code, API identifiers, class names, parameters, paths, or commands. Preserve forms such as `read_file()`, `FileReader`, and `max_size`.

Example:

```markdown
## (一) [中文主题标题]

**[中文技术术语]**（[Standard English Term]，[ABBR]）：[术语的简要定义]

后文再次提及 **[中文技术术语]** 时，不再重复添加英文
```

## LaTeX formulas

- Enclose inline formulas in single dollar signs without spaces immediately inside them, as in `$a=b$`.

- By default, place one space outside each inline formula between the complete formula and adjacent text, as in `当 $a=b$ 时成立`. Omit these outside spaces only when the user explicitly requests it, as in `当$a=b$时成立`.

- Do not introduce leading or trailing whitespace when a formula starts or ends a line.

- Enclose display formulas in `$$`, with each delimiter on its own line.

- When the user requests copyable formula source, return it in a fenced `latex` code block. Include or omit `$` or `$$` delimiters according to the user's request or the target editor.

Example Markdown source for a display formula:

```latex
$$
a=b+c
$$
```

## Tables

- Use standard Markdown tables with bold header text. For bilingual headers, bold only the Chinese terms.

- Leave body cells unbolded unless specific keywords or other content need emphasis.

- Format code, parameters, and paths inside cells as inline code.

Example table:

```markdown
| **项目** | **说明** |
|---|---|
| 输入 | 待处理的数据 |
| 输出 | 处理后的结果 |
| 配置文件 | 保存设置的 `config.json` 文件 |
```

## Code blocks

- Introduce each code block with a short sentence explaining its purpose.

- Specify the actual language after the opening fence, such as `python` or `json`. Use `shell` uniformly for commands intended to be entered in a terminal, regardless of whether the current machine uses zsh, Bash, PowerShell, or another shell. Use `text` for output, diagrams, pseudocode, and other plain text.

- Keep newly written examples short, relevant, and runnable in the stated environment. Explicitly label pseudocode.

- Include expected output or verification steps when useful for procedural notes.

- Do not append filler after a code block.

Example code block in a Chinese note:

````markdown
输出一条提示：

```python
print("Hello")
```
````

## Callouts and conclusions

Use ordinary Markdown blockquotes to highlight a conclusion, condition, or common mistake when needed. Do not require a fixed set of callouts in every note.

Example blockquote:

```markdown
> 本步骤要求输入文件已存在
```
