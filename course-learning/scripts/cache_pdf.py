"""Extract, render and check PDF caches. Requires pypdf, Pillow and Poppler."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
from urllib.parse import quote

from cache_common import check_links, choose_directory, copy_source, escape_label, fenced, load_manifest, png_size, sha256, write_json


def display_size(page):
    w, h = float(page.cropbox.width), float(page.cropbox.height)
    return [h, w] if page.rotation % 180 else [w, h]


def extract(source, root):
    from pypdf import PdfReader, __version__
    source = Path(source).resolve(strict=True)
    if source.suffix.lower() != '.pdf':
        raise ValueError('Expected a PDF source.')
    digest = sha256(source)
    out, reuse = choose_directory(root, source.stem, digest)
    if reuse:
        return {'cache': str(out), 'reused': True, 'verification': check(out, True)}
    reader = PdfReader(str(source))
    if reader.is_encrypted and not reader.decrypt(''):
        raise ValueError('PDF needs a password; supply an authorized decrypted copy.')
    if not len(reader.pages):
        raise ValueError('PDF has no pages.')
    for folder in ('pages', 'images', 'media'):
        (out / folder).mkdir(parents=True, exist_ok=True)
    copy_source(source, out / 'source.pdf', digest)
    m = {'schema': 'course-learning-pdf-v1', 'source_type': 'pdf', 'source_name': source.name,
         'original_location': str(source), 'source_copy': 'source.pdf', 'sha256': digest,
         'cached_at': datetime.datetime.now().astimezone().isoformat(), 'page_count': len(reader.pages),
         'render_width': 1600, 'tools': {'text': 'pypdf ' + __version__},
         'metadata': {str(k): str(v) for k, v in (reader.metadata or {}).items()},
         'status': {'native_text': 'complete', 'rendering': 'pending', 'ocr': 'not_performed',
                    'visual_review': 'not_reviewed', 'media_transcription': 'not_performed'},
         'attachments': [], 'pages': [], 'limitations': ['未执行 OCR 或外部资源访问；图片内文字可能未提取，需结合完整页面核阅。']}
    known = {}
    labels = reader.page_labels
    for n, page in enumerate(reader.pages, 1):
        ident = f'page-{n:03d}'
        text = page.extract_text() or ''
        title = next((s.strip() for s in text.splitlines() if s.strip() and not s.strip().isdigit()), '无可提取标题')
        media, errors, annotations = [], [], []
        try:
            for img in page.images:
                ih = hashlib.sha256(img.data).hexdigest()
                if ih not in known:
                    file = f'media/{ident}-{ih[:12]}{Path(img.name).suffix or ".bin"}'
                    (out / file).write_bytes(img.data)
                    known[ih] = file
                media.append({'source_image_name': img.name, 'path': known[ih], 'sha256': ih})
        except Exception as error:
            errors.append(str(error))
        for ref in page.get('/Annots', []):
            obj = ref.get_object()
            action = obj.get('/A', {})
            if hasattr(action, 'get_object'):
                action = action.get_object()
            record = {'subtype': str(obj.get('/Subtype', '')), 'contents': str(obj.get('/Contents', '')),
                      'action_type': str(action.get('/S', '')), 'uri': str(action.get('/URI', '')),
                      'file_spec': str(action.get('/F', ''))}
            if obj.get('/Subtype') == '/FileAttachment':
                spec = obj['/FS'].get_object()
                embedded = spec.get('/EF', {})
                if hasattr(embedded, 'get_object'):
                    embedded = embedded.get_object()
                stream = embedded.get('/UF') or embedded.get('/F')
                if stream:
                    data = stream.get_object().get_data()
                    filename = str(spec.get('/UF', spec.get('/F', 'attachment')))
                    file = f'media/{ident}-attachment-{len(annotations):03d}{Path(filename).suffix}'
                    (out / file).write_bytes(data)
                    record['attachment'] = file
                    media.append({'source_image_name': filename, 'path': file, 'sha256': sha256(out / file)})
            if obj.get('/Subtype') in ('/RichMedia', '/Movie', '/Sound', '/Screen'):
                errors.append('页面包含富媒体/音视频注释：仅保留注释信息与原 PDF，未单独解码。')
            annotations.append(record)
        entry = {'number': n, 'pdf_label': labels[n-1], 'title': title,
                 'markdown': f'pages/{ident}.md', 'image': f'images/{ident}.png',
                 'display_size_points': display_size(page), 'text_characters': len(text),
                 'native_text_sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(),
                 'media': media, 'media_errors': errors, 'annotations': annotations, 'visual_review': 'not_reviewed'}
        m['pages'].append(entry)
        body = [f'# 第 {n} 页 · {escape_label(title)}', f'PDF 实际顺序：{n}；PDF 页标签：{labels[n-1]}。',
                f'[返回索引](../README.md) · [源 PDF](../source.pdf#page={n})',
                f'![第 {n} 页完整图片](../images/{ident}.png)', '## 原生提取文字', fenced(text),
                '## 内嵌媒体', '\n'.join(f'- [媒体 {i+1}](../{quote(x["path"])})' for i, x in enumerate(media)) or '未提取到独立媒体。',
                '## 注释与外部资源', fenced(json.dumps(annotations, ensure_ascii=False, indent=2), 'json'),
                '## 核阅记录', '未逐页人工核阅；未进行 OCR。原生文字保留不改写。']
        if errors:
            body += ['## 提取限制', '\n'.join(errors)]
        (out / entry['markdown']).write_text('\n\n'.join(body) + '\n', encoding='utf-8')
    for i, (name, payloads) in enumerate(reader.attachments.items(), 1):
        for j, payload in enumerate(payloads, 1):
            file = f'media/document-attachment-{i:03d}-{j:03d}{Path(name).suffix}'
            (out / file).write_bytes(payload)
            m['attachments'].append({'original_name': name, 'path': file, 'sha256': sha256(out / file)})
    m['embedded_image_file_count'] = len(known)
    m['status']['embedded_images'] = 'partial' if any(p['media_errors'] for p in m['pages']) else 'complete'
    index = [f'# {source.stem}', f'原始位置：`{source}`', '[源文件副本](source.pdf) · [清单](manifest.json)',
             f'SHA-256：`{digest}`', f'共 {len(reader.pages)} 页；页码采用 PDF 实际顺序，包含封面、目录及空白页。',
             '提取原生文字并保留完整页面图片。未执行 OCR、逐页人工核阅或外部资源访问；媒体提取限制详见各页及清单。',
             '| 页码 | 首个可提取标题 | 文字 | 图片 |', '| --- | --- | --- | --- |']
    for p in m['pages']:
        title = escape_label(p['title'])
        index.append(f'| {p["number"]} | {title} | [文字]({p["markdown"]}) | [图片]({p["image"]}) |')
    (out / 'README.md').write_text('\n\n'.join(index[:6]) + '\n\n' + '\n'.join(index[6:]) + '\n', encoding='utf-8')
    write_json(out / 'manifest.json', m)
    return {'cache': str(out), 'reused': False, 'page_count': len(reader.pages), 'rendering': 'pending'}


def render(cache, renderer=None, pages=None, overwrite=False):
    cache = Path(cache).resolve(strict=True)
    m = load_manifest(cache)
    check(cache, True, validate_images=not overwrite)
    executable = renderer or shutil.which('pdftoppm')
    if not executable:
        raise ValueError('Poppler pdftoppm is unavailable; supply --renderer. Text cache remains usable.')
    requested = list(dict.fromkeys(pages or range(1, m['page_count'] + 1)))
    if any(n < 1 or n > m['page_count'] for n in requested):
        raise ValueError('Invalid page number.')
    width = m.get('render_width', 1600)
    from PIL import Image
    from pypdf import PdfReader
    reader = PdfReader(str(cache / 'source.pdf'))
    for n in requested:
        p = m['pages'][n-1]
        target = cache / p['image']
        if target.exists() and not overwrite:
            continue
        prefix = cache / 'images' / ('.render-' + uuid.uuid4().hex)
        result = prefix.with_suffix('.png')
        try:
            rotated = reader.pages[n-1].rotation % 180 != 0
            cmd = [str(executable), '-f', str(n), '-l', str(n), '-singlefile', '-cropbox',
                   '-scale-to-x', '-1' if rotated else str(width),
                   '-scale-to-y', str(width) if rotated else '-1',
                   '-png', str(cache / 'source.pdf'), str(prefix)]
            subprocess.run(cmd, check=True, capture_output=True)
            with Image.open(result) as im:
                im.load()
                expected_height = width * p['display_size_points'][1] / p['display_size_points'][0]
                if im.width != width or abs(im.height - expected_height) > 1:
                    raise ValueError(f'Rendered page {n} has unexpected dimensions {im.size}.')
            result.replace(target)
        finally:
            result.unlink(missing_ok=True)
        p['image_sha256'] = sha256(target)
        p['image_size_pixels'] = list(png_size(target))
    m['status']['rendering'] = 'complete' if all((cache / p['image']).exists() for p in m['pages']) else 'partial'
    m.setdefault('tools', {})['render'] = str(executable)
    write_json(cache / 'manifest.json', m)
    return check(cache, True)


def check(cache, allow_missing_images=False, validate_images=True):
    from pypdf import PdfReader
    from PIL import Image
    cache = Path(cache).resolve(strict=True)
    m = load_manifest(cache)
    if m.get('source_type') != 'pdf' or sha256(cache / 'source.pdf') != m['sha256']:
        raise ValueError('Source type or source-copy SHA-256 mismatch.')
    reader = PdfReader(str(cache / 'source.pdf'))
    pages = m['pages']
    if [p['number'] for p in pages] != list(range(1, len(reader.pages) + 1)) or len(pages) != m['page_count']:
        raise ValueError('Page sequence or count differs from source PDF.')
    if {p.name for p in (cache / 'pages').glob('page-*.md')} != {f'page-{n:03d}.md' for n in range(1, len(pages)+1)}:
        raise ValueError('Markdown file set differs from page sequence.')
    expected_images = {f'page-{n:03d}.png' for n in range(1, len(pages)+1)}
    actual_images = {p.name for p in (cache / 'images').glob('page-*.png')}
    if actual_images - expected_images:
        raise ValueError('Unexpected page images.')
    missing = []
    width = m.get('render_width', 1600)
    for i, p in enumerate(pages, 1):
        if p['markdown'] != f'pages/page-{i:03d}.md' or p['image'] != f'images/page-{i:03d}.png':
            raise ValueError('Page mappings differ from sequence.')
        size = display_size(reader.pages[i-1])
        if size != p['display_size_points']:
            raise ValueError('Page size differs from source.')
        image = cache / p['image']
        if not image.exists():
            missing.append(image)
        elif validate_images:
            w, h = png_size(image)
            with Image.open(image) as im:
                im.load()
            if w != width or abs(h - width * size[1] / size[0]) > 1:
                raise ValueError(f'Unexpected page dimensions: {image}')
            if p.get('image_sha256') and sha256(image) != p['image_sha256']:
                raise ValueError(f'Image SHA-256 mismatch: {image}')
        for media in p['media']:
            if sha256(cache / media['path']) != media['sha256']:
                raise ValueError('Media SHA-256 mismatch.')
    for item in m.get('attachments', []):
        if sha256(cache / item['path']) != item['sha256']:
            raise ValueError('Attachment SHA-256 mismatch.')
    if missing and not allow_missing_images:
        raise ValueError(f'Missing {len(missing)} page images.')
    check_links([cache / 'README.md', *sorted((cache / 'pages').glob('page-*.md'))], missing if allow_missing_images else [])
    errors = sum(len(p.get('media_errors', [])) for p in pages)
    return {'page_count': len(pages), 'image_count': len(pages)-len(missing), 'missing_images': len(missing),
            'media_errors': errors, 'status': 'partial' if missing or errors else 'complete'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    p = subs.add_parser('extract')
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--cache-root', type=Path, required=True)
    p = subs.add_parser('render')
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--renderer')
    p.add_argument('--pages', type=int, nargs='+')
    p.add_argument('--overwrite', action='store_true')
    p = subs.add_parser('check')
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--allow-missing-images', action='store_true')
    a = parser.parse_args()
    try:
        if a.command == 'extract':
            result = extract(a.source, a.cache_root)
        elif a.command == 'render':
            result = render(a.cache, a.renderer, a.pages, a.overwrite)
        else:
            result = check(a.cache, a.allow_missing_images)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as error:
        print(f'ERROR: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
