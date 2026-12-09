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

## Markdown and prose

- Use standard Markdown by default. Use platform-specific HTML only when explicitly requested.

- Remove copied font settings, colors, fixed font sizes, redundant blank lines, and other formatting artifacts.

- Omit terminal periods in ordinary paragraphs and list items. Preserve punctuation in code, original error messages, and verbatim quotations.

- Bold only keywords, commands, operators, risks, or conclusions that need emphasis; avoid bolding entire sentences. Keep bold markers tight: `**关键词**`.

- Separate headings, paragraphs, lists, and code blocks with the blank lines needed for valid Markdown.

## Lists

Use loose-list formatting for every ordered and unordered list in generated or revised notes.

- Place exactly one blank line between consecutive sibling list items.

- Treat each list item as a complete block. Keep continuation paragraphs, formulas, code blocks, and nested lists attached to their parent item, then place the blank line before the next sibling item.

- Apply the rule at every nesting level while preserving indentation. Do not insert list-spacing blank lines inside fenced code blocks, Markdown tables, or other non-list structures.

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
