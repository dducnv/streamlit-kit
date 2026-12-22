#!/usr/bin/env bash
# Khoi dong tool tren macOS / Linux:  ./run.sh   (hoac: bash run.sh)
# Cach chinh: uv tu tai dung ban Python (.python-version) va thu vien da khoa (uv.lock) - khong can cai Python truoc.
# Du phong (khong tai duoc uv, hoac TOOL_NO_UV=1): dung Python co san + pip voi requirements.txt.
set -u
cd "$(dirname "$0")"

VENV_PY=".venv/bin/python"
STAMP=".venv/requirements.installed"

find_uv() {
    if command -v uv >/dev/null 2>&1; then command -v uv; return 0; fi
    if [ -x "$HOME/.local/bin/uv" ]; then echo "$HOME/.local/bin/uv"; return 0; fi
    return 1
}

install_uv() {
    echo "[1/3] Lan dau: tai cong cu cai dat uv (vao ~/.local/bin, khong can quyen admin, khong sua PATH) ..."
    if command -v curl >/dev/null 2>&1; then
        curl -LsSf https://astral.sh/uv/install.sh | env UV_NO_MODIFY_PATH=1 sh
    elif command -v wget >/dev/null 2>&1; then
        wget -qO- https://astral.sh/uv/install.sh | env UV_NO_MODIFY_PATH=1 sh
    fi
}

find_python() {
    for cmd in python3.15 python3.14 python3.13 python3.12 python3.11 python3.10 python3; do
        if command -v "$cmd" >/dev/null 2>&1 && \
           "$cmd" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
            echo "$cmd"; return 0
        fi
    done
    return 1
}

# 0. .venv cu bi hong thi tao lai
if [ -e "$VENV_PY" ] && ! "$VENV_PY" -c 'import sys' >/dev/null 2>&1; then
    echo "[INFO] Moi truong .venv bi hong, dang tao lai..."
    rm -rf .venv
fi

# 1-2. Cach chinh: uv
UV=""
if [ -z "${TOOL_NO_UV:-}" ]; then
    UV="$(find_uv)" || { install_uv; UV="$(find_uv)"; } || UV=""
    [ -z "$UV" ] && echo "[CANH BAO] Khong tai duoc uv (mang / proxy cong ty?) - dung cach cai du phong bang pip."
fi

if [ -n "$UV" ]; then
    echo "[2/3] Chuan bi Python va thu vien (lan dau mat vai phut) ..."
    "$UV" sync || { echo "[LOI] Cai thu vien that bai. Gui thong bao loi phia tren cho AI de sua."; exit 1; }
else
    # Du phong: Python co san + pip
    if [ -x "$VENV_PY" ] && ! "$VENV_PY" -m pip --version >/dev/null 2>&1; then
        rm -rf .venv  # .venv do uv tao khong co pip -> tao lai
    fi
    if [ ! -x "$VENV_PY" ]; then
        PY_CMD="$(find_python)"
        if [ -z "$PY_CMD" ]; then
            echo "[!] Khong tai duoc uv va khong tim thay Python 3.10 tro len."
            if [[ "$OSTYPE" == darwin* ]] && command -v brew >/dev/null 2>&1; then
                read -r -p "Tu dong cai Python 3.12 bang Homebrew? [y/N] " ans
                [[ "$ans" =~ ^[Yy]$ ]] && brew install python@3.12
                PY_CMD="$(find_python)"
            fi
            if [ -z "$PY_CMD" ]; then
                echo "Vui long cai Python tai https://www.python.org/downloads/ roi chay lai ./run.sh"
                exit 1
            fi
        fi
        echo "[1/3] Tao moi truong ao .venv bang $PY_CMD ..."
        "$PY_CMD" -m venv .venv || { echo "[LOI] Khong tao duoc .venv"; exit 1; }
        rm -f "$STAMP"  # .venv moi -> cai lai thu vien day du
    fi
    # Chi cai lai thu vien khi requirements.txt thay doi
    if ! cmp -s requirements.txt "$STAMP"; then
        echo "[2/3] Cai dat thu vien ..."
        "$VENV_PY" -m pip install --upgrade pip --disable-pip-version-check -q
        "$VENV_PY" -m pip install -r requirements.txt --disable-pip-version-check \
            || { echo "[LOI] Cai thu vien that bai. Gui thong bao loi phia tren cho AI de sua."; exit 1; }
        cp requirements.txt "$STAMP"
    fi
fi

"$VENV_PY" scripts/bootstrap.py

# 3. Chay app (TOOL_CHECK_ONLY=1: chi kiem tra, dung cho GitHub Actions)
if [ -n "${TOOL_CHECK_ONLY:-}" ]; then
    exec "$VENV_PY" scripts/check.py
fi
echo "[3/3] Dang mo ung dung tren trinh duyet. Bam Ctrl+C de tat app."
exec "$VENV_PY" -m streamlit run app.py
