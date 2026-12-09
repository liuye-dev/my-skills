---
name: course-learning
description: Organize course materials into traceable page or section caches and create Chinese Markdown study notes on requested topics. Use for course material extraction, cache reuse, topic summaries, and revision notes across subjects and source formats.
---

# Course learning

Support learning within a course workspace by organizing source materials and producing focused study notes. These skill instructions are written in English; write study notes in Chinese by default, following tech-notes-zh, unless the user explicitly requests another language.

## Workspace and scope

Treat the current course project's root directory as the course workspace. Resolve the following paths from that root, not from the source file's directory or this skill's installation directory:

- `cache/`: source copies and traceable extracts, organized by source name.

- `cache/_tools/<job>/`: scripts and configuration instantiated for a specific caching task.

- `Project/`: coursework and assignments. Inspect or modify it only when a requested assignment task requires it.

- `temp-note.md`: the default destination for the current topic's working notes.

- `temp/`: disposable, task-scoped intermediate files that do not belong in the durable cache or final coursework.

Perform only the requested work: cache materials, use an existing cache to write notes, or combine the two. Create directories and files only as needed.

Keep these conventions in this skill rather than automatically creating `AGENTS.md` or copying the rules into course workspaces. Follow explicit user requirements and any applicable higher-priority instructions.

## Source materials and caching

Before creating, validating, migrating, or repairing a cache, read [Cache Workflow](references/cache-workflow.md). The skill's `scripts/` directory holds reusable PDF and PPT/PPTX code. For actual course work, use `scripts/make_workspace_tools.py` to create a self-contained job under the current workspace's `cache/_tools/<job>/`, then run and adapt that local job. Keep course paths, selected pages, topic ranges, and reviewed observations out of the reusable skill scripts. Keep reusable and generated cache tools in Python; do not create shell, batch, or PowerShell scripts. PDF uses pypdf/Pillow/Poppler. PPTX extraction uses the standard library; rendering and legacy PPT conversion use a platform-detected LibreOffice/Poppler path on macOS or Windows.

### Cache metadata lifecycle

Cache metadata describes the source and the cache-generation state. Create or update it only when the task itself creates, extends, migrates, repairs, rebuilds, or explicitly synchronizes a cache after validation. Appropriate metadata includes source provenance and hashes, page or section mappings, generated assets, extraction or rendering status, limitations, and quality checks performed as part of that cache operation.

Treat an existing cache as read-only during ordinary study-note work. Reading cached text, OCR, figures, tables, or full-page images to understand a topic does not make the study session part of the cache metadata. Do not update manifests, indexes, page or slide review sections, job results, configurations, or workspace caching scripts merely because material was consulted or visually checked for a note. If note preparation reveals a likely cache defect, report it; repair the cache only when the user requests cache maintenance or the current task explicitly includes it.

Metadata is a durable description of the cached source, not a log of learning activity, viewed pages, completed topics, or temporary-note progress.

- For paginated sources, preserve the actual page order and number pages from 1. Retain covers, contents pages, section dividers, blank pages, and hidden slides.

- For PPTX, use `slides/slide-001.md` and `images/slide-001.png`. For PDF and other paginated documents, use `pages/page-001.md` and `images/page-001.png`. Use at least three digits and matching identifiers for a page's text and image.

- For sources without fixed pages, split at useful chapter, heading, or paragraph boundaries and retain source locations. For audio or video transcripts, use timestamps rather than invented page numbers.

- Preserve source copies, provenance, SHA-256 hashes, page or section indexes, and extractable notes and embedded media. Source copies support traceability and are separate from temporary-note backups.

- Render complete pages at a default width of 1600 pixels while preserving each page's aspect ratio. Do not pass off a layout reconstructed from extracted text as an original-page rendering.

- Static page images do not capture animations or establish that untranscribed audio or video has been reviewed. Record external resources separately from cached material.

- Prefer a complete cache matching the source and hash. Store changed versions separately; do not silently overwrite older versions or reviewed annotations.

- Check the actual cover and contents when assigning a chapter or topic; a filename alone does not establish what a file contains.

