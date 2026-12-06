## Development

The build comes from the shared PySide6 binding kit, [bec-binding-tools](https://github.com/bec-project/bec_binding_tools):
a build requirement in `pyproject.toml`, and the reusable workflows that `.github/workflows/wheels.yml` and
`bump.yml` call. Nothing of the kit is copied here; a new kit version is a change of the requirement and of the
workflow tag.

- `CMakeLists.txt` builds lxqt-build-tools and qtermwidget inside the build tree, then the binding with
  `pyside_add_binding()` from the kit's CMake module (`include(PySideBinding)`).
- `pyproject.toml` is static. The wheel's version and requirements come from `bindings.toml` and the PySide6 of
  the build (the kit's metadata provider).
- `src/typesystem_qtermwidget.xml` and `src/qtermwidget_bindings.h` are what shiboken wraps; `src/__init__.py`
  is the package's Python side.
- `tests/` run against the installed wheel, never the source tree.

### Commands

All CI steps are `bbt` commands, so a CI failure reproduces locally with the same command:

| Command | What it does |
|---|---|
| `bbt build 6.12.0 [--kit DIR \| --conda \| --aqt] [--manylinux]` | builds the wheel for PySide6 6.12.0 |
| `bbt audit dist/*.whl` | linked libraries, requirements, exported symbols, abi3, import in a clean venv |
| `bbt test dist/*.whl [--python 3.11 3.14] [--pyside 6.12.0 6.12.1]` | runs `tests/` in fresh venvs |
| `bbt abi-check 6.12.0 6.12.1 --wheel dist/x.whl` | can the 6.12.0 wheel run with 6.12.1? |
| `bbt report [OLD.whl] NEW.whl [--baseline pypi]` | API (stub), warning and file changes between wheels |
| `bbt check-updates [--write]` | PySide6 releases `bindings.toml` does not cover yet |

(`pip install bec-binding-tools` gives `bbt`.) `--manylinux` builds in the manylinux_2_34 container with
cibuildwheel; without it the wheel is tagged `linux_x86_64` and only good for local use.

### New PySide6 versions

The bump workflow runs `bbt check-updates --write` daily and opens a pull request:

- a new minor series (6.13.0) goes to `qt.versions` and gets new wheels;
- a new patch of a series we build (6.12.1) goes to `qt.tested-with`; CI runs abi-check and the tests of the
  series' wheel with it instead of rebuilding.

CI builds only the entries the pull request adds. Merging it publishes the new wheels to PyPI.

A new release of these bindings (new `package.version` in `bindings.toml`) rebuilds every entry.
