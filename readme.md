## PySide 6 Bindings for QTermWidget

Packages [QTermWidget](https://github.com/lxqt/qtermwidget), a terminal emulator for Qt, with PySide6-compatible
python bindings. This repository contains mainly CMake scripts and CI workflows to achieve this, and just pulls the
upstream QTermWidget source for building.

New code in this repository is licensed under GPLv3 while the external dependencies retain their BSD (lxqt build tools)
and GPLv2+ (qtermwidget) licenses respectively; see those projects themselves for details.

### Versions

A wheel is named `<version>.<PySide6 version>`, for example `0.7.6.12.0`: version 0.7 of these bindings, built
against PySide6 6.12.0. It runs with that PySide6 and every later patch of the same series (6.12.x), because
QTermWidget uses only public Qt API, and it needs only `PySide6-Essentials`. One `abi3` wheel per platform serves
Python 3.11 and newer.

`bindings.toml` lists the PySide6 versions that get wheels (`qt.versions`) and the later patches the wheels are
tested with (`qt.tested-with`).

### Building

Installations from wheels are recommended. To build one yourself you need CMake 3.22 or newer, a C++ compiler,
clang (shiboken uses its headers), libxslt on Linux (shiboken links it), [uv](https://docs.astral.sh/uv/), and a
Qt kit of the same minor version as the PySide6 you build for; `bbt` installs one with aqtinstall (or conda-forge
with `--conda`) when none is in `~/Qt`:

```bash
git submodule update --init --recursive
pip install bec-binding-tools                # the bbt command
bbt build 6.12.0     # dist/pyside6_qtermwidget-0.7.6.12.0-cp311-abi3-*.whl
bbt audit dist/*.whl
bbt test dist/*.whl
```

See `development.md` for how the build works and how new PySide6 versions are added.
