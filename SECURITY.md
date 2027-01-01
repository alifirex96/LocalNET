# Privacy and security

LocalNET is intended for trusted local networks. It does not encrypt chat traffic, file contents or the local message database. A shared secret is a group credential. Anyone with it is part of the same trust group. Signed block lists apply to cooperating clients that trust the administrator's public key.

- Keep file acceptance manual. Do not open unexpected attachments.
- Protect your configuration, history, attachment cache and `admin_key.json`. Only distribute the administrator's **public** key to clients.
- Automatic update checks in the Linux Python distribution can be disabled with `"check_updates": false`. Chat itself does not require internet access.

## Reporting

If the repository's Security tab offers **Report a vulnerability**, use that private channel. Otherwise open an issue asking the maintainer for a private contact method. Leave sensitive details out of public issues. Never upload secrets, configuration files, private messages, raw databases or unredacted logs.

## Для пользователей

Используйте LocalNET в доверенной сети. Содержимое сообщений, файлов и локальной истории не шифруется. Оставьте ручное подтверждение входящих файлов. Не публикуйте конфигурацию, переписку и закрытый ключ администратора. Для конфиденциального обращения используйте приватную форму GitHub, если она доступна, или запросите у сопровождающего закрытый канал связи.
