# Changelog

## 0.2.0

For guiro 0.2.0 (protocol 1). The client is unchanged; the binary it
downloads fixes searches through WebKitGTK applications, typing through the
Wayland portal on a layout without the characters, MCP `launch` without a
probe, and names of table and outline rows on macOS.

- `examples/test_desktop.py`: the gnome-calculator scenario next to kesl-gui.

## 0.1.0

First version, for guiro 0.1.0 (protocol 1).

- Client of `guiro serve` (contracts.md §10, §11): `is_running`, `connect`,
  `start`, `launch`, `ensure_binary`; `Guiro`, `App`, `Locator`.
- Errors by code (§6, §11.4), with `fix` and candidates in the message.
- Finding and downloading the binary with sha256 check (§11.6);
  `python -m guiro fetch`.
- pytest plugin: `guiro`, `guiro_app`, `--guiro-*` options, screenshot and
  tree of failed tests.
- Passes the guiro 0.1.0 conformance suite.
