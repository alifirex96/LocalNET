#!/bin/sh
# Упаковка Linux-архивов релиза.
#
#   packaging/linux/make-release.sh <версия, напр. v0.2.0> <dist/LocalNET (onedir) или "-"> <каталог вывода>
#
# Создаёт:
#   LocalNET-<версия>-linux-x86_64.tar.gz — собранная программа (Python не нужен);
#   LocalNET-<версия>-python.tar.gz       — исходники для системного python3
#                                           (Astra Linux с ЗПС, любые архитектуры).
# В каждом архиве: install.sh (установка без root), лаунчер, иконка, README, LICENSE.
set -eu

VERSION="$1"
ONEDIR="$2"
OUT="$3"
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
PKG="$ROOT/packaging/linux"

mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

add_common() {
    cp "$PKG/install.sh" "$PKG/localnet-launcher.sh" "$PKG/localnet.png" "$1/"
    cp "$ROOT/README.md" "$ROOT/README.ru.md" "$ROOT/LICENSE" "$ROOT/CHANGELOG.md" \
       "$ROOT/CONTRIBUTING.md" "$ROOT/SECURITY.md" "$1/"
    mkdir -p "$1/docs" "$1/packaging/linux"
    cp "$ROOT"/docs/*.md "$ROOT"/docs/screenshot-*.png "$1/docs/"
    cp "$PKG/localnet.png" "$1/packaging/linux/"
    chmod +x "$1/install.sh" "$1/localnet-launcher.sh"
}

# --- вариант для системного python3 ------------------------------------------
PY="LocalNET-$VERSION-python"
mkdir -p "$WORK/$PY"
cp -R "$ROOT/localnet" "$WORK/$PY/"
find "$WORK/$PY" -name '__pycache__' -type d -prune -exec rm -rf {} +
# tkdnd для перетаскивания файлов (если установлен в среде сборки): только Linux x86_64.
# При включённой ЗПС его библиотека не загрузится — тогда работают кнопка и Ctrl+V.
DND=$(python3 -c 'import os, tkinterdnd2; print(os.path.dirname(tkinterdnd2.__file__))' 2>/dev/null || true)
if [ -n "$DND" ] && [ -d "$DND/tkdnd/linux-x64" ]; then
    mkdir -p "$WORK/$PY/tkinterdnd2/tkdnd"
    cp "$DND"/*.py "$WORK/$PY/tkinterdnd2/"
    cp -R "$DND/tkdnd/linux-x64" "$WORK/$PY/tkinterdnd2/tkdnd/"
    echo "tkinterdnd2 добавлен в python-вариант"
fi
add_common "$WORK/$PY"
cat > "$WORK/$PY/localnet.sh" <<'EOF'
#!/bin/sh
# Запуск без установки: ./localnet.sh (GUI) или ./localnet.sh --cli
DIR=$(cd "$(dirname "$0")" && pwd)
PYTHONPATH="$DIR${PYTHONPATH:+:$PYTHONPATH}" exec python3 -m localnet "$@"
EOF
chmod +x "$WORK/$PY/localnet.sh"
cat > "$WORK/$PY/localnet-admin.sh" <<'ADMINEOF'
#!/bin/sh
# Админ-панель (блокировка пользователей): ./localnet-admin.sh
DIR=$(cd "$(dirname "$0")" && pwd)
PYTHONPATH="$DIR${PYTHONPATH:+:$PYTHONPATH}" exec python3 -m localnet --admin "$@"
ADMINEOF
chmod +x "$WORK/$PY/localnet-admin.sh"
tar -C "$WORK" -czf "$OUT/$PY.tar.gz" "$PY"
echo "$OUT/$PY.tar.gz"

# --- собранная программа -----------------------------------------------------
if [ "$ONEDIR" != "-" ]; then
    BIN="LocalNET-$VERSION-linux-x86_64"
    mkdir -p "$WORK/$BIN"
    cp -R "$ONEDIR/LocalNET" "$ONEDIR/_internal" "$WORK/$BIN/"
    chmod +x "$WORK/$BIN/LocalNET"
    cat > "$WORK/$BIN/LocalNET-Admin" <<'ADMINEOF'
#!/bin/sh
# Админ-панель LocalNET (блокировка пользователей)
DIR=$(cd "$(dirname "$0")" && pwd)
exec "$DIR/LocalNET" --admin "$@"
ADMINEOF
    chmod +x "$WORK/$BIN/LocalNET-Admin"
    add_common "$WORK/$BIN"
    tar -C "$WORK" -czf "$OUT/$BIN.tar.gz" "$BIN"
    echo "$OUT/$BIN.tar.gz"
fi

(cd "$OUT" && sha256sum LocalNET-"$VERSION"-*.tar.gz > SHA256SUMS.txt)
echo "$OUT/SHA256SUMS.txt"
