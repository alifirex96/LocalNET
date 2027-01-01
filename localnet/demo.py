"""One-machine demo using real transports and disposable data, without discovery."""

from __future__ import annotations

import secrets
import sys
import time
from contextlib import ExitStack
from pathlib import Path
from queue import Empty, Queue
from tempfile import TemporaryDirectory

from . import __version__
from .discovery import PeerRegistry, Presence
from .file_transfer import FileTransferManager
from .messaging import PyMessenger
from .models import TransferState, new_id
from .utils import sha256_file

LOOPBACK = "127.0.0.1"
TIMEOUT = 10


def run_demo() -> int:
    try:
        with TemporaryDirectory(prefix="localnet-demo-") as directory, ExitStack() as stack:
            _exchange(Path(directory), stack)
    except Empty:
        print("Demo timed out. Check local loopback access.", file=sys.stderr)
        return 1
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Demo failed: {exc}", file=sys.stderr)
        return 1
    print("PASS | Temporary files removed. LAN discovery was not tested.")
    return 0


def _exchange(root: Path, stack: ExitStack) -> None:
    secret = secrets.token_hex(32)
    inbox, receipts, sent, received = Queue(), Queue(), Queue(), Queue()
    alice, bob = new_id(), new_id()
    peers = PeerRegistry()
    sender = PyMessenger(alice, lambda: "Alice", peers, 0, secret=secret,
                         bind_host=LOOPBACK, on_delivered=lambda mid, peer: receipts.put((mid, peer)))
    receiver = PyMessenger(bob, lambda: "Bob", PeerRegistry(), 0, secret=secret,
                           bind_host=LOOPBACK, on_message=inbox.put)

    def report(queue):
        def update(transfer):
            if transfer.state.finished:
                queue.put(transfer)
        return update

    upload = FileTransferManager(alice, lambda: "Alice", 0, lambda: root, secret=secret,
                                 bind_host=LOOPBACK, on_update=report(sent))
    download = FileTransferManager(bob, lambda: "Bob", 0, lambda: root / "inbox", secret=secret,
                                   bind_host=LOOPBACK, on_update=report(received),
                                   on_offer=lambda offer: True)
    for service in (receiver, sender, download, upload):
        stack.callback(service.stop)
        service.start()
    peer, _, _ = peers.update(Presence("hello", bob, "Bob", receiver.port, download.port,
                                      __version__, time.time()), LOOPBACK)
    print(f"LocalNET {__version__} | {sender.transport_name} | {LOOPBACK}")
    message = sender.send("Hello, Bob!", to=bob)
    incoming = inbox.get(timeout=TIMEOUT)
    receipt = receipts.get(timeout=TIMEOUT)
    if (incoming.text != message.text or incoming.to != bob or incoming.sender_id != alice
            or receipt != (message.msg_id, bob)):
        raise RuntimeError("Unexpected message or receipt")
    print("1/2 | Alice -> Bob | Hello, Bob! | delivered")
    source = root / "sample.txt"
    source.write_bytes(b"LocalNET demo\n" * 1024)
    upload.send_file(peer, source)
    for queue in (sent, received):
        result = queue.get(timeout=TIMEOUT)
        if result.state != TransferState.DONE:
            raise RuntimeError(result.error or result.state.name)
    if sha256_file(source) != sha256_file(root / "inbox" / source.name):
        raise RuntimeError("File checksum mismatch")
    print(f"2/2 | {source.name} | {source.stat().st_size} bytes | SHA-256 verified")
