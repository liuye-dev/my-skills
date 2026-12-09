"""Extract and verify a source-faithful PPTX cache using the standard library."""
import argparse
import hashlib
import json
import posixpath
import re
import sys
import zipfile
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree as ET

from cache_common import sha256, load_manifest, choose_directory, png_size, check_links, fenced

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}


def rels(z, part):
    name = posixpath.join(posixpath.dirname(part), '_rels', posixpath.basename(part) + '.rels')
    return ({r.attrib['Id']: r.attrib for r in ET.fromstring(z.read(name))}
            if name in z.namelist() else {})


def resolve(part, target):
    return posixpath.normpath(posixpath.join(posixpath.dirname(part), target)).lstrip('/')


def paragraphs(root):
    result = []
    for p in root.findall('.//a:p', NS):
        text = ''.join(n.text or '' if n.tag == '{' + NS['a'] + '}t' else
                       '\n' if n.tag == '{' + NS['a'] + '}br' else
                       '\t' if n.tag == '{' + NS['a'] + '}tab' else '' for n in p.iter()).strip()
        if text:
            result.append(text)
    return result


def extract(source, root):
    source = source.resolve(strict=True)
    if source.suffix.lower() != '.pptx':
        raise ValueError('Input must be a .pptx file; convert older formats first.')
    digest = sha256(source)
    out, reuse = choose_directory(root.resolve(), source.stem, digest)
    if reuse:
        report = check(out, allow_missing_images=True)
        return {'cache': str(out), 'reused': True, 'verification': report}
    with zipfile.ZipFile(source) as z:
        pres = ET.fromstring(z.read('ppt/presentation.xml'))
        presentation_rels = rels(z, 'ppt/presentation.xml')
        parts = [resolve('ppt/presentation.xml', presentation_rels[s.attrib['{' + NS['r'] + '}id']]['Target'])
                 for s in pres.findall('p:sldIdLst/p:sldId', NS)]
        if not parts:
            raise ValueError('Presentation has no slides.')
        size = pres.find('p:sldSz', NS)
        width, height = int(size.attrib['cx']), int(size.attrib['cy'])
        manifest = {'schema_version': 2, 'source_type': 'pptx', 'source_copy': 'source.pptx',
                    'source': str(source), 'sha256': digest,
                    'slide_count': len(parts), 'slide_size_emu': [width, height],
                    'render_width': 1600, 'media_sha256': {}, 'slides': []}
        for folder in ('slides', 'images', 'media'):
            (out / folder).mkdir(parents=True, exist_ok=True)
        # Copy bytes without inherited mark-of-the-web streams or changing the source.
        with source.open('rb') as src, (out / 'source.pptx').open('xb') as dst:
            for block in iter(lambda: src.read(1024 * 1024), b''):
                dst.write(block)
        if sha256(out / 'source.pptx') != digest:
            raise ValueError('Source changed while copying; do not use this incomplete cache.')
        for name in z.namelist():
            if name.startswith('ppt/media/') and not name.endswith('/'):
                media_name = posixpath.basename(name)
                data = z.read(name)
                with (out / 'media' / media_name).open('xb') as f:
                    f.write(data)
                manifest['media_sha256'][media_name] = hashlib.sha256(data).hexdigest()
        index = [f'# {source.stem}：逐页缓存', '', f'来源：`{source}`', '',
                 f'共 {len(parts)} 页，页码按原课件实际顺序编号，包含隐藏页', '',
                 '- `source.pptx`：原课件完整副本',
                 '- `slides/`：逐页文字、备注、页面图片和媒体链接',
                 '- `images/`：逐页完整 PNG；需执行渲染脚本生成',
                 '- `media/`：内嵌原始图片、视频等',
                 '- `manifest.json`：来源、哈希、页码和内容对应关系', '',
                 'PNG 为静态页面，不包含动画过程；视频保留原始媒体，未自动转录', '',
                 '| **页码** | **页面状态** | **文字** | **图片** |', '| --- | --- | --- | --- |']
        for page, part in enumerate(parts, 1):
            slide = ET.fromstring(z.read(part))
            text = paragraphs(slide)
            notes, media, external = [], [], []
            for rel in rels(z, part).values():
                kind = rel['Type'].rsplit('/', 1)[-1]
                if rel.get('TargetMode') == 'External':
                    if kind in ('image', 'audio', 'video', 'media', 'hyperlink'):
                        external.append(rel['Target'])
                    continue
                target = resolve(part, rel['Target'])
                if kind == 'notesSlide':
                    for shape in ET.fromstring(z.read(target)).findall('.//p:sp', NS):
                        ph = shape.find('p:nvSpPr/p:nvPr/p:ph', NS)
                        if ph is not None and ph.get('type') == 'body':
                            notes.extend(paragraphs(shape))
                if target.startswith('ppt/media/'):
                    media.append(posixpath.basename(target))
            media = list(dict.fromkeys(media))
            stem = f'slide-{page:03d}'
            hidden = slide.get('show', '1') in ('0', 'false')
            content = [f'# 第 {page} 页', f'![第 {page} 页](../images/{stem}.png)']
            if hidden:
                content.append('原课件隐藏页，保留原始位置')
            content += ['## 页面文字', fenced('\n\n'.join(text)) if text else '（本页无可提取文字，请查看页面图片）']
            if notes:
                content += ['## 演讲者备注', fenced('\n\n'.join(notes))]
            if media:
                content += ['## 原始媒体', '\n'.join(f'- [{m}](../media/{quote(m)})' for m in media)]
            if external:
                content += ['## 外部资源（未访问或缓存）', '\n'.join(f'- `{u}`' for u in external)]
            (out / 'slides' / f'{stem}.md').write_text('\n\n'.join(content) + '\n', encoding='utf-8')
            manifest['slides'].append({'page': page, 'part': part, 'text': text, 'notes': notes,
                                       'media': media, 'external_media': external, 'hidden': hidden})
            index.append(f'| {page} | {"隐藏" if hidden else "普通"} | [文字](slides/{stem}.md) | [PNG](images/{stem}.png) |')
        (out / 'README.md').write_text('\n'.join(index) + '\n', encoding='utf-8')
        (out / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return {'cache': str(out), 'reused': False, 'slide_count': len(parts), 'rendering': 'pending'}


def check(cache, allow_missing_images=False):
    cache = cache.resolve(strict=True)
    m = load_manifest(cache)
    if sha256(cache / 'source.pptx') != m['sha256']:
        raise ValueError('Source-copy SHA-256 does not match manifest.')
    if m.get('original_source'):
        original = m['original_source']
        if sha256(cache / original['copy']) != original['sha256']:
            raise ValueError('Original PPT source-copy SHA-256 mismatch.')
    pages = [s['page'] for s in m['slides']]
    if pages != list(range(1, m['slide_count'] + 1)):
        raise ValueError('Page sequence does not match slide count.')
    expected_md = {f'slide-{i:03d}.md' for i in pages}
    expected_png = {f'slide-{i:03d}.png' for i in pages}
    if {p.name for p in (cache / 'slides').glob('slide-*.md')} != expected_md:
        raise ValueError('Slide Markdown file set does not match manifest.')
    actual_png = {p.name for p in (cache / 'images').glob('slide-*.png')}
    missing = sorted(expected_png - actual_png)
    if actual_png - expected_png or (missing and not allow_missing_images):
        raise ValueError(f'PNG file set does not match manifest; missing: {len(missing)}.')
    with zipfile.ZipFile(cache / 'source.pptx') as z:
        pres = ET.fromstring(z.read('ppt/presentation.xml'))
        if len(pres.findall('p:sldIdLst/p:sldId', NS)) != m['slide_count']:
            raise ValueError('Slide count differs from source PPTX.')
        size = pres.find('p:sldSz', NS)
        ratio = int(size.attrib['cy']) / int(size.attrib['cx'])
    render_width = m.get('render_width', 1600)
    dimensions = (render_width, round(render_width * ratio))
    for name in actual_png:
        if png_size(cache / 'images' / name) != dimensions:
            raise ValueError(f'Unexpected dimensions: {name}, expected {dimensions}.')
    for name, digest in m.get('media_sha256', {}).items():
        if sha256(cache / 'media' / name) != digest:
            raise ValueError(f'Media checksum mismatch: {name}')
    for slide in m['slides']:
        for name in slide['media']:
            if not (cache / 'media' / name).is_file():
                raise ValueError(f'Missing media: {name}')
    check_links([cache / 'README.md'] + sorted((cache / 'slides').glob('slide-*.md')),
                [cache / 'images' / name for name in missing] if allow_missing_images else [])
    return {'slide_count': len(pages), 'image_count': len(actual_png),
            'missing_images': len(missing), 'status': 'partial' if missing else 'complete'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    p = subs.add_parser('extract')
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--cache-root', type=Path, required=True)
    p = subs.add_parser('check')
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--allow-missing-images', action='store_true')
    args = parser.parse_args()
    try:
        result = (extract(args.source, args.cache_root) if args.command == 'extract'
                  else check(args.cache, args.allow_missing_images))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, ET.ParseError, zipfile.BadZipFile) as error:
        print(f'ERROR: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
