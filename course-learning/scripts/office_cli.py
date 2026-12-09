"""Cross-platform LibreOffice/Poppler helpers for PPT/PPTX caching."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.etree import ElementTree as ET

from cache_common import load_manifest, png_size, sha256


def find_executable(explicit, names, label):
    if explicit:
        candidate = Path(explicit).expanduser()
        if candidate.is_file():
            return str(candidate.resolve())
        located = shutil.which(str(explicit))
        if located:
            return located
        raise FileNotFoundError(f'{label} executable not found: {explicit}')
    for name in names:
        located = shutil.which(name)
        if located:
            return located
    raise FileNotFoundError(f'{label} executable not found; supply its path explicitly.')


def find_office(explicit=None):
    return find_executable(explicit, ('soffice', 'libreoffice'), 'LibreOffice')


def find_renderer(explicit=None):
    return find_executable(explicit, ('pdftoppm',), 'Poppler pdftoppm')


def run(command):
    result = subprocess.run([str(x) for x in command], text=True, capture_output=True)
    if result.returncode:
        detail = (result.stderr or result.stdout).strip()
        raise RuntimeError(f'Command failed ({result.returncode}): {detail}')
    return result


@contextmanager
def office_convert(source, target_suffix, office=None, filter_name=None):
    source = Path(source).resolve(strict=True)
    office = find_office(office)
    with tempfile.TemporaryDirectory(prefix='course-office-convert-') as temporary:
        folder = Path(temporary)
        conversion = target_suffix.lstrip('.')
        if filter_name:
            conversion += ':' + filter_name
        run([office, '--headless', '--convert-to', conversion, '--outdir', folder, source])
        outputs = list(folder.glob('*' + target_suffix))
        if len(outputs) != 1:
            raise RuntimeError(f'LibreOffice produced {len(outputs)} {target_suffix} files; expected one.')
        yield outputs[0]


def convert_legacy(source, output, office=None):
    source, output = Path(source).resolve(strict=True), Path(output).resolve()
    if source.suffix.lower() != '.ppt':
        raise ValueError('Input must be a legacy .ppt file.')
    if output.suffix.lower() != '.pptx':
        raise ValueError('Output must be .pptx.')
    if output.exists():
        raise FileExistsError('Conversion output already exists; inspect it before reuse.')
    output.parent.mkdir(parents=True, exist_ok=True)
    with office_convert(source, '.pptx', office) as converted:
        shutil.move(str(converted), output)
    return output


def pdf_page_count(pdf, renderer):
    renderer = Path(renderer)
    executable = 'pdfinfo.exe' if renderer.suffix.lower() == '.exe' else 'pdfinfo'
    sibling = renderer.with_name(executable)
    pdfinfo = str(sibling) if sibling.is_file() else shutil.which(executable)
    if not pdfinfo:
        raise FileNotFoundError('Poppler pdfinfo is required beside pdftoppm or on PATH.')
    result = run([pdfinfo, pdf])
    match = re.search(r'^Pages:\s+(\d+)\s*$', result.stdout, re.MULTILINE)
    if not match:
        raise RuntimeError('Could not read the exported PDF page count.')
    return int(match.group(1))


def pptx_slide_size(source):
    namespace = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}
    with zipfile.ZipFile(source) as archive:
        root = ET.fromstring(archive.read('ppt/presentation.xml'))
    size = root.find('p:sldSz', namespace)
    if size is None:
        raise ValueError('PPTX presentation size is missing.')
    return int(size.attrib['cx']), int(size.attrib['cy'])


def render(cache, office=None, renderer=None, pages=(), overwrite=False):
    cache = Path(cache).resolve(strict=True)
    manifest = load_manifest(cache)
    source = cache / 'source.pptx'
    if sha256(source) != manifest['sha256']:
        raise ValueError('Source-copy SHA-256 does not match manifest.')
    page_count = int(manifest['slide_count'])
    requested = list(dict.fromkeys(int(page) for page in pages)) or list(range(1, page_count + 1))
    if any(page < 1 or page > page_count for page in requested):
        raise ValueError('Requested page is outside the presentation.')
    images = cache / 'images'
    images.mkdir(parents=True, exist_ok=True)
    pending = [page for page in requested if overwrite or not (images / f'slide-{page:03d}.png').exists()]
    if not pending:
        return {'requested': len(requested), 'rendered': 0, 'status': 'already_complete'}

    office = find_office(office)
    renderer = find_renderer(renderer)
    options = json.dumps({'ExportHiddenSlides': {'type': 'boolean', 'value': 'true'}}, separators=(',', ':'))
    width = int(manifest.get('render_width', 1600))
    slide_width, slide_height = map(int, manifest.get('slide_size_emu') or pptx_slide_size(source))
    height = round(width * slide_height / slide_width)

    with tempfile.TemporaryDirectory(prefix='course-slide-render-') as temporary:
        folder = Path(temporary)
        run([office, '--headless', '--convert-to', 'pdf:impress_pdf_Export:' + options,
             '--outdir', folder, source])
        outputs = list(folder.glob('*.pdf'))
        if len(outputs) != 1:
            raise RuntimeError(f'LibreOffice produced {len(outputs)} PDF files; expected one.')
        pdf = outputs[0]
        if pdf_page_count(pdf, renderer) != page_count:
            raise ValueError('Rendered PDF page count differs from the source; hidden slides may be missing.')
        for done, page in enumerate(pending, 1):
            prefix = folder / f'slide-{page:03d}'
            run([renderer, '-f', page, '-l', page, '-singlefile', '-png',
                 '-scale-to-x', width, '-scale-to-y', height, pdf, prefix])
            generated = prefix.with_suffix('.png')
            if png_size(generated) != (width, height):
                raise ValueError(f'Unexpected rendered dimensions for page {page}.')
            generated.replace(images / f'slide-{page:03d}.png')
            if done % 25 == 0:
                print(f'Exported {done} of {len(pending)} requested pages', flush=True)
    return {'requested': len(requested), 'rendered': len(pending),
            'width': width, 'height': height, 'backend': 'libreoffice-poppler'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('convert')
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--office')
    p = sub.add_parser('render')
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--office')
    p.add_argument('--renderer')
    p.add_argument('--pages', type=int, nargs='*', default=[])
    p.add_argument('--overwrite', action='store_true')
    args = parser.parse_args()
    try:
        result = (convert_legacy(args.source, args.output, args.office)
                  if args.command == 'convert'
                  else render(args.cache, args.office, args.renderer, args.pages, args.overwrite))
        print(json.dumps({'result': str(result)} if isinstance(result, Path) else result,
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        print(f'ERROR: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