- Existing caches in legacy locations can be read without migration. Put new caches under `cache/`; migrate existing ones only when requested, updating affected references.

- Verify sequence, file counts, images, media, links, and source-copy hashes. Report incomplete extraction or rendering accurately.

## Study notes

Use loose lists in generated study notes, with exactly one blank line between sibling items at every nesting level.

1. Locate the requested topic using indexes, headings, source text, and page images. Distinguish a contents-page mention from the topic's actual start. Combine repeated or progressively revealed material without duplicating it.

2. Read relevant text, notes, figures, and tables. Check formulas, classification relationships, and charts against the source image because extracted text order may differ from visual reading order.

3. Review important image content directly or verify OCR against the image for the current note. Preserve dates, units, denominators, legends, and relationships; mark unclear details as uncertain instead of guessing. Keep this verification in the note-writing task and do not persist it back into cache metadata unless the task explicitly includes cache quality assurance or repair.

4. Read and follow [tech-notes-zh](../tech-notes-zh/SKILL.md) for Chinese notes or [tech-notes-en](../tech-notes-en/SKILL.md) for English notes. If its location has changed, look it up in the available skill catalog. If it is unavailable, report the missing formatting dependency and continue independent caching work; do not claim to have followed unread instructions.

5. Write the notes in Chinese unless the user explicitly requests otherwise. Retain necessary original-language terminology, names, quotations, code, and identifiers.

6. Treat the requested topic as the scope of the whole note. Begin internal sections with headings such as `# 一、具体主题`, without an extra enclosing title that repeats the requested topic or source chapter number. A short introductory conclusion and source reference may precede the sections.

7. Organize explanations around the subject's concepts, methods, processes, comparisons, or common mistakes as appropriate. Do not merely copy pages in sequence. Distinguish source content from added explanations, examples, and inferences.

8. When source locations help the reader, cite page or section numbers in plain text. Do not add links to cached course materials in study notes unless the user explicitly requests them; keep navigable links in cache indexes. Preserve the original dates, units, and measurement definitions. A source's filename date is not necessarily a data collection date; research updates separately when requested.

## Temporary notes

- Write to the course root's `temp-note.md` unless the user specifies another destination.

- For a new topic, replace the previous contents by default rather than accumulating a course-wide notebook.

- For a correction or addition to the current topic, read the existing note and update the requested parts. Append when explicitly requested.

- Do not automatically create backups, historical copies, or snapshots when updating `temp-note.md`. Back it up only when the user explicitly asks.

- Apply a formatting correction to the current relevant note and subsequent work.

- If the user asks for content in chat or for review first, provide it in the conversation and wait for a writing instruction before updating a file.

## Temporary files

- Put task-level intermediate files under the course root's `temp/` directory. Prefer a clearly named subdirectory such as `temp/<job>/` when a task creates multiple files.

- Use `temp/` for disposable artifacts such as sampled page images, scratch extracts, conversion intermediates, and comparison outputs. Keep source copies, manifests, reusable processing results, and reproducible cache jobs under `cache/`.

- Do not treat `temp/` as the note destination; the current working note belongs in `temp-note.md`.

- A tool may use the operating system's temporary directory internally when required, but user-inspectable course intermediates should be placed under the workspace's `temp/` directory.

- Remove only temporary files created for the current task when cleanup is appropriate. Do not delete unrelated contents from `temp/`.

## Verification and delivery

- Check topic coverage, source references, factual details, heading scope, and formatting against the selected language-specific technical-notes skill.

- For caching-only tasks, return the cache index. For note-writing tasks, return the note file. Briefly explain material omissions or limitations.

- For note-writing tasks based on an existing cache, modify only the requested note destination unless the user explicitly requests another change. Cache contents and metadata remain read-only.

- Carry out routine caching and authorized note updates without adding a separate confirmation step.

- Keep examples and workflows independent of any particular course, institution, textbook, or machine-specific absolute path.

- Keep workspace scripts needed to reproduce the current cache. On requested cleanup, distinguish these from obsolete one-off patches and QA images; remove obsolete caches or rename directories only within the authorized scope and update their references.
