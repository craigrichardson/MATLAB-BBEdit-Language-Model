"""Check the installation archive and links from the bundled guide."""
import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.package import ROOT, build


class Installation(unittest.TestCase):
    def test_installation_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = build(Path(folder))
            version = json.loads((ROOT / 'MATLAB.bbdlm').read_text())['BBLMVersionString']
            self.assertEqual(archive.name, f'MATLAB-BBEdit-{version}.zip')
            with zipfile.ZipFile(archive) as z:
                expected = {'MATLAB.bbdlm', 'MATLAB-Light.bbColorScheme',
                            'MATLAB-Dark.bbColorScheme', 'README.md', 'README.txt',
                            'CHANGELOG.md', 'matlabSyntaxGallery.m', 'LICENSE'}
                self.assertEqual(z.read('LICENSE'), (ROOT / 'LICENSE').read_bytes())
                self.assertCountEqual(z.namelist(), expected)
                for name in ('README.md', 'README.txt'):
                    self.assertIn(archive.name, z.read(name).decode())
                for target in re.findall(r'\]\(([^)]+)\)', z.read('README.md').decode()):
                    if '://' not in target and not target.startswith('#'):
                        self.assertIn(target, expected)
                self.assertIn('## ' + version + ' ', z.read('CHANGELOG.md').decode())
