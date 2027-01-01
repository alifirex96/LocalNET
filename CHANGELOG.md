# Changelog

## 0.5.0rc1 · Unreleased

- Try private delivery, acknowledgements and verified file transfer on one computer with `--demo`. The demo creates temporary peers and uses loopback only.
- Start terminal mode directly with the installed `localnet-cli` command. Windows desktop builds now include a separate console executable.
- Keep literal Windows paths, spaces in quoted recipient names and punctuation in messages. Ambiguous peer matches now request a more specific ID.
- Read English command help with `/help en`. The full Russian manual remains available in [README.ru.md](README.ru.md).
- Install the core Python package without pyzmq. Add `.[zmq]` to opt into the native transport.
- Preserve terminal output from the installed Linux launcher when redirecting it to a file or pipe.

The network protocol remains version 1. This candidate still needs the [two-device checks](docs/TESTING.md) before a stable release.

[Earlier releases](https://github.com/alifirex96/LocalNET/releases)
