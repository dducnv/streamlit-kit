#!/usr/bin/env bash
# Khoi dong tool tren macOS / Linux:  ./run.sh   (hoac: bash run.sh)
set -u
cd "$(dirname "$0")"

VENV_PY=".venv/bin/python"
STAMP=".venv/requirements.installed"

find_python() {
    for cmd in python3.12 python3.13 python3.11 python3.10 python3; do
        if command -v "$cmd" >/dev/null 2>&1 && \
           "$cmd" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
            echo "$cmd"; return 0
        fi
    done
    return 1
}

# 0. .venv cu bi hong thi tao lai
if [ -x "$VENV_PY" ] && ! "$VENV_PY" -c 'import sys' >/dev/null 2>&1; then
    echo "[INFO] Moi truong .venv bi hong, dang tao lai..."
    rm -rf .venv
fi

# 1. Tim Python >= 3.10 va tao .venv
if [ ! -x "$VENV_PY" ]; then
    PY_CMD="$(find_python)"
    if [ -z "$PY_CMD" ]; then
        echo "[!] Khong tim thay Python 3.10 tro len."
        if [[ "$OSTYPE" == darwin* ]] && command -v brew >/dev/null 2>&1; then
            read -r -p "Tu dong cai Python 3.12 bang Homebrew? [y/N] " ans
            [[ "$ans" =~ ^[Yy]$ ]] && brew install python@3.12
            PY_CMD="$(find_python)"
        fi
        if [ -z "$PY_CMD" ]; then
            echo "Vui long cai Python 3.12 tai https://www.python.org/downloads/ roi chay lai ./run.sh"
            exit 1
        fi
    fi
    echo "[1/3] Tao moi truong ao .venv bang $PY_CMD ..."
    "$PY_CMD" -m venv .venv || { echo "[LOI] Khong tao duoc .venv"; exit 1; }
    rm -f "$STAMP"  # .venv moi -> cai lai thu vien day du
fi

# 2. Chi cai lai thu vien khi requirements.txt thay doi
if ! cmp -s requirements.txt "$STAMP"; then
    echo "[2/3] Cai dat thu vien ..."
    "$VENV_PY" -m pip install --upgrade pip --disable-pip-version-check -q
    "$VENV_PY" -m pip install -r requirements.txt --disable-pip-version-check \
        || { echo "[LOI] Cai thu vien that bai. Gui thong bao loi phia tren cho AI de sua."; exit 1; }
    cp requirements.txt "$STAMP"
fi

"$VENV_PY" scripts/bootstrap.py

# 3. Chay app (TOOL_CHECK_ONLY=1: chi kiem tra, dung cho GitHub Actions)
if [ -n "${TOOL_CHECK_ONLY:-}" ]; then
    exec "$VENV_PY" scripts/check.py
fi
echo "[3/3] Dang mo ung dung tren trinh duyet. Bam Ctrl+C de tat app."
exec "$VENV_PY" -m streamlit run app.py
