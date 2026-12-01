# Contributing to Triordinal

Thank you for your interest in Triordinal. Bug reports, questions, measurements on your own trees, and code are all welcome.

## Reporting a bug

Open an [issue](https://github.com/EnisOlgac/Triordinal/issues) with:

- the package and version (`pip show triordinal-dtree`, or the NuGet version), the language (Python or C#), and your Python or .NET version;
- the smallest sequence of operations that shows the problem, ideally as a `.csx` description (`parent: child1; child2`) or a few lines of code;
- what you expected and what happened (the exception and its message, or the wrong answer).

A wrong reachability answer is the most serious kind of bug. If you can, compare with a plain parent walk (`path_to_root`) and include both answers.

## Proposing a change

For anything beyond a small fix, please open an issue first, so we can agree on the approach before you write code. Changes to the encoding itself (how positions are kept, how the end of a block is found) are discussed in an issue before any pull request.

Then:

1. Fork the repository and create a branch from `main`.
2. Make the change in **both** implementations where it applies. Python (`python/`) is the reference; C# (`csharp/`) follows it with the same API in C# naming and must give the same answers and, for DList, the same positions.
3. Add tests. Every query is checked against a brute-force model; new operations need the same.
4. Run the tests (below) and make sure they pass.
5. Add a line to [`CHANGELOG.md`](CHANGELOG.md) under a heading for the next version.
6. Open a pull request that says what changes and why. CI runs the build and all tests.

## Running the tests

Python 3.10 or later, no dependencies:

```
cd python/dlist    && python -m unittest discover -s tests
cd python/dtree    && python -m unittest discover -s tests
cd python/explorer && python -m unittest discover -s tests
```

C# (.NET 9 SDK):

```
dotnet run --project csharp/Triordinal.DTree.Tests -c Release
```

Benchmarks are optional for a pull request. If your change is about speed or memory, include the report of `python -m triordinal.dtree.bench3` (or `-- bench3` in C#) before and after, run on the same machine; reports are written to `benchmarks/`.

## Style

- Keep the two implementations aligned: same names (snake_case in Python, PascalCase in C#), same errors (`KeyError` / `KeyNotFoundException`, `ValueError` / `ArgumentException`).
- An operation that raises leaves the tree as it was: check arguments before changing anything.
- Public functions have a docstring or XML comment that states what they do and their cost.

## Licensing of contributions

DList, DTree and the DTree Explorer are released under the MIT License. By submitting a pull request you agree that your contribution is licensed under the same terms. The planned DGraph package may get a different license; contributions to it will be discussed separately.

## Conduct

Be respectful and specific. Disagreement about design is welcome when it comes with an argument or a measurement.
