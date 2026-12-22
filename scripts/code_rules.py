"""Luật soát code bằng cách đọc cấu trúc code (AST) — scripts/check.py gọi cho app.py, config/, src/.
Bắt những quy tắc trong AGENTS.md mà AI hay quên. Mỗi kết quả: (mức "error" | "warning", số dòng, lời nhắn).

Thêm luật mới: viết thêm 1 nhánh trong check_tree(), giữ lời nhắn ngắn + cách sửa.
"""
import ast

HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options", "request"}
SHOW_FUNCS = {"error", "warning", "info", "success", "toast", "write", "markdown", "caption", "text"}
PAGE_HEADER_FILE = "src/utils/ui.py"


def _root_name(node: ast.AST) -> str:
    """st.sidebar.title -> "st"; requests.get -> "requests"."""
    while isinstance(node, ast.Attribute):
        node = node.value
    return node.id if isinstance(node, ast.Name) else ""


def _method(call: ast.Call) -> str:
    return call.func.attr if isinstance(call.func, ast.Attribute) else ""


def _has_kw(call: ast.Call, name: str) -> bool:
    return any(k.arg == name or k.arg is None for k in call.keywords)  # k.arg None = **kwargs -> cho qua


def _only_value_error(handler: ast.ExceptHandler) -> bool:
    kind = handler.type
    names = kind.elts if isinstance(kind, ast.Tuple) else [kind]
    return all(isinstance(n, ast.Name) and n.id == "ValueError" for n in names)


def _uses_raw_error(call: ast.Call, err: str) -> bool:
    """True khi biến lỗi được dùng nguyên (str(e), f"{e}"), không tính e.strerror / e.response.status_code."""
    inside_attr = set()
    nodes = [*call.args, *(k.value for k in call.keywords)]
    for arg in nodes:
        for node in ast.walk(arg):
            if isinstance(node, ast.Attribute):
                inside_attr.add(id(node.value))
    return any(isinstance(node, ast.Name) and node.id == err and id(node) not in inside_attr
               for arg in nodes for node in ast.walk(arg))


def check_tree(tree: ast.AST, rel_path: str) -> list[tuple[str, int, str]]:
    found: list[tuple[str, int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            method, root = _method(node), _root_name(node.func)
            if root == "requests" and method in HTTP_METHODS and not _has_kw(node, "timeout"):
                found.append(("error", node.lineno,
                              f"requests.{method}() không có timeout — thêm timeout=30 để tool không treo mãi"))
            if method == "file_uploader" and len(node.args) < 2 and not _has_kw(node, "type"):
                found.append(("error", node.lineno,
                              "file_uploader không giới hạn type=[...] — ghi rõ đuôi file cho phép, vd type=[\"xlsx\", \"csv\"]"))
            if root == "st" and method == "title" and rel_path != PAGE_HEADER_FILE:
                found.append(("warning", node.lineno, "gọi st.title() trực tiếp — dùng page_header() trong src/utils/ui.py"))
            if root == "st" and method == "exception":
                found.append(("warning", node.lineno,
                              "st.exception() hiện cả thông tin lỗi kỹ thuật cho người dùng — dùng st.error(\"lời dễ hiểu\")"))
        elif isinstance(node, ast.ExceptHandler) and node.name and not (node.type and _only_value_error(node)):
            for inner in ast.walk(node):
                if (isinstance(inner, ast.Call) and _root_name(inner.func) == "st"
                        and _method(inner) in SHOW_FUNCS and _uses_raw_error(inner, node.name)):
                    found.append(("warning", inner.lineno,
                                  f"hiện nguyên văn lỗi gốc ({node.name}) cho người dùng — trong service bọc lại: "
                                  "raise ValueError(\"lời dễ hiểu\") from exc, màn hình chỉ bắt ValueError"))
    return sorted(found, key=lambda item: item[1])
