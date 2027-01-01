"""Консольный интерфейс LocalNET — для отладки и серверов без графики.

Команды::

    текст                 — сообщение в общий чат
    /peers                — список пиров
    /msg <пир> <текст>    — личное сообщение (пир: ник, IP или начало node_id)
    /send <пир> <путь>    — отправить файл
    /transfers            — список передач
    /cancel <id>          — отменить передачу (достаточно начала id)
    /accept <id> | /decline <id> — решение по входящему файлу
    /react [like|ok|star|smile|sad] — реакция на последнее полученное сообщение
    /nick <новый ник>     — сменить ник
    /help, /help en (English), /quit
"""

from __future__ import annotations

import queue
import re
import sys
import threading
import time
from datetime import datetime

from .app import LocalNetCore
from .models import REACTIONS, EventType, FileOffer, TransferState
from .utils import human_size, human_speed


HELP_EN = """LocalNET | Type a message to send it to everyone online.
  /peers                         List devices and their IDs
  /msg "Alice Smith" Hello       Send a private message
  /send "Alice Smith" "a b.txt"  Offer a file
  /transfers                     Show transfer IDs and progress
  /accept ID  /decline ID        Respond to an incoming offer
  /cancel ID                     Cancel a transfer
  /react like|ok|star|smile|sad  React to the last incoming message
  /nick NAME                     Change your display name
  /quit                          Close the client
Use a unique device ID prefix instead of a name if there are duplicates.
"""


# Only the recipient is a token. The remaining text is literal, including
# Windows backslashes, consecutive spaces and quotes in a private message.
_TARGET = re.compile(r"""^(?:"([^"]+)"|'([^']+)'|([^\s"']\S*))\s+(.+)$""")


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] in ('"', "'") and value[-1] == value[0]:
        return value[1:-1]
    return value


def _target_and_body(value: str, *, is_path: bool) -> tuple[str, str]:
    match = _TARGET.fullmatch(value)
    if not match:
        raise ValueError('/send "Alice Smith" "notes.txt"  |  /msg "Alice Smith" Hello')
    double, single, plain, body = match.groups()
    if is_path:
        body = _unquote(body)
    target = (double or single or plain).strip()
    if not target or not body:
        raise ValueError("Missing recipient or content")
    return target, body


