# LocalNET setup

[English overview](../README.md) · [Руководство на русском](../README.ru.md)

## Choose a distribution

- **Windows** — extract all files from the CI artifact. Run `LocalNET.exe` for chat. The candidate includes `LocalNET-console.exe` for terminal use and `LocalNET-Admin.exe` for the separate administration panel.
- **Linux** — extract one archive. Run `./install.sh` from its directory for a per-user install or run the included launcher directly. The installer creates a menu entry and a command under `~/.local/bin`. Run `./install.sh --uninstall` from the extracted archive to remove the installed program. Your profile and downloads remain.
- **From source** — run `python -m localnet --demo` from the project root. For the GUI, check `python -m tkinter`. If Tk is missing, use `--cli` or ask the system administrator for Tk support.

For a Python package installation, create a virtual environment and run `python -m pip install .` inside it. The basic installation has no required runtime packages. For image optimization, drag and drop and native ZeroMQ, use `python -m pip install ".[images,dnd,zmq]"`. The installed commands are `localnet` and `localnet-cli`.

## Configuration

LocalNET first checks `--config PATH`, then `localnet.json` next to the executable or in the source root, then the user profile. The defaults are `%APPDATA%\LocalNET\config.json` on Windows and `~/.config/localnet/config.json` on Linux unless `XDG_CONFIG_HOME` is set.

Close the client before editing. For an isolated trial, save the following as `trial.json` outside the checkout. Replace the documentation address with the other computer's actual IPv4 address. Leave `static_peers` empty if discovery works.

```json
{
  "nickname": "Alice",
  "static_peers": ["192.0.2.20"],
  "discovery_port": 45892,
  "msg_port": 45893,
  "file_port": 45894,
  "auto_accept": false,
  "check_updates": false,
  "transport": "python"
}
```

Run `python -m localnet --cli --config trial.json` from the source directory with the actual path to the file. On the other machine use a different nickname and the first computer's address. Static addresses require working IP connectivity and permitted ports. They do not change firewall policy.

## Before trusting a transfer

Check the sender and file name. Keep automatic acceptance off. The default download directory is `~/Downloads/LocalNET` unless overridden. The SQLite history and attachment directory are stored beside the configuration. Back them up together before upgrading. Keep administrator keys separate from shared folders.
