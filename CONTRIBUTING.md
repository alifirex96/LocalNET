# Contributing to LocalNET

Reports and pull requests in English or Russian are welcome. / Можно писать на русском.

## Run locally

Use Python 3.10+ and a fresh virtual environment. From the project root, run

```sh
python -m venv .venv
```

Activate it with `source .venv/bin/activate` in Bash or `.venv\Scripts\Activate.ps1` in PowerShell.

```sh
python -m pip install -r requirements-dev.txt
python -m localnet --demo
python -m pytest -q
```

For the optional-dependency check, use a second clean environment with only pytest. Tests for unavailable packages may skip. On a headless Linux machine with Xvfb installed, run `xvfb-run -a python -m pytest -q tests/test_desktop.py` to exercise Tk.

## Where to start

| Change | Implementation | Checks |
| --- | --- | --- |
| Peer discovery and selection | `localnet/discovery.py` | `tests/test_discovery.py` and `tests/test_cli.py` |
| Message delivery | `localnet/messaging.py` and `localnet/app.py` | `tests/test_messaging.py` and `tests/test_outbox.py` |
| Transfers and image handling | `localnet/file_transfer.py` and `localnet/attachments.py` | `tests/test_file_transfer.py` and `tests/test_image_attachments.py` |
| Desktop and console | `localnet/gui.py` and `localnet/cli.py` | `tests/test_desktop.py` and `tests/test_cli.py` |

## Send a change

1. Start a focused branch from current `main`. Describe the user-visible problem and how you reproduced it with disposable data.
2. Add a regression test for behavior changes. Keep the built-in Python transport usable without third-party modules. Discuss protocol or storage changes before changing compatibility.
3. Run the relevant tests and list the OS, interpreter, commands and skipped checks in the pull request. Update English and Russian usage instructions when behavior changes.
4. Use synthetic data for screenshots. Keep profiles, keys, messages and downloads out of Git. Read [SECURITY.md](SECURITY.md) before reporting a sensitive problem.

For manual testing and distribution checks see [Testing](docs/TESTING.md).
