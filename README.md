# guiro for Python

Read and drive any desktop GUI from Python tests. This package is a thin
client of [guiro](https://github.com/autoguiro/guiro)'s local HTTP API
(`guiro serve`); it has no runtime dependencies.

## Install

```
pip install guiro          # or: uv add --dev guiro / poetry add --group dev guiro
```

The package has no binary inside: on first use it finds guiro (`GUIRO_BIN`,
`PATH`, the cache) or downloads the release of the same version and checks
its sha256 against the table built into the package.

```python
def test_view_opens_protection_center(guiro_app):
    app = guiro_app("kesl-gui", probe="auto")
    app.locator('button[name="View"]').invoke()
    app.locator('heading[name="Protection Center"]').wait()
```

Run it with plain `pytest`. The `guiro` fixture uses a guiro server that is
already running (and leaves it running), or starts one for the test session
and stops it at the end. If no guiro binary is around, it is downloaded once
into the cache, and every step is printed on stderr:

```
guiro: binary not found (GUIRO_BIN, PATH, cache) — downloading 0.1.0 for linux-x86_64
guiro: https://github.com/autoguiro/guiro/releases/download/v0.1.0/guiro-0.1.0-linux-x86_64.gz
guiro:   -> /home/u/.cache/guiro/0.1.0/guiro
guiro: 6.2 MB, sha256 ok, ready in 3.1 s
```

## Writing a test (with or without an AI)

The guide [Writing a GUI test](https://github.com/autoguiro/guiro/blob/master/docs/testing.md) is the short version of everything
below, for an AI agent that was given only this package: explore the
application with `guiro mcp` (`snapshot`, `selector_for`), then write the
test with **selectors** (never `eN` refs), actions (they wait by themselves)
and a wait for the expected state. No sleeps, no coordinates.

Install with `pip install guiro`; the `guiro` fixture starts `guiro serve` (or joins a running one) and downloads guiro on first use (`GUIRO_BIN` and `GUIRO_DOWNLOAD=0` for CI without network, see Settings).

```python
def test_multiply(guiro_app):
    app = guiro_app("gnome-calculator")
    for key in ["1", "7", "×", "2", "3", "="]:
        app.locator(f'button[name="{key}"]').invoke()
    app.locator('edit[value~="391"]').wait()
```

| Error | What to change |
|---|---|
| `NotFound` | the selector: compare with `candidates` in the message |
| `Ambiguous` | add `id`, a parent step or `:nth(N)` |
| `Disabled` | wait for the state that enables the element |
| `Timeout` | the expected state, or `timeout=` |
| `ProtocolMismatch` | install guiro of this package's version |
| `BinaryNotFound` | `GUIRO_BIN`, or allow the download |

`examples/` holds the same two scenarios as every other guiro SDK:
gnome-calculator (`1 7 × 2 3 =` → `391`, accessibility) and kesl-gui
(`View` → `Protection Center`, Qt probe).

## Without pytest

```python
import guiro

app = guiro.launch("gnome-calculator")  # starts (or finds) guiro, then the app
app.locator('button[name="7"]').invoke()
print(app.locator("edit").text())
app.close()  # closes the app and the server it started
```

or with an explicit client:

```python
with guiro.start() as client:  # connect, or start `guiro serve`
    app = client.launch("gnome-calculator")
    print(client.tree(app.selector, text=True))
```

`guiro.connect()` only connects (raises `NotRunning` otherwise),
`guiro.is_running()` asks without raising, and `guiro.ensure_binary()`
(or `python -m guiro fetch` in a CI image) finds or downloads the binary
without starting anything.

## Selectors and locators

Selectors are guiro's (`application[name="x"] >> button[name~="scan"]`,
`*[id="okButton"]`, `tab_list > tab:nth(2)`). A `Locator` is lazy: the
selector is resolved again on every call, and actions wait (default 5000 ms)
until exactly one visible, enabled element matches.

| Locator | |
|---|---|
| `invoke`, `click(button, count)`, `type(text)`, `press(chord)`, `set_value(v)`, `toggle`, `focus`, `select`, `expand`, `collapse`, `scroll_into_view` | actions; each takes `timeout=` (ms) and `no_fallback=` |
| `wait(state=None)`, `wait_gone()` | wait for the element (in a state such as `"checked"`) or for it to vanish |
| `exists()`, `count()`, `all()` | now, without waiting |
| `inspect()`, `text()`, `screenshot(path)` | the element, its value (or name), a PNG |

The client also has `apps`, `tree` (`text=True` for the indented form),
`find`, `inspect`, `wait`, `screenshot`, `doctor`, `selector_for` (a stable
selector for an element, for writing tests), `type`, `press` and
`reset_fixture`.

## Errors

Every error is a `guiro.GuiroError` with `code`, `message`, `fix`,
`candidates` and `cause`; subclasses by code: `NotFound`, `Ambiguous`,
`Disabled`, `Timeout`, `Unsupported`, `PermissionDenied`, `Stale`,
`UsageError`, `InternalError`, `Forbidden`, `PortInUse`, `NotRunning`,
`ProtocolMismatch`, `ServerStartFailed`, `BinaryNotFound`, `DownloadFailed`.
The text of the error includes the fix and the candidates, so whoever repairs
the test (you, or an AI) sees what to change.

## Settings

The first one found wins.

| What | Argument | Environment | Then |
|---|---|---|---|
| address | `url` / `port` | `GUIRO_URL`, `GUIRO_PORT` | `http://127.0.0.1:7357` |
| token | `token` | `GUIRO_TOKEN` | the server's state file (loopback only) |
| binary | `binary` | `GUIRO_BIN` | `PATH`, cache, download |
| action timeout | `timeout` (ms) | `GUIRO_TIMEOUT_MS` | 5000 |

Also: `GUIRO_START_TIMEOUT_MS` (10000), `GUIRO_CACHE_DIR`,
`GUIRO_DOWNLOAD=0` (never download), `GUIRO_DOWNLOAD_URL`,
`GUIRO_DOWNLOAD_TIMEOUT_MS` (120000), `HTTPS_PROXY` / `NO_PROXY`.

pytest options: `--guiro-port` (`0`: a private server on a free port, for
parallel workers), `--guiro-url`, `--guiro-bin`, `--guiro-fixture` (serve a
recorded tree instead of the desktop). When a test that used `guiro_app`
fails, a screenshot and the text tree of each of its applications are saved
in the test's `tmp_path` and added to the report.

## Versions

The package version equals the guiro version it is built for
(`GUIRO_VERSION`); it downloads exactly that guiro release and checks it
against sha256 sums embedded in the package.

## Development

```
uv venv && uv pip install -e . pytest mypy ruff hatchling
GUIRO_BIN=/path/to/guiro GUIRO_CONFORMANCE=/path/to/guiro-conformance-<version> pytest
mypy && ruff check && ruff format --check
```

`GUIRO_CONFORMANCE` is the unpacked `guiro-conformance-<version>.tar.gz`
from the guiro release (or its `.tar.gz` path); without it and `GUIRO_BIN`
the tests that need a server are skipped.
