"""Integration checks using temporary fixtures; no course files are modified.

Run with Python after installing pypdf, Pillow, reportlab, python-pptx, and Poppler.
LibreOffice tests run when soffice is available. PowerPoint COM remains a separate Windows smoke check.
"""
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import cache_pdf
import cache_pptx
import office_cli
from cache_common import load_manifest, sha256
from make_workspace_tools import create


def make_pdf(folder, name='mixed.pdf'):
    from PIL import Image
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject
    from reportlab.pdfgen import canvas
    im = folder / 'figure.png'
    Image.new('RGB', (32, 16), 'navy').save(im)
    memory = io.BytesIO()
    c = canvas.Canvas(memory, pagesize=(320, 180))
    c.drawString(20, 140, '[Source text](not-a-navigation-link)')
    c.drawImage(str(im), 20, 30, width=64, height=32)
    c.linkURL('https://example.invalid/resource', (20, 100, 180, 120))
    c.showPage()
    c.setPageSize((240, 400))
    c.drawString(20, 200, 'Rotated and cropped page')
    c.showPage()
    c.setPageSize((320, 180))
    c.showPage()
    c.save()
    r = PdfReader(memory)
    r.pages[1].cropbox = RectangleObject([10, 20, 230, 380])
    r.pages[1].rotate(90)
    w = PdfWriter()
    for p in r.pages:
        w.add_page(p)
    w.add_attachment('reference.txt', b'Embedded reference')
    path = folder / name
    w.write(str(path))
    return path


def make_pptx(folder, name='slides.pptx'):
    from PIL import Image
    from pptx import Presentation
    from pptx.util import Inches
    path = folder / name
    im = folder / 'slide-image.png'
    Image.new('RGB', (30, 20), 'orange').save(im)
    p = Presentation()
    first = p.slides.add_slide(p.slide_layouts[6])
    first.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1)).text = 'First original slide'
    first.shapes.add_picture(str(im), Inches(1), Inches(2))
    first.notes_slide.notes_text_frame.text = 'Speaker note'
    second = p.slides.add_slide(p.slide_layouts[6])
    second.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1)).text = 'Hidden slide [text](missing)'
    second._element.set('show', '0')
    p.slides.add_slide(p.slide_layouts[6])
    # Real presentation order differs from ZIP slide numbering.
    ids = p.slides._sldIdLst
    ids.insert(0, ids[1])
    p.save(path)
    return path


class CacheToolsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='course-cache-tests-')
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_pdf_extract_reuse_version_and_annotations(self):
        from pypdf import PdfReader, PdfWriter
        source = make_pdf(self.root)
        cache = Path(cache_pdf.extract(source, self.root / 'cache')['cache'])
        m = load_manifest(cache)
        self.assertEqual(m['page_count'], 3)
        self.assertEqual(m['pages'][2]['text_characters'], 0)
        self.assertEqual(m['pages'][1]['display_size_points'], [360.0, 220.0])
        self.assertTrue(m['attachments'])
        self.assertTrue(m['pages'][0]['media'])
        self.assertTrue(m['pages'][0]['annotations'])
        md = cache / 'pages/page-001.md'
        md.write_text(md.read_text(encoding='utf-8') + '\nVerified annotation\n', encoding='utf-8')
        fingerprint = sha256(md)
        self.assertTrue(cache_pdf.extract(source, self.root / 'cache')['reused'])
        self.assertEqual(fingerprint, sha256(md))
        writer = PdfWriter()
        writer.append(PdfReader(str(source)))
        writer.add_metadata({'/Title': 'Changed source version'})
        writer.write(str(source))
        other = Path(cache_pdf.extract(source, self.root / 'cache')['cache'])
        self.assertNotEqual(cache, other)
        self.assertEqual(fingerprint, sha256(md))

    @unittest.skipUnless(shutil.which('pdftoppm'), 'Poppler unavailable')
    def test_pdf_render_rotation_missing_and_corrupt_image(self):
        source = make_pdf(self.root)
        cache = Path(cache_pdf.extract(source, self.root / 'cache')['cache'])
        cache_pdf.render(cache)
        self.assertEqual(cache_pdf.check(cache)['status'], 'complete')
        md = cache / 'pages/page-002.md'
        md.write_text(md.read_text(encoding='utf-8') + '\nReviewed rotation\n', encoding='utf-8')
        fingerprint = sha256(md)
        image = cache / 'images/page-002.png'
        image.unlink()
        self.assertEqual(cache_pdf.check(cache, True)['missing_images'], 1)
        cache_pdf.render(cache)
        self.assertEqual(fingerprint, sha256(md))
        image.write_bytes(b'bad png')
        with self.assertRaises(ValueError):
            cache_pdf.check(cache)
        cache_pdf.render(cache, pages=[2], overwrite=True)
        self.assertEqual(cache_pdf.check(cache)['status'], 'complete')

    def test_pptx_order_hidden_notes_and_media(self):
        source = make_pptx(self.root)
        cache = Path(cache_pptx.extract(source, self.root / 'cache')['cache'])
        m = load_manifest(cache)
        self.assertEqual(m['slide_count'], 3)
        self.assertTrue(m['slides'][0]['hidden'])
        self.assertIn('Speaker note', m['slides'][1]['notes'])
        self.assertTrue(m['slides'][1]['media'])
        self.assertEqual(m['slides'][2]['text'], [])
        self.assertEqual(cache_pptx.check(cache, True)['missing_images'], 3)
        md = cache / 'slides/slide-001.md'
        md.write_text(md.read_text(encoding='utf-8') + '\nReviewed hidden slide\n', encoding='utf-8')
        fingerprint = sha256(md)
        self.assertTrue(cache_pptx.extract(source, self.root / 'cache')['reused'])
        self.assertEqual(fingerprint, sha256(md))

    @unittest.skipUnless((shutil.which('soffice') or shutil.which('libreoffice')) and
                         shutil.which('pdftoppm') and shutil.which('pdfinfo'),
                         'LibreOffice and Poppler unavailable')
    def test_pptx_cross_platform_render_and_legacy_conversion(self):
        source = make_pptx(self.root)
        cache = Path(cache_pptx.extract(source, self.root / 'cache')['cache'])
        result = office_cli.render(cache)
        self.assertEqual(result['backend'], 'libreoffice-poppler')
        self.assertEqual(result['rendered'], 3)
        self.assertEqual(cache_pptx.check(cache)['status'], 'complete')
        self.assertTrue((cache / 'images/slide-001.png').is_file())

        legacy_folder = self.root / 'legacy'
        legacy_folder.mkdir()
        office = office_cli.find_office()
        subprocess.run([office, '--headless', '--convert-to', 'ppt', '--outdir',
                        str(legacy_folder), str(source)], check=True, capture_output=True)
        legacy = legacy_folder / 'slides.ppt'
        converted = self.root / 'converted' / 'slides.pptx'
        office_cli.convert_legacy(legacy, converted)
        self.assertTrue(converted.is_file())
        self.assertEqual(converted.read_bytes()[:2], b'PK')

    def test_workspace_job_is_independent_and_non_overwriting(self):
        source = make_pdf(self.root)
        workspace = self.root / 'workspace'
        workspace.mkdir()
        runner = create(workspace, 'pdf-job', [source])
        self.assertTrue((runner.parent / 'cache_pdf.py').is_file())
        self.assertFalse((runner.parent / 'cache_pptx.py').exists())
        with self.assertRaises(FileExistsError):
            create(workspace, 'pdf-job', [source])
        with self.assertRaises(ValueError):
            create(workspace, '../escape', [source])
        subprocess.run([sys.executable, str(runner), '--extract-only'], cwd=self.root, check=True, capture_output=True)
        m = json.loads((runner.parent / 'results.json').read_text(encoding='utf-8'))
        self.assertEqual(m['results'][0]['verification']['page_count'], 3)
        self.assertTrue(Path(m['results'][0]['cache']).is_relative_to(workspace.resolve()))
        self.assertFalse((self.root / 'cache').exists())

        slides = make_pptx(self.root, 'job-slides.pptx')
        ppt_runner = create(workspace, 'ppt-job', [slides])
        self.assertTrue((ppt_runner.parent / 'cache_pptx.py').is_file())
        self.assertTrue((ppt_runner.parent / 'office_cli.py').is_file())
        self.assertFalse(list(ppt_runner.parent.glob('*.ps1')))
        self.assertFalse(list(ppt_runner.parent.glob('*.sh')))

    def test_unknown_occupied_cache_and_broken_links_are_not_silent(self):
        source = make_pdf(self.root)
        occupied = self.root / 'cache' / source.stem
        occupied.mkdir(parents=True)
        (occupied / 'keep.txt').write_text('User data')
        cache = Path(cache_pdf.extract(source, self.root / 'cache')['cache'])
        self.assertNotEqual(cache, occupied)
        self.assertEqual((occupied / 'keep.txt').read_text(), 'User data')
        md = cache / 'pages/page-001.md'
        md.write_text(md.read_text(encoding='utf-8') + '\n[Broken reviewed link](missing.md)\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Broken link'):
            cache_pdf.check(cache, True)


if __name__ == '__main__':
    unittest.main(verbosity=2)
