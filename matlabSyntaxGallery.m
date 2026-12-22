%% MATLAB syntax gallery
function matlabSyntaxGallery(mode)
    % MATLAB for BBEdit 1.0
    % Copyright (c) 2026 Craig Richardson
    % SPDX-License-Identifier: MIT
    % Open this file in MATLAB or BBEdit to compare syntax colours.
    % Use the function menu to jump to an example. Running is optional.
    % Run matlabSyntaxGallery to check the examples in local workspaces.
    % It prints sample text. A failed assertion stops the run with an error.
    % Scope, parallel and shell examples are disabled with if false.
    % Keep those guards intact. Do not run the enclosed lines separately.
    % matlabSyntaxGallery("classes") opens three unsaved MATLAB Editor tabs.
    arguments
        mode (1,1) string {mustBeMember(mode, ["examples","classes"])} = "examples"
    end

    if mode == "classes"
        matlab.desktop.editor.newDocument(navigationExampleSource());
        matlab.desktop.editor.newDocument(syntaxSampleSource());
        matlab.desktop.editor.newDocument(syntaxStateSource());
        return
    end

    sectionMenuTest();
    testSectionsAndComments();
    testStringsAndFormatting();
    testNumbersAndContinuation();
    testMatrixOperators();
    testIndexingAndTables();
    testLogicalOperators();
    testLoopsAndExceptions();
    testFunctionHandles();
    [y, label] = matlabHighlightDemo();
    assert(isequal(size(y), [3 1]) && contains(label, "100%"));
    testValidationLookalikes();
    testAdditionalSyntax();
    assert(checkedGain(3, Gain=2) == 6);
    assert(sumScalars(1, 2, 3) == 6);
    disp("MATLAB syntax gallery assertions passed.")
    % Scope, parallel and shell examples are for inspection only.
end

function sectionMenuTest()
%% Test section one
    %% Test section two
        %% Test section three
%% Initialise example variables
% This file only tests the editor. It never changes your MATLAB path.
%%%
%% 
% Ordinary comment
message = "%% Inside a string"; % Inline comment
value = 1; %% Inline heading
disp(message);
    configureExample();
end

function configureExample()
    % Empty local function for testing navigation.
end

%% 01  Sections and comments
function testSectionsAndComments()
% Open this file in both editors. No execution is needed.
%%% Publishing heading without a section break
%%
%%NoSpace
    %% Indented heading
x = 1;  % Ordinary inline comment
y = 2;  %% Inline double percent
%{
Block comment with if, end, 42, 'text' and "text".
This line also belongs to the comment.
%}
    assert(x == 1 && y == 2);
end

%% 02  Character vectors, strings and formatting
function testStringsAndFormatting()
    owner = 'username''s experiment';
    label = "He said ""ready"" at 100%";
    emptyChar = '';  emptyString = "";
    joined = ['one' ' ' 'two'];
    labels = ["left", "right"; "up", "down"];
    literal = "%% No section here ... %{ %}";
    fmt = sprintf('%s\t%04d\t%+.2f%%\n', owner, 7, 98.5);
    winPath = 'C:\Users\username\Documents\MATLAB';
    macPath = "/Users/username/Documents/MATLAB";
    assert(strcmp(joined, 'one two') && strlength(emptyString) == 0);
end

%% 03  Numbers, constants and continuation
function testNumbersAndContinuation()
    values = [0, -42, +3, .75, 2., 1.23e-4, 9E+2];
    bits = [0b1010, 0x0A, 0xFFu8];
    signedByte = 0xFFs8;
    z = 2 + 3i;  w = 4 - 0.5j;
    special = [pi, eps, Inf, -Inf, NaN, realmin, realmax];
    flags = [true false];
    total = 1 + ... this is a continuation comment
            2 + ...
            3;
    assert(total == 6 && signedByte == -1);
end

%% 04  Matrix operators and apostrophes
function testMatrixOperators()
    A = [2 1; 1 3];  B = [4 1; 2 5];
    plusMinus = +A - B + (-A);
    matrixOps = {A * B, A / B, A \ B, A ^ 2};
    elementOps = {A .* B, A ./ B, A .\ B, A .^ 2};
    Z = A + 1i * B;
    adjoint = Z';  plainTranspose = Z.';
    again = (A + B)';  column = [1 2 3]';
    mixed = {Z', 'word', Z.', "word", 'it''s OK'};
    assert(isequal(adjoint, conj(plainTranspose)));
