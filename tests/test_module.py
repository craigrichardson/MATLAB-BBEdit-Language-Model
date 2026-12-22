"""Exercise the shipped PCRE2 rules directly, without launching either editor."""
import json
import plistlib
import re
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = json.loads((ROOT / 'MATLAB.bbdlm').read_text(encoding='utf-8'))
GALLERY = (ROOT / 'matlabSyntaxGallery.m').read_text(encoding='utf-8')
SYNTAX = MODULE['BBLMSyntaxRules']
RULES = SYNTAX['PatternRuns']
SYMBOLS = {r['FunctionKind']: r['FunctionPattern']
           for r in MODULE['BBLMSymbolRules']['FunctionPatterns']}
FOLD, = MODULE['BBLMFoldRules']['PatternDelimiterFolds']


def luminance(value):
    rgb = [float(x) for x in value[5:-1].split(',')[:3]]
    linear = [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in rgb]
    return sum(a*b for a, b in zip(linear, (.2126, .7152, .0722)))


class Package(unittest.TestCase):
    def test_version_and_format(self):
        self.assertEqual(MODULE['com.barebones.DocumentType'], 'DeclarativeLanguageModule')
        self.assertIn('m', MODULE['BBLMFilenameExtensions'])
        self.assertGreater(MODULE['BBLMBuildNumber'], 0)
        version = MODULE['BBLMVersionString']
        self.assertRegex(version, r'^\d+\.\d+(?:\.\d+)?$')
        self.assertIn('MATLAB for BBEdit ' + version + '\n', GALLERY)
        for name in ('README.txt', 'README.md'):
            doc = (ROOT / name).read_text(encoding='utf-8')
            self.assertIn('Version ' + version + ' ·', doc)
            self.assertIn('19 numbered sections', doc)
            self.assertIn('matlabSyntaxGallery.m', doc)

    def test_colour_schemes(self):
        required = {r['RunKind'] for r in RULES + SYNTAX['KeywordGroups']}
        required.add('com.barebones.bblm.code')
        for theme in ('Light', 'Dark'):
            scheme = plistlib.loads((ROOT / f'MATLAB-{theme}.bbColorScheme').read_bytes())
            self.assertFalse(required - scheme.keys())
            for key, value in scheme.items():
                if key == 'HighlightInsertionPoint':
                    self.assertIsInstance(value, bool)
                    continue
                self.assertRegex(value, r'^rgba\([0-9., ]+\)$')
                channels = list(map(float, value[5:-1].split(',')))
                self.assertEqual(len(channels), 4)
                self.assertTrue(all(0 <= x <= 1 for x in channels))
                self.assertEqual(channels[3], 1)
            for bg in ('BackgroundColor', 'PrimaryHighlightColor',
                       'SecondaryHighlightColor', 'InsertionPointLineHighlightColor'):
                ratios = []
                for key in required:
                    low, high = sorted(map(luminance, (scheme[bg], scheme[key])))
                    ratio = (high + .05) / (low + .05)
                    self.assertGreaterEqual(ratio, 4.5, (theme, bg, key))
                    ratios.append(ratio)
                print(f'{theme} {bg}: minimum {min(ratios):.2f}:1')

    def test_display_only_examples(self):
        guards = re.findall(r'^    if false\n(.*?)^    end$', GALLERY, re.M | re.S)
        self.assertEqual(len(guards), 3)
        for token in ('global galleryOffset', 'persistent visits', 'parfor k', 'spmd\n', '!echo MATLAB'):
            self.assertEqual(GALLERY.count(token), 1)
            self.assertIn(token, '\n'.join(guards))


