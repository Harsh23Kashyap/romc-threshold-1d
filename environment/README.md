# environment

Python environment for the ROMC 1D study, managed by uv.

```
cd environment
uv sync --frozen          # installs exactly what uv.lock lists into environment/.venv
.venv/bin/python -m pytest ../tests -q
```

Needs uv 0.11 or newer and network access to PyPI the first time. uv downloads CPython 3.12 if it is not present. Every dependency installs from a wheel on macOS arm64; GPy is pinned to 1.13.2 because older GPy has no CPython 3.12 wheel and fails to build from source.
