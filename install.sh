#!/usr/bin/env bash
# Tạo tool mới từ Streamlit Kit bằng một dòng lệnh (macOS / Linux) — không bắt buộc có Git:
#   curl -fsSL https://raw.githubusercontent.com/dducnv/streamlit-kit/stable/install.sh | bash
# Đặt sẵn tên thư mục:   ... | bash -s -- tool-bao-cao
# Tuỳ chọn (biến môi trường):
#   STREAMLIT_KIT_DIR=<thư mục cha>   mặc định ~/Projects
#   STREAMLIT_KIT_NO_GIT=1            tải bản nén kể cả khi máy có Git
#   STREAMLIT_KIT_NO_RUN=1            không hỏi mở tool sau khi tải
# Có Git: tải bằng git clone -> tool tự lưu phiên bản và nhận cập nhật khung.
# Không có Git: tải bản nén từ GitHub -> tool vẫn chạy; cài Git sau để có các tính năng trên.
set -euo pipefail

REPO="dducnv/streamlit-kit"
BRANCH="stable"
PARENT="${STREAMLIT_KIT_DIR:-$HOME/Projects}"
NAME="${1:-${STREAMLIT_KIT_NAME:-}}"

say() { printf '%s\n' "$*"; }
fail() { say "[LỖI] $*" >&2; exit 1; }

# Script chạy qua "curl | bash" nên bàn phím không nối vào stdin -> hỏi qua /dev/tty
has_tty() { [ -z "${CI:-}" ] && { : </dev/tty; } 2>/dev/null; }
ask() {
    local reply=""
    if has_tty; then
        printf '%s' "$1" >/dev/tty
        IFS= read -r reply </dev/tty || reply=""
    fi
    printf '%s' "$reply"
}

# "Tool Báo Cáo" -> "tool-bao-cao"
slugify() {
    local s
    s=$(printf '%s' "$1" | sed 's/đ/d/g; s/Đ/D/g')
    if command -v python3 >/dev/null 2>&1; then
        s=$(printf '%s' "$s" | python3 -c 'import sys,unicodedata; t=unicodedata.normalize("NFD", sys.stdin.read()); print("".join(c for c in t if unicodedata.category(c) != "Mn"))')
    else
        s=$(printf '%s' "$s" | iconv -f UTF-8 -t ASCII//TRANSLIT 2>/dev/null || printf '%s' "$s")
    fi
    printf '%s' "$s" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//'
}

git_works() {
    [ -z "${STREAMLIT_KIT_NO_GIT:-}" ] || return 1
    command -v git >/dev/null 2>&1 || return 1
    # macOS: /usr/bin/git có sẵn nhưng chỉ là lối tắt tới bộ công cụ chưa cài -> kiểm tra trước để không bật hộp thoại
    if [ "$(uname -s)" = "Darwin" ] && [ "$(command -v git)" = "/usr/bin/git" ]; then
        xcode-select -p >/dev/null 2>&1 || return 1
    fi
    git --version >/dev/null 2>&1
}

download() {  # $1 = URL -> stdout
    if command -v curl >/dev/null 2>&1; then curl -fsSL "$1"
    elif command -v wget >/dev/null 2>&1; then wget -qO- "$1"
    else fail "Máy không có curl hoặc wget để tải khung."
    fi
}

say ""
say "== Streamlit Kit — tạo tool mới =="
say ""

[ -n "$NAME" ] || NAME=$(ask "Tên tool (vd: Tool Báo Cáo): ")
SLUG=$(slugify "${NAME:-tool-moi}")
[ -n "$SLUG" ] || SLUG="tool-moi"
TARGET="$PARENT/$SLUG"

[ -e "$TARGET" ] && fail "Thư mục $TARGET đã có. Chạy lại và chọn tên khác."
mkdir -p "$PARENT"

if git_works; then
    say "Đang tải khung bằng Git vào $TARGET ..."
    git clone --quiet --branch "$BRANCH" --single-branch "https://github.com/$REPO.git" "$TARGET" \
        || fail "Không tải được khung (kiểm tra mạng rồi chạy lại)."
    HAS_GIT=1
else
    say "Đang tải khung (bản nén) vào $TARGET ..."
    mkdir -p "$TARGET"
    if ! download "https://codeload.github.com/$REPO/tar.gz/refs/heads/$BRANCH" \
            | tar -xzf - --strip-components=1 -C "$TARGET"; then
        rm -rf "$TARGET"
        fail "Không tải được khung (kiểm tra mạng rồi chạy lại)."
    fi
    HAS_GIT=0
fi
[ -f "$TARGET/app.py" ] || fail "Tải xong nhưng thiếu file app.py — chạy lại thử."
chmod +x "$TARGET/run.sh" 2>/dev/null || true

say ""
say "[OK] Đã tạo tool tại: $TARGET"
if [ "$HAS_GIT" = 0 ]; then
    say ""
    say "Lưu ý: máy chưa có Git nên tool chưa tự lưu phiên bản và chưa nhận cập nhật khung."
    if [ "$(uname -s)" = "Darwin" ]; then
        say "  Cài Git: gõ  xcode-select --install  rồi nhờ AI \"liên kết tool với khung gốc\"."
    else
        say "  Cài Git (vd Ubuntu: sudo apt install git) rồi nhờ AI \"liên kết tool với khung gốc\"."
    fi
fi
say ""
say "Bước tiếp theo:"
say "  1. Mở thư mục trên bằng công cụ AI (Claude Code, Cursor, Codex...)."
say "  2. Nói với AI: \"Làm theo AGENTS.md. Tôi muốn làm tool: <mô tả việc bạn muốn tự động hoá>\""
say "  3. Mở tool: cd \"$TARGET\" && ./run.sh"
say ""

if [ -z "${STREAMLIT_KIT_NO_RUN:-}" ] && has_tty; then
    answer=$(ask "Cài đặt và mở tool mẫu ngay bây giờ? [Y/n] ")
    case "$answer" in
        [nN]*) ;;
        *) cd "$TARGET" && exec ./run.sh </dev/tty ;;
    esac
fi