class Patterns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.exe = str(Path(tmp.name) / 'matches')
        flags = subprocess.check_output(
            ['pkg-config', '--cflags', '--libs', 'libpcre2-8'], text=True)
        subprocess.run(['cc', '-std=c11', '-Wall', '-Wextra', str(ROOT / 'tests/matches.c'),
                        '-o', cls.exe, *shlex.split(flags)], check=True)

    def spans(self, pattern, text, group=None, start=0):
        command = [self.exe, pattern, text, str(start)]
        if group:
            command.append(group)
        rows = subprocess.check_output(command, text=True, timeout=5).splitlines()
        return [tuple(map(int, row.split())) for row in rows]

    def matches(self, pattern, text, group=None):
        data = text.encode()
        return [data[i:j].decode() for i, j in self.spans(pattern, text, group)]

    def names(self, kind, text):
        return self.matches(SYMBOLS[kind], text, 'function_name')

    def tokens(self, text):
        # BBEdit resumes all rules at the end of the winning span.
        # Keep the full subject so lookbehinds and line anchors still work.
        data = text.encode()
        result, cursor = [], 0
        while cursor < len(data):
            candidates = []
            for order, rule in enumerate(RULES):
                spans = self.spans(rule['RunPattern'], text, start=cursor)
                if spans:
                    start, stop = spans[0]
                    candidates.append((start, order, stop))
            if not candidates:
                break
            start, order, cursor = min(candidates)
            kind = RULES[order]['RunKind'].split('.')[-1]
            result.append((kind, data[start:cursor].decode()))
        return result

    def test_patterns_compile(self):
        for rule in RULES:
            self.spans(rule['RunPattern'], '')
        for kind in SYMBOLS:
            self.names(kind, '')

    def test_sections(self):
        for indent in ('', '    ', '\t'):
            for space in (' ', '\t', '   '):
                text = indent + '%%' + space + 'Timing – Δ'
                self.assertEqual(self.names('named-mark', text), ['Timing – Δ'])
                parts = self.tokens(text)
                self.assertTrue(all(k == 'line-comment' for k, _ in parts))
                self.assertEqual(''.join(v.replace(' ', '').replace('\t', '') for _, v in parts),
                                 '%%Timing–Δ')
        for text in ('%%', '%%NoSpace', '%%% Ignore', 'x=1; %% Inline', '% ordinary'):
            self.assertEqual(self.names('named-mark', text), [])

    def test_strings_and_transpose(self):
        self.assertEqual(self.tokens("x' + x.'; 'it''s 100%' % note"),
                         [('single-string', "'it''s 100%'"), ('line-comment', '% note')])
        self.assertEqual(self.tokens('s = "a""b ... %";'), [('double-string', '"a""b ... %"')])
        self.assertEqual(self.tokens('x ... ignored'), [('keyword', '...'), ('line-comment', ' ignored')])
        block = "%{\n'quoted' 123\n%}"
        self.assertEqual(self.tokens(block), [('block-comment', block)])
        numbers = '0xFFs8 0b10 .5 1.25e-3 2i'
        self.assertEqual(self.tokens(numbers), [('number', n) for n in numbers.split()])

    def test_indexing_and_inline_blocks(self):
        for expr in ('A(:, end, 1)', 'A(1,end,:)', 'A(1,end)', 'C{1,end,3}', 'C{end}{1}'):
            self.assertNotIn(('keyword', 'end'), self.tokens(expr))
            for header in ('if ', 'while ', 'switch '):
                self.assertTrue(self.matches(FOLD['StartPattern'], header + expr))
        for line in ('if ok, x=1; end', 'if A(1,end), disp(x); end'):
            self.assertFalse(self.matches(FOLD['StartPattern'], line))
            self.assertIn(('keyword', 'end'), self.tokens(line))

    def test_continued_declarations(self):
        for text, name in [('function y = ...\n computeValue(x)', 'computeValue'),
                           ('function [a, ...\n b] = computeBoth(x)', 'computeBoth'),
                           ('function ... % note\n greeting()', 'greeting'),
                           ('function set.Name(obj,x)', 'set.Name')]:
            self.assertEqual(self.names('function', text), [name])
        for text in ('function y = ...', 'function [a, ...', '% function comment'):
            self.assertFalse(self.names('function', text))

    def test_validation(self):
        for expr in ('disp double', 'if (1)', 'while (1)', 'A (1,2) = 25;', 'help double',
                     'properties (Constant)', 'options.?SyntaxSample', 'a = double(x);'):
            self.assertNotIn('sgml-tag', [k for k, _ in self.tokens(expr + '\nend')])
        for expr in ('(1,1) double', '{mustBeNumeric, mustBeFinite}', '(1,:) single {mustBeReal}',
                     'double', '(1,:)', '(1,1) pkg.Class', "{mustBeMember(x,{'a','b'})}"):
            text = 'arguments\n    x ' + expr + '\nend'
            self.assertIn(('sgml-tag', expr), self.tokens(text))

    def check_folds(self, text, expected):
        events = []
        for field, delta in [('StartPattern', 1), ('EndPattern', -1)]:
            events.extend((i, delta) for i, _ in self.spans(FOLD[field], text))
        self.assertEqual(len(events), 2 * expected)
        depth = 0
        for i, delta in sorted(events):
            depth += delta
            self.assertGreaterEqual(depth, 0, f'Unmatched end at byte {i}')
        self.assertEqual(depth, 0)

    def test_gallery(self):
        functions = """matlabSyntaxGallery sectionMenuTest configureExample testSectionsAndComments
        testStringsAndFormatting testNumbersAndContinuation testMatrixOperators testIndexingAndTables
        lastColumn indexBounds testLogicalOperators testLoopsAndExceptions testFunctionHandles
        scaleSamples applyGain exampleCounter parallelExample shellExample matlabHighlightDemo
        localScale navigationExampleSource syntaxSampleSource syntaxStateSource checkedGain
        sumScalars testValidationLookalikes testAdditionalSyntax""".split()
        for newline in ('\n', '\r\n'):
            text = GALLERY.replace('\n', newline)
            self.assertEqual(self.names('function', text), functions)
            headings = self.names('named-mark', text)
            self.assertEqual(len(headings), 28)
            self.assertEqual([h[:2] for h in headings if h[:2].isdigit()],
                             [f'{n:02}' for n in range(1, 20)])
            self.check_folds(text, 51)

    def test_embedded_classes(self):
        for name, pairs in [('NavigationExample', 5), ('SyntaxSample', 16), ('SyntaxState', 2)]:
            block = GALLERY.split(name + ' class source\n')[1].split('lines = [\n')[1].split('\n    ];')[0]
            source = '\n'.join(line.strip()[1:-1].replace('""', '"') for line in block.splitlines())
            self.assertEqual(self.names('class', source), [name])
            self.check_folds(source, pairs)
            if name == 'SyntaxSample':
                self.assertIn('get.DoubleGain', self.names('function', source))
