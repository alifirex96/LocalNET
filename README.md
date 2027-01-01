<p align="center">
  <img src="packaging/linux/localnet.png" alt="" width="80">
</p>

<h1 align="center">LocalNET</h1>
<p align="center">Chat and share files on the same local network, even when the internet is down.</p>

<p align="center">
  <a href="README.ru.md">Русское руководство</a> ·
  <a href="https://github.com/alifirex96/LocalNET/releases">Releases</a> ·
  <a href="CONTRIBUTING.md">Contribute</a> ·
  <a href="LICENSE">MIT license</a>
</p>

LocalNET is a desktop and command-line messenger for Windows and Linux. Each computer connects directly to its peers. There is no account, central server or background service to set up.

**This branch contains 0.5.0rc1.** The one-computer demo, Windows console build and English command reference are new in this candidate. Older releases have a different feature set. [See the changes](CHANGELOG.md).

> Use a trusted IPv4 network. Traffic, saved messages and attachments are unencrypted. A shared secret helps check message authenticity within a group but does not establish an individual sender's identity. [Privacy and reporting](SECURITY.md)

![Private conversation in the Russian desktop interface](docs/screenshot-chat.png)

## Try it on one computer

From a checkout of this version, run the following command with Python 3.10 or later. You can use `python3` on Linux or `py` on Windows.

```sh
python -m localnet --demo
```

Two temporary clients exchange a private message, acknowledge delivery and transfer a file using the built-in Python transport. Both clients bind to `127.0.0.1`. No packages, desktop, personal profile or second device are needed.

```text
LocalNET 0.5.0rc1 | python | 127.0.0.1
1/2 | Alice -> Bob | Hello, Bob! | delivered
2/2 | sample.txt | 14336 bytes | SHA-256 verified
PASS | Temporary files removed. LAN discovery was not tested.
```

## Start a real conversation

Use the same version on both computers. Choose one way to start.

| Platform | Start the app | Terminal |
| --- | --- | --- |
| Windows CI artifact | Extract `LocalNET-Windows` and run `LocalNET.exe` | `.\LocalNET-console.exe` |
| Linux x86-64 binary archive | Extract the archive and run `./LocalNET` | `./LocalNET --cli` |
| Linux Python archive | Extract and run `./localnet.sh` | `./localnet.sh --cli` |
| Source checkout | `python -m localnet` | `python -m localnet --cli` |

For packaged builds, use [Releases](https://github.com/alifirex96/LocalNET/releases) or the artifacts of a successful [CI run](https://github.com/alifirex96/LocalNET/actions/workflows/ci.yml) for the corresponding commit. Linux archives include a per-user `./install.sh`. For older Linux systems, check `ldd --version` against the binary requirements. The Python archive requires a compatible interpreter. Astra Linux has not been tested on hardware.

The GUI uses **Russian labels**. Select **Общий чат** for the group or a contact for a private conversation. Click **Отправить файл** to offer a file. To change your name or download location, open **Настройки**. The Linux Python archive can check GitHub for updates. Set `check_updates` to `false` in your configuration to disable automatic checks.

<details>
<summary>File transfers, drag and drop, and administration</summary>

![Sending a file](docs/screenshot-files.png)
![Dropping a file on a contact](docs/screenshot-dnd.png)
![Administration panel](docs/screenshot-admin.png)

</details>

### Terminal example

Start one client with `python -m localnet --cli --nickname Alice` and the other with `python -m localnet --cli --nickname Bob`. On Alice's computer, use these commands with an existing file.

```text
/peers
/msg Bob Ready for the notes?
/send Bob "Meeting notes.txt"
/transfers
```

On Bob's computer, enter `/accept ID` or `/decline ID` with the transfer ID shown in the offer. Use `/help en` for English command help and `/quit` to close the client. If two users share a name, use a unique device ID prefix from `/peers`. Runtime messages are primarily in Russian.

## What happens offline?

- Private messages wait for both devices to reconnect. With history enabled, the queue survives a restart. Group messages reach online peers only.
- File transfers support resuming interrupted downloads and checking SHA-256. Send an image as a file to keep its original bytes or as a photo to reduce its size.
- History and received attachments stay on each computer. The optional administrator panel distributes signed block lists to clients configured to trust its public key.

## When peers do not appear

1. Check that the computers are on the same trusted subnet and that the Wi-Fi network allows devices to talk to one another.
2. Compare the discovery port and shared secret on both computers. If broadcast and multicast are unavailable, see [manual peer addresses](docs/SETUP.md).
3. Check the actual ports shown in the app. Defaults are UDP 45892 for discovery, TCP 45893 for chat and TCP 45894 for files. A busy TCP port can be replaced automatically.
4. Run `--demo` to test local delivery separately. A pass cannot confirm network reachability between computers.

[Setup and configuration](docs/SETUP.md) · [Test a release candidate](docs/TESTING.md) · [Report a problem](https://github.com/alifirex96/LocalNET/issues/new/choose)
