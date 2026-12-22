MATLAB Language Module for BBEdit
=================================

1. What this package does
=========================

Use BBEdit to edit MATLAB .m files on macOS and jump to functions, classes and
named %% sections from the function menu.

BBEdit 16.1 introduced Declarative Language Modules (DLMs) and Language
Playgrounds, providing a new mechanism for implementing syntax highlighting.

This package uses a DLM to define MATLAB syntax highlighting, code folding and
function navigation within BBEdit.

Version 1.0 · Requires BBEdit 16.1 or later.

- MATLAB.bbdlm defines the MATLAB language rules.
- MATLAB-Light.bbColorScheme uses dark text on a white background.
- MATLAB-Dark.bbColorScheme uses light text on a near-black background.
- matlabSyntaxGallery.m contains the examples for checking the installation.

Compatibility
-------------

- BBEdit — Version 16.1 or later on macOS. Use plain-text MATLAB .m files.
  Binary .mlx Live Scripts are unsupported.
- MATLAB — Optional for viewing the gallery. Running all examples requires
  MATLAB R2022b or later because the gallery uses output argument validation.
- Updating from 0.9.3 — The syntax rules and palettes are unchanged. Replace
  MATLAB.bbdlm and restart BBEdit. You can keep your existing colour schemes.

See the changelog (CHANGELOG.md) for earlier versions.

Both schemes approximate the MATLAB Editor’s colours. Section headings use the
comment colour without bold type or horizontal dividers. Complex indexing and
validation expressions may look different in BBEdit. The module does not
execute MATLAB code or provide MATLAB Code Analyzer diagnostics.

Licence
-------

Copyright (c) 2026 Craig Richardson.

Distributed under the MIT License (see LICENSE).

This independent project is not affiliated with or endorsed by MathWorks, the
developer of MATLAB, or Bare Bones Software, the developer of BBEdit.

2. How to install it in BBEdit
==============================

Choose BBEdit → About BBEdit to check your version. In Finder, double-click
MATLAB-BBEdit-1.0.zip and open the extracted folder. Keep it open while you
install the files.

Step 1. Install the language module
-----------------------------------

1. In BBEdit, choose BBEdit → Folders → Language Modules.
2. If an earlier version of this module or another MATLAB language module is
   present, move it to a backup folder outside Language Modules.
3. Copy MATLAB.bbdlm into the Language Modules folder.

Step 2. Install the colour schemes
----------------------------------

1. In BBEdit, choose BBEdit → Folders → Color Schemes.
2. Copy one or both colour schemes into the Color Schemes folder.
3. Save your work, choose BBEdit → Quit BBEdit and reopen the application.

Step 3. Choose a scheme for MATLAB files only
---------------------------------------------

1. Choose BBEdit → Settings → Languages.
2. In the Custom Language Settings Tab, double-click MATLAB. If it is missing,
   click + and select MATLAB from the language menu.
3. In the Display tab under Colour Scheme select MATLAB-Light or MATLAB-Dark.
   If there are separate appearance controls, select MATLAB-Light for Light
   and MATLAB-Dark for Dark.
4. Click OK if prompted, then close Settings.

Step 4. Check the installation
------------------------------

1. Choose File → Open, select matlabSyntaxGallery.m in the extracted folder
   and click Open.
2. Check the language menu at the bottom of the window. If it shows
   Objective-C, click it and select MATLAB. Both languages use the .m
   extension.
3. Look for blue keywords, green comments and purple strings. Open the
   function menu at the top of the window and select Test section one. BBEdit
   should jump to that heading.

If MATLAB or a scheme is missing, check that you copied the individual files
into the correct folders, then quit and reopen BBEdit. If the colours differ
in a project, open the gallery outside the project to check for a
project-specific override.

To open all .m files as MATLAB, go to BBEdit → Settings → Languages. In the
file suffix list, edit the existing .m entry or click + to add one. Assign the
suffix m to MATLAB and reopen the file. If you also edit Objective-C, you can
keep the current mapping and choose the language per document.

To uninstall, restore any colour and suffix settings you changed. Move the
installed files out of Language Modules and Color Schemes, restore any backups
and restart BBEdit.

3. What matlabSyntaxGallery.m is for
====================================

The gallery is a visual test file with 19 numbered sections. Open it in BBEdit
to check colours, folding and navigation, or open it alongside the MATLAB
Editor to compare the same code. You can leave it in the extracted folder. No
installation or execution is required.

Visual checks in BBEdit
-----------------------

Try the following checks with each installed scheme. Select a few lines
containing strings, comments and keywords to check readability. The light
scheme uses a white background and the dark scheme uses a near-black
background.

- Section navigation — Use the function menu to find sectionMenuTest. Look for
  the three test headings, Initialise example variables and the local function
  configureExample. Blank headings, %%NoSpace and triple-percent comments
  should be omitted.
- Strings and transpose — In testMatrixOperators, the apostrophes in Z' and
  Z.' should leave the following code in its normal colour.
- Continuation lines — In testNumbersAndContinuation, look for blue ...
  followed by green comment text.
- Indexing and blocks — In testIndexingAndTables, compare the ordinary text
  colour of end in A(:, end) with the blue end that closes the function.
- Folding and nested functions — Find scaleSamples and its nested function
  applyGain. Use the fold controls in the left margin to collapse and expand
  the code.

In section 05, check that end in cube(:, end, 1) uses the ordinary text colour
and that the if block below it folds. The function menu should show lastColumn
and indexBounds even though their declarations span multiple lines.

Compare sections 16–18. Input, output and repeating declarations should use
the validation colour. In disp double and if (1), only if should be blue.
Section 19 tests nested cell indexing, a continued anonymous function and an
inline conditional.

The module recognises common single-line validation forms by their spelling
and nearby code. Size-only declarations and custom validators can be
ambiguous. BBEdit uses the validation colour for recognised declarations. It
does not track variable scope across the file.

Optional checks in MATLAB
-------------------------

Set MATLAB’s current folder to the folder containing the gallery. In the
MATLAB Command Window, run the following command to exercise the ordinary
examples and check their results with assertions.

    matlabSyntaxGallery

The examples use local function workspaces and print sample text in the
Command Window. A failed assertion stops the run with an error. The ordinary
examples do not change the MATLAB search path or write files.

The global, persistent, parfor, spmd and shell examples sit inside if false
blocks. Even calling their functions skips those blocks. MATLAB may flag them
as unreachable. Do not run the enclosed lines as a selection. Doing so
bypasses the guards and can change session state, start parallel workers or
invoke the system shell.

To inspect the three class examples, run this command separately.

    matlabSyntaxGallery("classes")

The gallery stores the class definitions as text so all examples fit in one
file. This command opens NavigationExample, SyntaxSample and SyntaxState in
three unsaved MATLAB Editor tabs. To check class highlighting in BBEdit, copy
each tab into a separate new BBEdit document and select MATLAB from the
language menu. You can close the temporary documents without saving them.

Automated checks cover the syntax rules, gallery and colour values. They
cannot verify how BBEdit draws the document or run the gallery in MATLAB. The
GitHub repository includes a regression test guide in tests/README.md.
