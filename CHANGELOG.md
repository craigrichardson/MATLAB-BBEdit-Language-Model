# Changelog

## 1.0 · 22 December 2026

First stable package for BBEdit 16.1 and later on macOS. The installation ZIP includes the MATLAB language module, light and dark colour schemes, the 19-section syntax gallery and documentation. The syntax rules and colours are unchanged from 0.9.3.

- Licensed the project under the MIT License and included LICENSE in the installation ZIP.
- Added a compatibility guide and a visual checklist for checking both appearances in BBEdit.
- Added a repeatable packaging step that leaves developer tools, tests and workflows out of the installation ZIP.
- Documented the limits of pattern-based highlighting and the distinction between visual checks and MATLAB execution.

## 0.9.3

- Added automated PCRE2 regression tests and GitHub Actions checks.
- Improved selected-text contrast in both colour schemes.

## 0.9.2

- Reduced false validation highlighting in ordinary commands and conditions.
- Expanded the gallery to 19 sections, including output and repeating arguments.

## 0.9.1

- Improved recognition of indexing expressions containing end, code folding and continued function declarations.

## 0.9

- Added the language module, both colour schemes, installation guides and a single MATLAB syntax gallery to the repository.
