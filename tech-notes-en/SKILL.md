---
name: tech-notes-en
description: Create, revise, and clean up English technical Markdown notes. Use when turning technical material into study notes, standardizing the structure and formatting of existing notes, or removing formatting artifacts copied from note editors.
---

# Technical notes

Turn user-provided technical material into clear, concise, portable Markdown notes for learning and review. Write in English.

## Scope and workflow

1. Identify the requested topic, source material, and delivery format. Return the notes in the conversation or edit the specified file as requested.

2. Choose a structure suited to the content. Concept notes may cover definitions, principles, examples, and common mistakes. Procedures may cover prerequisites, steps, and verification, with rollback instructions when relevant. Troubleshooting notes may cover symptoms, causes, resolution, and verification.

3. Organize the content and normalize formatting while preserving facts and necessary context. Distinguish added explanations, examples, and inferences from the supplied material.

4. Check heading levels, terminology, formulas, code fences, and spacing, and confirm that the result covers the requested scope.

Use only the sections the material needs. Explicit user instructions take precedence over this skill's defaults.

## Content and structure

- When the material supports a clear conclusion, state the most useful finding before explaining it.

- Stay within the requested topic. Mark unconfirmed information as "To be confirmed".

- Give each paragraph one main idea. Use lists for parallel items or sequential steps.

- For short sections, prefer short paragraphs or lists over additional heading levels.

- Preserve supplied commands, code, paths, version numbers, and error messages unless the user requests a correction or modification.

## English capitalization and figures

