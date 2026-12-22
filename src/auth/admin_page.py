"""Màn hình "Người dùng" (chỉ quản trị viên): tài khoản + nhật ký sử dụng. Khung cung cấp, tool không cần sửa."""
import pandas as pd
import streamlit as st

from src.auth.activity import log_activity, read_activity
from src.auth.gate import require_role
from src.auth.texts import TEXTS
from src.auth.users import ROLES, add_user, delete_user, load_users, update_user
from src.utils.ui import page_header, text

require_role("admin")
page_header(text("page", TEXTS), ":material/manage_accounts:", text("page_desc", TEXTS))
role_names = dict(item.split("=") for item in text("roles", TEXTS).split("|"))
tab_users, tab_log = st.tabs([text("tab_users", TEXTS), text("tab_log", TEXTS)])


def _apply(action: str, name: str, **changes) -> None:
    try:
        update_user(name, **changes) if changes else delete_user(name)
    except ValueError as exc:
        st.error(str(exc))
        return
    log_activity(action, name)
    st.toast(text("done", TEXTS), icon=":material/check:")


with tab_users:
    users = load_users()
    if users:
        st.dataframe([{text("name", TEXTS): name, text("role", TEXTS): role_names.get(u.get("role"), u.get("role")),
                       text("active", TEXTS): u.get("active", True), text("created", TEXTS): u.get("created", "")}
                      for name, u in sorted(users.items())], hide_index=True, width="stretch")
    else:
        st.info(text("no_users", TEXTS), icon=":material/group:")

    with st.form("auth_add_user", clear_on_submit=True):
        st.subheader(text("add", TEXTS))
        new_name = st.text_input(text("name", TEXTS))
        new_password = st.text_input(text("password", TEXTS), type="password")
        new_role = st.selectbox(text("role", TEXTS), ROLES, format_func=lambda r: role_names.get(r, r))
        if st.form_submit_button(text("add", TEXTS), type="primary", icon=":material/person_add:"):
            try:
                add_user(new_name, new_password, new_role)
            except ValueError as exc:
                st.error(str(exc))
            else:
                log_activity(text("add", TEXTS), new_name.strip().casefold())
                st.success(text("added", TEXTS, name=new_name.strip().casefold()))
                st.rerun()

    if users:
        st.subheader(text("edit", TEXTS))
        who = st.selectbox(text("pick", TEXTS), sorted(users), key="auth_pick")
        password = st.text_input(text("new_password", TEXTS), type="password", key="auth_reset_password")
        reset_col, lock_col, delete_col = st.columns(3)
        if reset_col.button(text("reset", TEXTS), icon=":material/key:", width="stretch"):
            _apply(text("reset", TEXTS), who, password=password)
        active = users[who].get("active", True)
        if lock_col.button(text("lock" if active else "unlock", TEXTS), width="stretch",
                           icon=":material/lock:" if active else ":material/lock_open:"):
            _apply(text("lock" if active else "unlock", TEXTS), who, active=not active)
            st.rerun()
        with delete_col.popover(text("delete", TEXTS), icon=":material/delete:", width="stretch"):
            st.write(text("confirm_delete", TEXTS, name=who))
            if st.button(text("delete", TEXTS), type="primary", key="auth_confirm_delete"):
                _apply(text("delete", TEXTS), who)
                st.rerun()

with tab_log:
    days = st.selectbox(text("days", TEXTS), [1, 7, 30, 90], index=2,
                        format_func=lambda n: text("days_fmt", TEXTS, n=str(n)))
    entries = read_activity(days)
    people = sorted({e.get("user", "") for e in entries if e.get("user")})
    everyone = text("all", TEXTS)
    who_log = st.selectbox(text("who", TEXTS), [everyone, *people])
    if who_log != everyone:
        entries = [e for e in entries if e.get("user") == who_log]
    if entries:
        table = pd.DataFrame(entries)[["time", "user", "action", "detail"]]
        table.columns = text("log_cols", TEXTS).split("|")
        st.dataframe(table, hide_index=True, width="stretch")
        st.download_button(text("download", TEXTS), table.to_csv(index=False).encode("utf-8-sig"),
                           file_name="nhat_ky.csv", mime="text/csv", icon=":material/download:", on_click="ignore")
    else:
        st.info(text("no_log", TEXTS), icon=":material/history:")
