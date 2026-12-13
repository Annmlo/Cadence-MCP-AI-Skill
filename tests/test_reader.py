import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import release

sys.path.insert(0, str(ROOT / "skills" / release.SKILL / "scripts"))
import read_design as reader


def simulate(root, tmp, program, *args):
    if program == 'extracta.exe':
        assert (tmp / 'board.brd').read_bytes() == b'pcb'
        row = 'S!</script>!ETCH!TOP!LINE!0!0!2!2!1!0!0!0!0!\n'
        (tmp / 'routes.txt').write_text('A!\nJ!1!2!3!4!5!6!7!mm!\n' + row +
                                        row.replace('LINE', 'ARC'))
        (tmp / 'pads.txt').write_text('A!\nS!N!PIN!X!1!2!3!!!P!TOP!BOTTOM!\n')
    else:
        assert program == 'tclsh.exe'
        assert (tmp / 'source.dsn').read_bytes() == b'sheet'
        (tmp / 'flat.txt').write_text('[WireId]\n4\n[FlatNetName]\nN\n#EOR#')
        (tmp / 'design.xml').write_text(
            '<Page><Defn name="Sheet"/><WireScalar><Defn dbId="4" '
            'startX="0" startY="0" endX="2" endY="0"/></WireScalar></Page>')


class ReaderTests(unittest.TestCase):
    def test_report(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            brd, dsn, out = [folder / f for f in ('test.brd', 'test.dsn', 'out.html')]
            brd.write_bytes(b'pcb')
            dsn.write_bytes(b'sheet')
            args = ['reader', '--root', d, '--brd', str(brd), '--dsn', str(dsn), '--out', str(out)]
            summary = io.StringIO()
            with patch.object(sys, 'argv', args), patch.object(reader, 'run', simulate):
                with redirect_stdout(summary):
                    reader.main()
                with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    reader.main()
            for key in ('lines', 'pins', 'wires', 'omitted'):
                self.assertIn(repr(key) + ': 1', summary.getvalue())
            html = out.read_text(encoding='utf8')
            self.assertIn(r'\u003c/script>', html)
            self.assertNotIn('/*DATA*/', html)
            self.assertNotIn(d, html)
            self.assertEqual(brd.read_bytes(), b'pcb')
            self.assertEqual(dsn.read_bytes(), b'sheet')

    def test_privacy(self):
        for text in ('Z' + ':/private', 'ghp' + '_' + 'x' * 32, 'user' + '@example.org'):
            with self.assertRaises(ValueError):
                release.check(text)

    def test_archive(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d) / 'test.zip'
            self.assertEqual(release.build(ROOT, dest), len(release.FILES))
            with self.assertRaises(FileExistsError):
                release.build(ROOT, dest)