- Follow [Google's capitalization guidance](https://developers.google.com/style/capitalization) for sentence case. Capitalize the first word of sentences and standalone headings or phrases; preserve proper names and conventional abbreviations. In headings, capitalize the first word after a colon and omit a terminal period. In ordinary prose, lowercase the ordinary word after a colon even when a complete clause follows; preserve the exceptions for proper names, quotations, headings, and labels such as `Note:` or `Caution:`. For an initial hyphenated word, capitalize only the first element unless a later element is a proper noun or proper adjective.

- Where title case is required below, follow [Microsoft's title-style capitalization](https://learn.microsoft.com/en-us/style-guide/capitalization#title-style-capitalization). Capitalize the first and last words and major words, including verbs such as `Is`. Lowercase interior articles (`a`, `an`, `the`), prepositions of four or fewer letters, and `and`, `but`, `or`, `nor`, `yet`, `so`. Capitalize a subtitle's first word after a colon. Apply the same word rules to hyphenated components; capitalize a final component at the end of a title. Examples: `Learning with Examples`, `Learning Through Examples`, `Task-Specific Head`, and `Copy-and-Paste Support`.

- In newly created or edited English figures, use title case for short titles, node names, labels, and legends, such as `Convolutional Layer`. Use sentence case for complete explanatory sentences. This figure-label convention is the user's preference, rather than Google's recommendation. A title-case label does not make adjacent explanatory prose title case; apply the sentence-case prose rules to that explanation.

- Preserve the original capitalization of quotations, externally supplied work titles, and interface text. Preserve official or conventional spelling of names, abbreviations, code, identifiers, paths, and mathematical symbols; do not transform forms such as `macOS`, `PyTorch`, `CNN`, or `batch_size` to fit a casing style.

- Use sentence case throughout English prose, document titles, section headings, list items, table headings and contents, figure captions, and table titles. The short labels inside figures follow the title-case exception above. Apply existing note or report punctuation conventions separately.

## Markdown and prose

- In prose, tables, and figure labels, use ASCII commas to group the integer part of numbers with four or more integer digits in threes from the right. Write `8,495` and `123,456,789` in plain text and `$8{,}495$` and `$123{,}456{,}789$` in LaTeX. Never group fractional digits. Preserve years, identifiers, version numbers, code, commands, configuration values, and verbatim quotations.

- Follow SI spacing conventions in prose, tables, and figure labels. Leave one space between a number and its unit symbol, including for information units, as in `4 s`, `3 MiB`, `100 Mbit/s`, and `25 °C`. Keep prefixes attached to units. For plane angles, attach °, ′, and ″ directly to the number, as in `30°22′8″`. In LaTeX, use a thin space and upright unit symbols, as in `$4\,\mathrm{s}$`. Preserve literal syntax in code, command-line arguments, and configuration values such as `timeout=4s`.

- Use standard Markdown by default. Use platform-specific HTML only when explicitly requested.

- Remove copied font settings, colors, fixed font sizes, redundant blank lines, and other formatting artifacts.

- Omit terminal periods in ordinary paragraphs and list items. Preserve punctuation in code, original error messages, and verbatim quotations.

- Bold only keywords, commands, operators, risks, or conclusions that need emphasis; avoid bolding entire sentences. Keep bold markers tight: `**关键词**`.

- Separate headings, paragraphs, lists, and code blocks with the blank lines needed for valid Markdown.

## Lists

For ordered and unordered lists, choose one style for all sibling items at each nesting level.

- Use a tight list for simple enumerations of short items. Leave no blank lines between sibling items.

- Use a loose list if any item includes an explanation, a continuation paragraph, a formula, an image, a code block, or a nested list. Leave exactly one blank line between sibling items.

- Preserve indentation and keep supporting blocks attached to their parent item. Do not insert list-spacing blank lines inside fenced code blocks, Markdown tables, or other non-list structures.

## Headings

Use sentence case for all English headings, preserving proper names and abbreviations. Use decimal numbering that carries the parent number into each child heading:

```markdown
# 1. Topic
## 1.1 Subtopic
### 1.1.1 Detail
#### 1.1.1.1 Further detail
```

Restart sibling numbering at 1 under each new parent. Use one space between the numeric prefix and heading text. The first-level prefix ends in a period; deeper prefixes have no trailing period.

## Note directory and file naming

Use `Notes/` as the root when creating a note library. For new English libraries, use Arabic decimal numbering by depth, such as `Notes/1. Foundations/1.1 Core concepts.md`. Number siblings in reading order and inherit the parent prefix. Use directories for topics with subordinate notes and files for leaves. Keep titles concise and use sentence case. Keep filesystem numbering independent of headings inside files. Do not rename existing notes solely to enforce this convention. Name asset directories after their note with `.assets` appended.

## English terminology

Use established English terminology. Ordinary common nouns use lowercase in prose; preserve proper names, abbreviations, and identifiers such as `LaTeX`, `CPU`, `read_file()`, and `FileReader`. Introduce conventional abbreviations when useful. Preserve hyphens and source code spelling.

## LaTeX formulas

- Enclose inline formulas in single dollar signs without spaces immediately inside them, as in `$a=b$`.

- By default, place one space outside each inline formula between the complete formula and adjacent text, as in `when $a=b$ holds`. Omit these outside spaces only when the user explicitly requests it, as in `when$a=b$holds`.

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

- Use standard Markdown tables with bold header text. 

- Leave body cells unbolded unless specific keywords or other content need emphasis.

- Format code, parameters, and paths inside cells as inline code.

Example table:

```markdown
| **Item** | **Description** |
|---|---|
| Input | Data to process |
| Output | Processed results |
| Configuration | Settings in `config.json` |
```

## Code blocks

- Introduce each code block with a short sentence explaining its purpose.

- Specify the actual language after the opening fence, such as `python` or `json`. Use `shell` uniformly for commands intended to be entered in a terminal, regardless of whether the current machine uses zsh, Bash, PowerShell, or another shell. Use `text` for output, diagrams, pseudocode, and other plain text.

- Keep newly written examples short, relevant, and runnable in the stated environment. Explicitly label pseudocode.

- Include expected output or verification steps when useful for procedural notes.

- Do not append filler after a code block.

Example code block:

````markdown
Print a message:

```python
print("Hello")
```
````

## Callouts and conclusions

Use ordinary Markdown blockquotes to highlight a conclusion, condition, or common mistake when needed. Do not require a fixed set of callouts in every note.

Example blockquote:

```markdown
> The input file must already exist
```