end

%% 05  Indexing, cells, structures and tables
function testIndexingAndTables()
    A = [2 1; 1 3];
    % Indexing end stays in the ordinary text colour.
    cube = cat(3, A, 2*A);
    assert(isequal(cube(:, end, 1), lastColumn(A)));
    assert(isequal(squeeze(cube(1, end, :)), [1; 2]));
    % This if block should fold even though its condition contains end.
    if A(1, end) > 0
        [lo, hi] = indexBounds(A);
        assert(lo == 1 && hi == 3);
    end

    series = 10:-2:2;
    row = A(1, :);  last = A(:, end);
    flat = A(:);  reverse = series(end:-1:1);
    series(2) = [];
    C = {'alpha', 2; 'beta', 4};
    entry = C{1,1};  subset = C(:,2);
    data.name = "trial";  field = 'name';
    name = data.(field);
    T = table([1;2], [0.3;0.6], 'VariableNames', {'ID','RT'});
    times = T.RT;  firstTime = T{1,'RT'};
    [~, index] = max(times);
    assert(index == 2 && isequal(reverse, 2:2:10));
end

% Look for both function names in the navigation menu.
function column = ...
        lastColumn(A)
    column = A(:, end);
end

function [lo, ...
          hi] = indexBounds(A)
    lo = min(A(:));
    hi = max(A(:));
end

%% 06  Relational and logical operators
function testLogicalOperators()
    A = [2 1; 1 3];  B = [4 1; 2 5];
    tests = {A == B, A ~= B, A < B, A <= B, A > B, A >= B};
    mask = (A > 1 & B < 5) | ~(A == 2);
    valid = ~isempty(A) && (isscalar(A) || ismatrix(A));
    if valid
        status = "ready";
    elseif isempty(A)
        status = "empty";
    else
        status = "other";
    end
    switch status
        case "ready"
            result = A(mask);
        case {"empty", "other"}
            result = [];
        otherwise
            result = NaN;
    end
    assert(isequal(result, A(mask)));
end

%% 07  Loops and exceptions
function testLoopsAndExceptions()
    for k = 1:5
        if k == 2
            continue
        end
        if k > 4
            break
        end
    end
    count = 0;
    while count < 3
        count = count + 1;
    end
    try
        assert(count == 3, 'Unexpected count');
    catch err
        disp(err.message);
    end
    assert(count == 3);
end

%% 08  Built-ins, handles and local functions
function testFunctionHandles()
    A = [2 1; 1 3];
    root = @sqrt;  square = @(v) v.^2;
    r = root(9);  squares = arrayfun(square, 1:4);
    [scaled, average] = scaleSamples(A, Gain=2);
    info = ?double;
    disp 'Syntax gallery'
    assert(isequal(scaled, 2*A) && average == mean(scaled(:)));
end

%% 09  Local function with validation and a nested function
function [out, avg] = scaleSamples(samples, options)
    arguments
        samples (:,:) double {mustBeFinite}
        options.Gain (1,1) double {mustBePositive} = 1
    end
    %% Nested calculation
    out = applyGain(samples);
    avg = mean(out, 'all');
    function y = applyGain(x)
        y = x .* options.Gain;
    end
end

%% 10  Scope and early return
function n = exampleCounter(~)
    n = 0;
    % Syntax example only. Keep the guard in place.
    if false
        global galleryOffset
        persistent visits
        if isempty(visits)
            visits = 0;
        end
        visits = visits + 1;
        n = visits;
        if isempty(galleryOffset)
            return
        end
        n = n + galleryOffset;
    end
end

%% 11  Parallel and shell syntax (display only)
function parallelExample()
    % Syntax example only. Keep the guard in place.
    if false
        results = zeros(1,4);
        parfor k = 1:4
            results(k) = k^2;
        end
        spmd
            workerValue = spmdIndex;
        end
    end
end

function shellExample()
    % Syntax example only. Keep the guard in place.
    if false
        !echo MATLAB
    end
end

