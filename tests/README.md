# Regression tests

Run from the repository root with Python 3.10 or later, a C compiler, pkg-config and the PCRE2 development libraries. On Ubuntu the packages are python3, build-essential, pkg-config and libpcre2-dev. On macOS use the Xcode Command Line Tools and install PCRE2 and pkg-config with your package manager.

```sh
python3 -m unittest discover -s tests -v
```

The suite compiles a small PCRE2 helper in a temporary directory. It reads the actual module, the two colour schemes and the gallery. No MATLAB or BBEdit installation is required for these tests.

The tests check pattern matching, named captures, fold nesting, common highlighting cases, gallery safeguards, documented versions and scheme coverage. Contrast is calculated from the stored RGB values. The minimum target is 4.5 to 1 for syntax colours on the editor, current line and selection backgrounds.

When the gallery changes, update the expected function names, section counts and fold counts alongside it. Check the gallery in BBEdit using both schemes before a release. The tests simulate only part of the editor and do not execute MATLAB code.

## Build the installation ZIP

From the repository root, run the regression suite first, then run the following command.

```sh
python3 tools/package.py
```

The archive in `dist/` takes its version from `MATLAB.bbdlm`. The packaging script verifies the contents against the repository and excludes development files.
