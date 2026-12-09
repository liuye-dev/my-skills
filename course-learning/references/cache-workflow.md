# Cache Workflow

## Reusable Code and Workspace Jobs

Keep generic implementations in this skill's `scripts/` directory. Do not insert a course name, source path, fixed page count, topic range, source hash, or reviewed observation into them.

| Skill script | Purpose |
| --- | --- |
| `cache_common.py` | Hashes, source copies, cache selection, JSON, PNG checks, local links |
| `cache_pdf.py` | PDF native text, annotations, media, complete-page rendering and validation |
| `cache_pptx.py` | PPTX text, speaker notes, hidden slides, media and validation |
| `office_cli.py` | Cross-platform LibreOffice/Poppler conversion and full-slide PNG rendering |
| `run_cache.py` | Runner template, copied into each job as `run.py` |
| `make_workspace_tools.py` | Instantiate only the helpers needed for the supplied source formats |

For actual use, create a job at `<workspace>/cache/_tools/<job>/`. The generated `run.py`, copied helpers, and `job.json` are the workspace's own scripts. They can be adapted for that task without changing the skill or other courses. Copied helpers remain usable after the skill is updated; `template-provenance.json` records their original hashes. If task-specific logic is needed, add it beside `run.py`, for example a script that adds verified topic ranges. Do not copy such one-off finalizers back into the skill.

`make_workspace_tools.py` refuses an existing job directory. Reuse an existing job for the same inputs, inspect and deliberately edit its configuration, or choose a new job name. Do not automatically overwrite local customizations. Changes to reusable logic should be made in the skill and validated before being adopted by an existing job.

## Dependencies and Source Formats

In Codex desktop, use `load_workspace_dependencies` to locate runtimes and libraries. Resolve input, workspace and tool paths before execution; runtime paths may be written into a workspace job's configuration but not into the generic code. Run Python entry points with the resolved interpreter on both macOS and Windows. Keep reusable and generated workspace tools as `.py` files; do not create `.sh`, `.ps1`, `.bat`, or `.cmd` helpers.

- **PDF:** pypdf and Pillow for extraction/checks; Poppler `pdftoppm` for original-page rendering. Supply `--renderer` if it is not on PATH. Read the PDF skill when applicable. No OCR engine is bundled; native extraction does not cover all text inside images.
- **PPTX:** Python standard library for extraction/checks. On macOS and Windows, `office_cli.py` uses LibreOffice to export a temporary PDF, including hidden slides, and Poppler to render fixed-size PNG files. Record the backend and visually sample the result because LibreOffice rendering can differ from Microsoft PowerPoint.
- **Legacy PPT:** the job uses LibreOffice through `office_cli.py` to create a separate PPTX in its `converted/` directory. The final cache retains both `source.ppt` and `source.pptx`, both hashes, the backend, and the conversion relationship. Do not rename `.ppt` to `.pptx` or claim full fidelity for converted content without visual review.
- **Other formats:** choose appropriate extraction/rendering tools and instantiate any task-specific scripts under the same workspace `_tools` convention. Unpaginated sources use meaningful section anchors; audio/video uses timestamps. Do not invent page numbers.

If a renderer is unavailable, run extraction independently with `--extract-only` when possible, report the missing dependency, and deliver a partial cache. A legacy PPT still requires LibreOffice, PowerPoint, or another authorized converter before extraction, with its provenance recorded.

## Workspace Layout

```text
course-workspace/
├── cache/
│   ├── _tools/
│   │   └── import-materials/
│   │       ├── run.py
│   │       ├── job.json
│   │       ├── template-provenance.json
│   │       ├── cache_common.py
│   │       ├── cache_pdf.py          # only when needed
│   │       ├── cache_pptx.py         # only when needed
│   │       ├── office_cli.py          # cross-platform PPT/PPTX backend
│   │       └── results.json         # written by the runner
│   ├── example-document/
│   │   ├── source.pdf
│   │   ├── README.md
│   │   ├── manifest.json
│   │   ├── pages/page-001.md
│   │   ├── images/page-001.png
│   │   └── media/
│   └── example-slides/
│       ├── source.pptx
│       ├── README.md
│       ├── manifest.json
│       ├── slides/slide-001.md
│       ├── images/slide-001.png
│       └── media/
├── Project/                       # only for requested assignments
├── temp/                          # disposable task intermediates
└── temp-note.md                   # current working note
```

