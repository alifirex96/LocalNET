from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from localnet import __main__, demo
from localnet.cli import CliApp


@pytest.mark.parametrize("argument,expected", [
    (r"C:\Users\Alice\note.txt", r"C:\Users\Alice\note.txt"),
    (r'"C:\My Files\two  spaces.txt"', r"C:\My Files\two  spaces.txt"),
    (r"\\files\shared\отчёт.xls", r"\\files\shared\отчёт.xls"),
    ("'/tmp/Team Notes.txt'", "/tmp/Team Notes.txt"),
    ("/tmp/O'Brien.txt", "/tmp/O'Brien.txt"),
])
def test_send_preserves_path(argument, expected):
    core = Mock()
    core.registry.find.return_value = SimpleNamespace(node_id="123", nickname="Alice Smith")
    core.send_file.return_value = SimpleNamespace(transfer_id="456", name="test", size=12)
    assert CliApp(core)._handle(f'/send "Alice Smith" {argument}')
    core.registry.find.assert_called_once_with("Alice Smith")
    core.send_file.assert_called_once_with("123", expected)


def test_private_message_preserves_punctuation():
    core = Mock()
    core.registry.find.return_value = SimpleNamespace(node_id="123")
    app = CliApp(core)
    assert app._handle("""/msg 'Alice Smith' Hello,  "Bob's team"!""")
    core.send_message.assert_called_once_with("""Hello,  "Bob's team"!""", "123")


@pytest.mark.parametrize("line", ['/send " " foo', '/send "" foo', '/send "Alice file', '/send Bob ""'])
def test_bad_arguments_do_not_send(line):
    core = Mock()
    assert CliApp(core)._handle(line)
    core.send_file.assert_not_called()


def test_console_script_selects_cli(monkeypatch):
    monkeypatch.setattr("sys.argv", ["localnet-cli", "--nickname", "Alice"])
    run = Mock(return_value=0)
    monkeypatch.setattr(__main__, "main", run)
    assert __main__.cli_main() == 0
    run.assert_called_once_with(["--cli", "--nickname", "Alice"])


def test_demo_is_isolated(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("tempfile.tempdir", str(tmp_path))
    monkeypatch.setattr(__main__, "load_config", lambda *args: pytest.fail("read user config"))
    assert __main__.main(["--demo"]) == 0
    output = capsys.readouterr().out
    assert "delivered" in output and "SHA-256 verified" in output
    assert not list(tmp_path.iterdir())


def test_demo_reports_timeout(monkeypatch, capsys):
    monkeypatch.setattr(demo, "_exchange", Mock(side_effect=demo.Empty))
    assert demo.run_demo() == 1
    assert "timed out" in capsys.readouterr().err


@pytest.mark.parametrize("command", ["/msg Alice hello", "/send Alice notes.txt", "/send abc notes.txt"])
def test_ambiguous_recipient_cannot_receive_message_or_file(command, capsys):
    from localnet.discovery import PeerRegistry, Presence

    core = Mock()
    core.registry = PeerRegistry()
    for i in ("1", "2"):
        core.registry.update(Presence("hello", "abc" + i * 29, "Alice", 42001, 42002, "", 0),
                             "127.0.0." + i)
    assert CliApp(core)._handle(command)
    assert "/peers" in capsys.readouterr().out
    core.send_message.assert_not_called()
    core.send_file.assert_not_called()
    assert core.registry.find("abc1").ip == "127.0.0.1"


def test_console_script_can_run_demo(monkeypatch):
    monkeypatch.setattr("sys.argv", ["localnet-cli", "--demo"])
    run = Mock(return_value=0)
    monkeypatch.setattr(demo, "run_demo", run)
    assert __main__.cli_main() == 0
    run.assert_called_once_with()


def test_english_help(capsys):
    assert CliApp(Mock())._handle("/help en")
    assert "Offer a file" in capsys.readouterr().out
