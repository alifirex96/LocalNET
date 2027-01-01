"""Start and close the actual desktop client without advertising a test peer."""

import os
import sys

import pytest


@pytest.mark.skipif(sys.platform.startswith("linux") and not os.getenv("DISPLAY"),
                    reason="Run under xvfb-run for the Linux GUI smoke test")
def test_desktop_start_and_close(tmp_path, monkeypatch):
    tk = pytest.importorskip("tkinter")
    from tkinter import messagebox

    from localnet.app import LocalNetCore
    from localnet.config import Config
    from localnet.gui import LocalNetGui

    config = Config(path=str(tmp_path / "demo.json"), nickname="Demo", check_updates=False,
                    broadcast_addresses=[], multicast_group="", discovery_port=0,
                    msg_port=0, file_port=0, transport="python")
    errors = []
    monkeypatch.setattr(messagebox, "showerror", lambda *args, **kw: errors.append(args))
    gui = LocalNetGui(LocalNetCore(config))
    assert isinstance(gui.root, tk.Tk)
    gui.root.report_callback_exception = lambda *args: errors.append(args)
    gui.root.after(500, gui.on_close)
    assert gui.run() == 0
    assert not errors