Use `temp/` for task-level, non-durable artifacts such as sampled page images, scratch extracts, conversion intermediates, and comparison outputs. Keep reproducible jobs, source copies, manifests, indexes, and reusable derived assets under `cache/`. A tool may still use the operating system's temporary directory for self-cleaning internal scratch space, but user-inspectable course intermediates belong under the workspace's `temp/` directory.

Use at least three digits in page/slide identifiers. Preserve actual file order, covers, contents, dividers, blank pages and hidden slides. Keep PDF page labels or printed numbering separate from actual page numbers.

Create a source-named directory; if occupied by other content, use a source-hash suffix. A matching hash may also be found in a differently named existing cache. Never overwrite a directory with unknown provenance.

## Metadata Lifecycle

Cache metadata is written for cache operations, not study sessions. It should answer stable questions about the cached material:

- What source was cached, where did it come from, and what is its hash?
- What pages, slides, sections, media, annotations, notes, or attachments were extracted?
- Which derived assets were generated, with what tools and settings?
- Which stages are complete, partial, unavailable, or known to be limited?
- What quality checks were performed as part of creating or deliberately maintaining the cache?

Create or update metadata when initially building a cache, continuing an incomplete extraction/render/OCR stage, adding or replacing derived cache assets, or explicitly validating, migrating, repairing, or rebuilding the cache. A read-only validation should not rewrite files unless the task includes synchronizing or repairing metadata.

Once a cache operation is complete, its metadata is a durable processing snapshot and guidance for later use. Do not use it as a learning-progress tracker. Ordinary note creation must not record which pages were read, append study-session observations, change visual-review fields, rewrite indexes, or modify job scripts and results. Visual inspection performed only to verify a study note is ephemeral. If it exposes a possible cache defect, report the defect and keep the cache unchanged until cache maintenance is requested.

## Instantiate and Run

The following commands are templates. Substitute resolved paths from the current environment. `python` means the discovered interpreter. The generator is the only helper normally executed directly from the skill; processing runs from the generated workspace scripts.

```shell
<python> <skill>/scripts/make_workspace_tools.py --workspace <workspace> --name import-materials --source <source-a.pdf> <source-b.pptx> --renderer <pdftoppm-executable> --office <soffice-executable>
<python> <workspace>/cache/_tools/import-materials/run.py
```

Replace `<python>` and all paths with values resolved on the current machine. `--renderer` and `--office` are optional when `pdftoppm` and `soffice` or `libreoffice` are on PATH. The generator accepts PDF, PPTX and PPT in the same job, copies only required Python helpers, and stores input and optional tool paths in `job.json`. The runner reports each resulting cache directory and records per-source results or failures in `results.json`. It continues with independent inputs after a source failure and exits nonzero if any source fails. Inspect every result and any `partial` status; a zero exit code alone does not prove full extraction or review.

To extract first and render later:

```shell
<python> <workspace>/cache/_tools/import-materials/run.py --extract-only
<python> <workspace>/cache/_tools/import-materials/run.py
```

Rerunning reuses a matching validated extraction and generates missing page images. It does not rewrite existing page Markdown or reviewed annotations. Missing/corrupt text or media is reported for deliberate repair, not silently regenerated over annotations. An interrupted conversion without a valid conversion fingerprint also requires inspection before reuse.

## PDF Operations

For targeted operations, use the instantiated worker:

```shell
<python> <job>/cache_pdf.py extract --source <source.pdf> --cache-root <workspace>/cache
<python> <job>/cache_pdf.py render --cache <pdf-cache> --renderer <pdftoppm-executable>
<python> <job>/cache_pdf.py check --cache <pdf-cache>
```

