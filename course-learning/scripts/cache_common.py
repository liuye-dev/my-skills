"""Shared, format-independent cache primitives. No course or machine defaults."""
import hashlib
import json
from pathlib import Path
import re
import struct
from urllib.parse import unquote, urlsplit
import zlib


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def load_manifest(cache):
    return json.loads((Path(cache) / 'manifest.json').read_text(encoding='utf-8'))


def write_json(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def choose_directory(root, stem, digest):
    root = Path(root).resolve()
    # A renamed/versioned cache can still be reused by its source hash.
    if root.exists():
        for target in sorted(root.iterdir()):
            if target.is_dir() and target.name != '_tools':
                try:
                    if load_manifest(target).get('sha256') == digest:
                        return target, True
                except (OSError, ValueError):
                    pass
    for name in (stem, stem + '--' + digest[:12]):
        target = root / name
        if not target.exists() or (target.is_dir() and not any(target.iterdir())):
            return target, False
    raise ValueError('Cache names are occupied by other or incomplete data; inspect them before repair.')


def copy_source(source, target, digest):
    with Path(source).open('rb') as src, Path(target).open('xb') as dst:
        for block in iter(lambda: src.read(1024 * 1024), b''):
            dst.write(block)
    if sha256(target) != digest:
        raise ValueError('Source changed while copying; cache is incomplete.')


def png_size(path):
    path = Path(path)
    with path.open('rb') as f:
        if f.read(8) != b'\x89PNG\r\n\x1a\n':
            raise ValueError(f'Invalid PNG: {path}')
        size, seen_idat = None, False
        while True:
            head = f.read(8)
            if len(head) != 8:
                raise ValueError(f'Truncated PNG: {path}')
            length, kind = struct.unpack('>I4s', head)
            if length > path.stat().st_size:
                raise ValueError(f'Invalid PNG chunk length: {path}')
            data, crc = f.read(length), f.read(4)
            if len(data) != length or len(crc) != 4 or zlib.crc32(kind + data) & 0xffffffff != struct.unpack('>I', crc)[0]:
                raise ValueError(f'PNG chunk checksum failure: {path}')
            if size is None and (kind != b'IHDR' or length != 13):
                raise ValueError(f'PNG missing header: {path}')
            if kind == b'IHDR':
                size = struct.unpack('>II', data[:8])
            if kind == b'IDAT':
                seen_idat = True
            if kind == b'IEND':
                if not seen_idat or f.read(1):
                    raise ValueError(f'Invalid PNG ending: {path}')
                return size


def check_links(files, allowed_missing=()):
    missing = {Path(p).resolve() for p in allowed_missing}
    for md in files:
        text = md.read_text(encoding='utf-8')
        # Source excerpts are quoted data, not generated navigation links.
        text = re.sub(r'^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$', '', text, flags=re.M | re.S)
        for target in re.findall(r'(?<!\\)\]\(([^\n]+?)\)', text):
            target = target.strip().strip('<>')
            url = urlsplit(target)
            if url.scheme or url.netloc or not url.path:
                continue
            path = (md.parent / unquote(url.path)).resolve()
            if not path.exists() and path not in missing:
                raise ValueError(f'Broken link in {md}: {target}')


def fenced(text, language='text'):
    longest = max((len(x) for x in re.findall(r'`+', text)), default=0)
    fence = '`' * max(3, longest + 1)
    return f'{fence}{language}\n{text.rstrip()}\n{fence}'


def escape_label(text):
    return text.replace('\\', '\\\\').replace('[', '\\[').replace(']', '\\]').replace('|', '\\|')
