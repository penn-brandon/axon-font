# Contributing to Axon

Thank you for your interest in Axon. This page covers how to report a problem, ask for a glyph, and send a change.

## Report a problem or ask for a glyph

Use the [issue forms](https://github.com/penn-brandon/axon-font/issues/new/choose):

- **Bug report** for a glyph that looks wrong, a ligature that doesn't apply, or a build failure.
- **Glyph request** for a new character, ligature, or icon.

For a security problem, follow [SECURITY.md](SECURITY.md) instead of opening an issue.

## Set up

You need Python 3.12 or later.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate`.

## Make a change

[docs/design.md](docs/design.md) explains the stroke syntax and where each kind of glyph goes. The rules that matter most:

- **Append new icons at the end of `src/icons.py`.** Code points come from an icon's position, and existing ones must not move.
- **Keep it small.** Axon's purpose is a small file. Prefer straight strokes and right-angle rounded corners, and reuse existing glyphs for ligature targets where you can.
- **Match the design.** One pen weight, stems meet at sharp corners, turns are rounded.

## Check your change

Run both commands before you open a pull request. The build workflow runs the same two.

```sh
python build.py
python -m unittest discover -s tests
```

Then open `dist/specimen.html` in a browser and look at what you changed at several sizes. Attach a screenshot to the pull request.

## Send a pull request

1. Fork the repository and create a branch from `main`.
2. Commit with a [Conventional Commits](https://www.conventionalcommits.org/) message, such as `feat(icons): add umbrella` or `fix(letters): widen the counter of a`.
3. Add a line to `CHANGELOG.md` under an "Unreleased" heading.
4. Open the pull request and fill in the template.

A review checks that the build and tests pass, that the glyph fits the design, and that icon code points are unchanged.

By contributing, you agree that your contribution is licensed under the [SIL Open Font License, Version 1.1](OFL.txt).

This project follows a [Code of Conduct](CODE_OF_CONDUCT.md).