class CliApp:
    def __init__(self, core: LocalNetCore) -> None:
        self.core = core
        self.offers: dict[str, FileOffer] = {}
        self._stop = threading.Event()
        self._last_progress: dict[str, float] = {}
        self.last_received = None

    def run(self) -> int:
        self.core.start()
        print(f"LocalNET CLI. Ник: {self.core.get_nickname()}, IP: {self.core.local_ip}, "
              f"сообщения TCP {self.core.messenger.port}, файлы TCP {self.core.files.port}. "
              f"Загрузки: {self.core.config.download_path}. /help — справка, /help en — English.")
        printer = threading.Thread(target=self._event_loop, name="cli-events", daemon=True)
        printer.start()
        try:
            for line in sys.stdin:
                if not self._handle(line.rstrip("\n")):
                    break
        except KeyboardInterrupt:
            pass
        finally:
            self._stop.set()
            self.core.stop()
        return 0

    # ------------------------------------------------------------------ #

    def _handle(self, line: str) -> bool:
        line = line.strip()
        if not line:
            return True
        if not line.startswith("/"):
            self._send(line, None)
            return True
        parts = line.split(maxsplit=1)
        cmd = parts[0].lower()
        body = parts[1] if len(parts) == 2 else ""
        args = body.split()
        try:
            if cmd in ("/quit", "/exit", "/q"):
                return False
            if cmd == "/help":
                print(HELP_EN if body.lower() == "en" else __doc__)
            elif cmd == "/peers":
                self._print_peers()
            elif cmd == "/msg":
                target, text = _target_and_body(body, is_path=False)
                peer_id = self._message_recipient(target)
                if peer_id:
                    self._send(text, peer_id)
            elif cmd == "/send":
                target, path = _target_and_body(body, is_path=True)
                peer = self._peer(target)
                if peer:
                    t = self.core.send_file(peer.node_id, path)
                    print(f"→ передача {t.transfer_id[:8]}: «{t.name}» ({human_size(t.size)}) → {peer.nickname}")
            elif cmd == "/transfers":
                for t in self.core.files.all():
                    print(f"  {t.transfer_id[:8]} {t.direction.value:7} {t.name} {human_size(t.size)} "
                          f"{t.progress * 100:5.1f}% {t.state.value} {t.error}")
            elif cmd == "/cancel" and args:
                tid = self._match(args[0], [t.transfer_id for t in self.core.files.all()])
                print("Отменено" if tid and self.core.cancel_transfer(tid) else "Передача не найдена")
            elif cmd in ("/accept", "/decline") and args:
                tid = self._match(args[0], list(self.offers))
                offer = self.offers.pop(tid, None) if tid else None
                if offer is None:
                    print("Нет такого предложения")
                else:
                    offer.resolve(cmd == "/accept")
            elif cmd == "/react":
                code = args[0] if args else "like"
                if self.last_received is None:
                    print("Нет полученных сообщений")
                elif code not in REACTIONS:
                    print("Реакции: " + ", ".join(REACTIONS))
                else:
                    self.core.react(self.last_received.msg_id, code)
                    print(f"Реакция {REACTIONS[code]} отправлена")
            elif cmd == "/nick" and args:
                self.core.set_nickname(_unquote(body))
                print(f"Ник изменён: {self.core.get_nickname()}")
            else:
                print("Неизвестная команда или не хватает аргументов. /help — справка, /help en — English.")
        except (ValueError, OSError) as exc:
            print(f"Ошибка: {exc}")
        return True

    def _send(self, text: str, to) -> None:
        try:
            msg = self.core.send_message(text, to)
            if msg.queued:
                print("Личное сообщение в очереди доставки.")
        except ValueError as exc:
            print(f"Ошибка: {exc}")

    def _peer(self, query: str):
        peer = self.core.registry.find(query)
        if peer is None:
            print(f"Пир «{query}» не найден. /peers — список.")
        return peer

    def _message_recipient(self, query: str):
        peer = self.core.registry.find(query)
        if peer is not None:
            return peer.node_id
        q = query.casefold()
        matches = [node_id for node_id, (name, ip, _) in self.core.history.contacts().items()
                   if node_id.startswith(q) or name.casefold() == q or ip == q]
        if len(matches) == 1:
            return matches[0]
        print(f"Не удалось однозначно найти «{query}». Укажите имя или ID устройства.")
        return None

    @staticmethod
    def _match(prefix: str, ids: list[str]):
        found = [i for i in ids if i.startswith(prefix)]
        return found[0] if len(found) == 1 else None

    def _print_peers(self) -> None:
        peers = sorted(self.core.registry.all(), key=lambda p: (not p.online, p.nickname.lower()))
        if not peers:
            print("  (пиров пока нет)")
        for p in peers:
            seen = datetime.fromtimestamp(p.last_seen).strftime("%H:%M:%S")
            print(f"  {'●' if p.online else '○'} {p.nickname:24} {p.ip:15} "
                  f"{'online ' if p.online else 'offline'} {seen}  {p.node_id[:8]}")

    # ------------------------------------------------------------------ #

    def _event_loop(self) -> None:
        while not self._stop.is_set():
            try:
                ev = self.core.events.get(timeout=0.2)
            except queue.Empty:
                continue
            d = ev.data
            ts = time.strftime("%H:%M:%S")
            if ev.type == EventType.PEER_UPDATED:
                print(f"[{ts}] + {d.nickname} ({d.ip}) online")
            elif ev.type == EventType.PEER_OFFLINE:
                print(f"[{ts}] - {d.nickname} ({d.ip}) offline")
            elif ev.type == EventType.MESSAGE:
                kind = "ЛС " if d.is_private else ""
                print(f"[{ts}] {kind}<{d.sender_nick}> {d.text}")
                self.last_received = d
                # Сообщение показано в терминале — считаем прочитанным.
                self.core.mark_read(self.core.history.conv_of(d))
            elif ev.type == EventType.MESSAGE_READ:
                names = self.core.registry.get(d[0])
                print(f"[{ts}] ✓✓ прочитано: {names.nickname if names else d[0][:8]}")
            elif ev.type == EventType.MESSAGES_DELETED:
                print(f"[{ts}] удалено сообщений: {len(d)}")
            elif ev.type == EventType.BANS_UPDATED:
                ban = self.core.my_ban()
                print(f"[{ts}] список блокировок обновлён" + (f"; вы заблокированы {ban.describe()}" if ban else ""))
            elif ev.type == EventType.PEER_MERGED:
                print(f"[{ts}] диалоги {d[0][:8]} и {d[1][:8]} объединены")
            elif ev.type == EventType.REACTION:
                peer = self.core.registry.get(d[1])
                if d[2]:
                    print(f"[{ts}] {peer.nickname if peer else d[1][:8]} отреагировал(а) {REACTIONS.get(d[2], '')}")
            elif ev.type == EventType.MESSAGE_FAILED:
                peer = self.core.registry.get(d[1])
                print(f"[{ts}] ! сообщение не доставлено: {peer.nickname if peer else d[1][:8]}")
            elif ev.type == EventType.MESSAGE_DELIVERED:
                peer = self.core.registry.get(d[1])
                print(f"[{ts}] ✓✓ сообщение доставлено: {peer.nickname if peer else d[1][:8]}")
            elif ev.type == EventType.FILE_OFFER:
                t = d.transfer
                self.offers[t.transfer_id] = d
                print(f"[{ts}] ? {t.peer_nick} предлагает файл «{t.name}» ({human_size(t.size)}). "
                      f"/accept {t.transfer_id[:8]} или /decline {t.transfer_id[:8]}")
            elif ev.type == EventType.TRANSFER_UPDATED:
                self._print_transfer(d, ts)
            elif ev.type in (EventType.ERROR, EventType.INFO):
                print(f"[{ts}] {d}")

    def _print_transfer(self, t, ts: str) -> None:
        if t.state.finished:
            extra = f" → {t.path}" if t.state == TransferState.DONE and t.path and t.direction.value == "receive" else ""
            print(f"[{ts}] {t.transfer_id[:8]} «{t.name}»: {t.state.value} {t.error}{extra}")
            return
        now = time.monotonic()
        if now - self._last_progress.get(t.transfer_id, 0) < 2:
            return
        self._last_progress[t.transfer_id] = now
        print(f"[{ts}] {t.transfer_id[:8]} «{t.name}»: {t.state.value} {t.progress * 100:5.1f}% "
              f"{human_speed(t.speed) if t.speed else ''}")
