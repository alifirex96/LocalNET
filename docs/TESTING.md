# Testing a release candidate

[Setup](SETUP.md) · [Contributing](../CONTRIBUTING.md)

## Single machine

1. Run `python -m localnet --version` and `python -m localnet --demo`. Expect `PASS` and exit code 0. No user profile should be created by the demo.
2. Run `python -m pytest -q`. Check the skip summary. In Linux CI, a missing display skips the desktop test. Run `xvfb-run -a python -m pytest -q tests/test_desktop.py` to cover it separately.
3. Build with `pyinstaller --clean --noconfirm build.spec` from the development environment. On Windows run `.\dist\LocalNET-console.exe --demo` and launch the GUI from the same directory.
4. For Linux, use the commands below on the target build system. Run the compatibility check before distributing a binary.

```sh
LOCALNET_ONEDIR=1 pyinstaller --clean --noconfirm build.spec
dist/LocalNET/LocalNET --demo
sh packaging/linux/check-glibc.sh dist/LocalNET 2.35
sh packaging/linux/make-release.sh rc-test dist/LocalNET out
(cd out && sha256sum -c SHA256SUMS.txt)
```

To test the source archive independently, run `sh packaging/linux/make-release.sh rc-source - out`. Extract it into a clean directory, run `./localnet.sh --demo` and test `./install.sh` in a disposable user profile.

## Two devices on a trusted network

Use different test profiles and a harmless sample file. Record exact application versions, operating systems, transport and observed results. Avoid publishing network addresses.

| Exercise | Expected result |
| --- | --- |
| Start one Windows and one Linux client | Each device appears in the other's peer list |
| Send group and private messages with non-ASCII text | The intended recipients see the correct text and the sender sees acknowledgements |
| Disconnect Bob, send a private message and restart Alice with history enabled | The queued message arrives once both clients reconnect |
| Decline one file, then accept a file with spaces in the name | The first transfer is declined and the second file matches its source |
| Interrupt a large transfer and retry | The client resumes a valid partial transfer and verifies the final bytes |
| Send an image as a file, then reopen the conversation | The original is available after restart with history enabled |
| Repeat with `--transport python` on one client and pyzmq on the other | Messages and files still arrive |

Compare files using `Get-FileHash -Algorithm SHA256` on Windows or `sha256sum` on Linux. For Astra Linux, record the exact OS, Python and glibc versions and whether the system allows Tk. Do not mark an untested platform as verified.

## Release decision

Check the commit that produced each artifact. Confirm that the release tag matches the package version and both manuals describe the shipped commands. Keep candidates separate from stable releases until the relevant checks pass. The current release workflow publishes Linux archives. Windows downloads come from CI artifacts.