%% 12  Highlighting and local scaling
function [y, label] = matlabHighlightDemo(x)
    arguments
        x (1,:) double = [1 2 3]
    end

%% Strings and transpose
    label = "The ""sample"" is 100% ready";
    note = 'username''s test'; % Only this part is a comment
    fprintf('%s: %s\n', note, label);
    z = x + 2i;
    y = z' + z.'; % Both apostrophes are operators

    %% Numbers and control flow
    scale = .5 + 1.25e-3 + ... ignored until the next line
        double(0x0A) + double(0b11);
    if ~isempty(y)
        y(end) = localScale(y(end), scale);
    end
    %{
    This whole block should use the comment colour.
    Example tokens include if "quoted" 123
    %}
end

function out = localScale(value, factor)
    out = value * factor;
end

%% 13  NavigationExample class source
function source = navigationExampleSource()
    lines = [
        "classdef NavigationExample"
        "    properties"
        "        Factor = 2"
        "    end"
        "    methods"
        "        function result = scale(obj, x)"
        "            %% Apply the scale factor"
        "            result = multiply(x);"
        "            function y = multiply(v)"
        "                y = v * obj.Factor;"
        "            end"
        "        end"
        "    end"
        "end"
    ];
    source = char(join(lines, newline));
end

%% 14  SyntaxSample class source
function source = syntaxSampleSource()
    lines = [
        "classdef (Sealed) SyntaxSample < matlab.mixin.SetGet & matlab.mixin.Copyable"
        "    % Class attributes, property validation, events and accessors"
        "    properties"
        "        Gain (1,1) double {mustBePositive} = 1"
        "    end"
        "    properties (SetAccess = private)"
        "        SampleRate (1,1) double {mustBePositive} = 1000"
        "    end"
        "    properties (Constant)"
        "        Units = ""mV"""
        "    end"
        "    properties (Dependent)"
        "        DoubleGain"
        "    end"
        "    events"
        "        GainChanged"
        "    end"
        "    methods"
        "        function obj = SyntaxSample(options)"
        "            arguments"
        "                options.?SyntaxSample"
        "            end"
        "            if isfield(options,'Gain')"
        "                obj.Gain = options.Gain;"
        "            end"
        "        end"
        "        function value = get.DoubleGain(obj)"
        "            value = 2 * obj.Gain;"
        "        end"
        "        function update(obj, newGain)"
        "            obj.Gain = newGain;"
        "            notify(obj, 'GainChanged');"
        "        end"
        "    end"
        "    methods (Access = private)"
        "        function value = samplePeriod(obj)"
        "            value = 1 / obj.SampleRate;"
        "        end"
        "    end"
        "    methods (Static)"
        "        function m = describe()"
        "            m = ?SyntaxSample;"
        "        end"
        "    end"
        "end"
    ];
    source = char(join(lines, newline));
end

%% 15  SyntaxState class source
function source = syntaxStateSource()
    lines = [
        "classdef SyntaxState"
        "    enumeration"
        "        Idle, Running, Complete"
        "    end"
        "end"
    ];
    source = char(join(lines, newline));
end

%% 16  Input and output validation
function result = checkedGain(value, options)
    % The declaration constraints should use the validation colour.
    arguments (Input)
        value {mustBeNumeric, mustBeFinite}
        options.Gain (1,1) double {mustBeFinite, mustBePositive} = 1
    end
    arguments (Output)
        result (1,1) double {mustBeFinite}
    end
    result = double(value) * options.Gain;
end

%% 17  Repeating inputs
function total = sumScalars(value)
    arguments (Repeating)
        value (1,1) double {mustBeReal, mustBeFinite}
    end
    total = sum([value{:}]);
end

%% 18  Ordinary expressions that resemble validation
function testValidationLookalikes()
    % Neither double nor (1) should use the validation colour.
    disp double
    if (1)
        sample = [10 20; 30 40];
        sample (1,2) = 25;
        assert(sample(1,2) == 25);
    end
end

%% 19  Nested indexing, continued handles and inline conditionals
function testAdditionalSyntax()
    groups = {{1, 2}, {3, 4}};
    first = groups{end}{1};
    twice = @(x) ...
        2 .* x;
    if first == 3, first = twice(first); end
    assert(first == 6);
end