`render --pages 1 12 --overwrite` replaces only selected page images. Without `--overwrite`, existing images are checked and preserved. `check --allow-missing-images` permits a staged cache while still validating existing files.

PDF extraction records native text, source and copy hashes, metadata, page labels, dimensions, embedded images, extractable attachments, and annotation/external-resource information. Rich-media streams that are not decoded are reported as limitations. The source PDF preserves their original bytes. Images use the PDF crop box, account for rotation, and default to 1600 pixels wide at the original aspect ratio.

Native extracted text stays separate from OCR or manual transcription. During cache creation or explicit cache QA, check figure labels, formulas and table relationships against the full-page images; record only those cache-QA observations in the page's separate review section and update the manifest's visual-review field only for pages reviewed within that cache operation. Do not persist visual checks performed for ordinary study-note writing.

## PPT/PPTX Operations

For an existing PPTX or targeted slide operations:

```shell
<python> <job>/cache_pptx.py extract --source <source.pptx> --cache-root <workspace>/cache
<python> <job>/office_cli.py render --cache <pptx-cache> --office <soffice-executable> --renderer <pdftoppm-executable>
<python> <job>/cache_pptx.py check --cache <pptx-cache>
```

PPTX uses the presentation's actual relationship order, not lexical ZIP filenames. It retains hidden slides, extractable speaker notes and embedded media. Static images do not capture animation or establish that video/audio has been reviewed. External resources are recorded but not fetched.

`office_cli.py render --pages 1 12 --overwrite` rerenders selected slides on macOS or Windows. Tool-path options may be omitted when the executables are on PATH. The checker supports `--allow-missing-images` for staged work. For legacy PPT, prefer the job runner so the original copy, conversion backend, and hash relationship are registered automatically; running a conversion helper alone does not establish a complete cache.

## Indexes, Review and Cleanup

- Each source index links to every page/slide; use relative links and URL-encode path characters as needed. Create or update a workspace-level `cache/README.md` only when useful for navigation. The runner does not overwrite an existing curated course index.
- Check the cover and contents before assigning chapter titles. Verify topic ranges against actual content starts rather than contents-page mentions.
- Preserve dates, units and extraction results. Keep reviewed notes separate; do not turn source statements into independently verified claims.
- Keep cache QA separate from study activity. Do not update metadata merely because a later note consulted or visually checked a page or slide.
- Source-copy preservation is separate from note backups. Do not automatically back up `temp-note.md`.
- Retain useful job scripts and configuration for repeatable processing. On requested cleanup, remove obsolete job-specific patches, completed QA images and unneeded conversions as appropriate; retain `source.ppt`/`source.pptx` and their conversion metadata if needed for provenance. Do not treat all `_tools` contents as disposable.
- On authorized cache deletion or renaming, verify resolved targets stay within the intended workspace and update indexes, manifests and notes that reference the affected paths.

## Validation Limits

PDF validation checks the source-copy hash, source page count and geometry, numbering and file mappings, PNG integrity and decoding, media/attachment hashes, and local links. PPTX validation checks source and optional original-PPT hashes, slide count/sequence, file sets, media, links, PNG chunk checksums and dimensions.

Neither checker proves text extraction accuracy, correct OCR, animation playback, chart interpretation, or topic boundaries. Report automated validation, visual sampling, and unreviewed content separately. Existing caches with different schemas may require a local adapter; do not rewrite their manifests merely to make a checker pass.

When changing reusable helpers, run `<python> <skill>/tests/test_cache_tools.py` with pypdf, Pillow, reportlab, python-pptx, LibreOffice and Poppler available. The tests use isolated synthetic fixtures to check rotated/cropped/blank PDF pages, attachments, version isolation, annotation preservation, hidden slides, speaker notes, cross-platform LibreOffice conversion/rendering, and workspace job behavior.
