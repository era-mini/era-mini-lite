#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SK005 Surgeon Editor — Overwrite Detector & Exact Match Validator
Tác giả  : ERA Mini (skill surgeon-editor)
Bảo vệ   : luật sửa đúng chỗ — Exact Edit (Surgeon Mode)
Mục đích :
  - Tính tỉ lệ xâm lấn: (end - start + 1) / total_lines
    > scope_warn_pct  → cảnh báo (exit 1)
    > scope_block_pct → từ chối (exit 2)
  - Xác minh TargetContent có tồn tại chính xác trong file gốc không.
  - Kiểm tra ReplacementContent không phình quá replacement_max_ratio lần TargetContent.
Ngưỡng đọc từ resources/SK005_edit_checklist.json (khóa "thresholds"); checklist
hỏng/thiếu khóa → exit 3 (fail-closed). Mã thoát: 0 an toàn · 1 cảnh báo · 2 từ chối · 3 đầu vào sai.
"""

import sys
import os
import json
import argparse
from pathlib import Path
from typing import Optional


# Sổ thông báo riêng (chữ hiển thị để ngoài code) và checklist chứa ngưỡng (không viết cứng vào logic)
CONFIG_PATH_SK005_MESSAGES = Path(__file__).resolve().parent.parent / "config" / "sk005_log_registry.json"
CONFIG_PATH_SK005_CHECKLIST = Path(__file__).resolve().parent.parent / "resources" / "SK005_edit_checklist.json"
CONFIG_STR_LANG = "vi"
CONFIG_TUPLE_THRESHOLD_KEYS = ("scope_warn_pct", "scope_block_pct", "replacement_max_ratio", "scope_max_lines")
CONFIG_INT_EXIT_SAFE = 0
CONFIG_INT_EXIT_WARN = 1
CONFIG_INT_EXIT_REJECT = 2
CONFIG_INT_EXIT_BAD_INPUT = 3
CONFIG_INT_PERCENT_BASE = 100
CONFIG_SET_TARGET_INPUT_ERRORS = {"ERR_TARGET_REQUIRED", "ERR_TARGET_EMPTY"}
CONFIG_SET_REJECT_TYPES = {"ERR_TARGET_MISMATCH", "ERR_SURGEON_VIOLATED"}
CONFIG_DICT_VERDICT_MSG = {CONFIG_INT_EXIT_SAFE: "report.verdict_safe", CONFIG_INT_EXIT_WARN: "report.verdict_warn",
                           CONFIG_INT_EXIT_REJECT: "report.verdict_reject"}
CONFIG_STR_RULE = "─" * 68


def _func_load_messages(sys_path_registry: Path) -> dict:
    """Nạp sổ thông báo; lỗi đọc/parse -> dict rỗng (khi đó in chính ID)."""
    try:
        with open(sys_path_registry, encoding="utf-8") as f_in:
            sys_dict_raw = json.load(f_in)
    except (OSError, ValueError):
        return {}
    sys_dict_messages = sys_dict_raw.get("messages", {}) if isinstance(sys_dict_raw, dict) else {}
    return sys_dict_messages if isinstance(sys_dict_messages, dict) else {}


CONFIG_DICT_SK005_MESSAGES = _func_load_messages(CONFIG_PATH_SK005_MESSAGES)


def _func_msg(sys_str_msg_id: str, **params) -> str:
    """Tra thông báo theo ID và ngôn ngữ; mẫu thiếu hoặc format lỗi -> trả chính ID."""
    sys_dict_entry = CONFIG_DICT_SK005_MESSAGES.get(sys_str_msg_id, {})
    sys_str_template = sys_dict_entry.get(CONFIG_STR_LANG, "") if isinstance(sys_dict_entry, dict) else ""
    if not isinstance(sys_str_template, str) or not sys_str_template:
        return sys_str_msg_id
    try:
        return sys_str_template.format(**params)
    except (KeyError, IndexError, ValueError):
        return sys_str_msg_id


def _func_is_positive_number(sys_any_value) -> bool:
    """Số dương kiểu int/float (loại bool)."""
    return isinstance(sys_any_value, (int, float)) and not isinstance(sys_any_value, bool) and sys_any_value > 0


def _func_load_thresholds(sys_path_checklist: Path) -> tuple[Optional[dict], str]:
    """Đọc và xác thực 'thresholds' từ checklist; sai -> (None, 'ERR_CONFIG_INVALID')."""
    try:
        with open(sys_path_checklist, encoding="utf-8-sig") as f_in:
            sys_dict_raw = json.load(f_in)
    except (OSError, ValueError):
        return None, "ERR_CONFIG_INVALID"
    sys_dict_thr = sys_dict_raw.get("thresholds") if isinstance(sys_dict_raw, dict) else None
    if not isinstance(sys_dict_thr, dict):
        return None, "ERR_CONFIG_INVALID"
    if not all(_func_is_positive_number(sys_dict_thr.get(k)) for k in CONFIG_TUPLE_THRESHOLD_KEYS):
        return None, "ERR_CONFIG_INVALID"
    if not sys_dict_thr["scope_warn_pct"] < sys_dict_thr["scope_block_pct"] <= CONFIG_INT_PERCENT_BASE:
        return None, "ERR_CONFIG_INVALID"
    return {k: sys_dict_thr[k] for k in CONFIG_TUPLE_THRESHOLD_KEYS}, ""


def _func_read_lines(sys_str_path: str) -> tuple[Optional[list[str]], str]:
    """Đọc file strict UTF-8 (bỏ BOM, giữ CRLF); trả (dòng, '') hoặc (None, mã lỗi)."""
    if not os.path.isfile(sys_str_path):
        return None, "ERR_FILE_NOT_FOUND"
    try:
        with open(sys_str_path, "r", encoding="utf-8-sig", newline="") as f_in:
            return f_in.readlines(), ""
    except (OSError, UnicodeDecodeError):
        return None, "ERR_FILE_UNREADABLE"


def _func_setup_stdout() -> None:
    """Ép stdout UTF-8 để console cp1252 không sập khi in tiếng Việt/emoji."""
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except (AttributeError, ValueError, OSError):
        # Console/luồng không hỗ trợ reconfigure -> giữ nguyên mã hóa hiện tại
        return


def _func_normalize_block(sys_str_text: str) -> str:
    """Chuẩn hóa CRLF -> LF và bỏ đúng 1 '\\n' cuối (nếu có)."""
    sys_str_lf = sys_str_text.replace("\r\n", "\n")
    return sys_str_lf[:-1] if sys_str_lf.endswith("\n") else sys_str_lf


def _func_make_finding(sys_str_msg_id: str, **params) -> dict:
    """Tạo 1 phát hiện {type, msg}; type là chính ID, msg tra từ sổ thông báo."""
    return {"type": sys_str_msg_id, "msg": _func_msg(sys_str_msg_id, **params)}


def _func_count_block(lines: list[str], sys_str_target: str) -> int:
    """Đếm số vị trí i mà khối n dòng lines[i:i+n] (đã chuẩn hóa) bằng đúng target."""
    sys_int_n = len(sys_str_target.split("\n"))
    return sum(1 for sys_int_i in range(len(lines) - sys_int_n + 1)
               if _func_normalize_block("".join(lines[sys_int_i:sys_int_i + sys_int_n])) == sys_str_target)


def _func_check_target(lines: list[str], start: int, end: int, target: Optional[str]) -> list[dict]:
    """CHK_MATCH: so nguyên văn vùng [start, end] với target, đếm số lần target xuất hiện."""
    if target is None:
        return [_func_make_finding("ERR_TARGET_REQUIRED")]
    if not target.strip():
        return [_func_make_finding("ERR_TARGET_EMPTY")]
    sys_str_target = _func_normalize_block(target)
    sys_str_actual = _func_normalize_block("".join(lines[start - 1:end]))
    if sys_str_actual != sys_str_target:
        return [_func_make_finding("ERR_TARGET_MISMATCH", start=start, end=end)]
    sys_list_findings = [_func_make_finding("INFO_TARGET_MATCH", start=start, end=end)]
    sys_int_count = _func_count_block(lines, sys_str_target)
    if sys_int_count > 1:
        sys_list_findings.append(_func_make_finding("WARN_TARGET_NOT_UNIQUE", count=sys_int_count))
    return sys_list_findings


def _func_check_scope(start: int, end: int, total: int, thresholds: dict) -> tuple[list[dict], Optional[dict]]:
    """CHK_SCOPE + tỉ lệ xâm lấn; range sai (kể cả file rỗng) -> ([ERR_INVALID_RANGE], None)."""
    if total < 1 or start < 1 or end > total or start > end:
        return [_func_make_finding("ERR_INVALID_RANGE", start=start, end=end, total=total)], None
    sys_int_lines = end - start + 1
    sys_float_pct = sys_int_lines * CONFIG_INT_PERCENT_BASE / total
    sys_dict_stats = {"total": total, "start": start, "end": end, "lines": sys_int_lines,
                      "pct": sys_float_pct, "kept": total - sys_int_lines}
    sys_list_findings = []
    if sys_int_lines > thresholds["scope_max_lines"]:
        sys_list_findings.append(_func_make_finding(
            "WARN_SCOPE_OVER_LIMIT", lines=sys_int_lines, limit=thresholds["scope_max_lines"]))
    # So sánh bằng số nguyên chéo để đúng ngưỡng (60%, 90%) không bị sai số dấu phẩy động
    if sys_int_lines * CONFIG_INT_PERCENT_BASE > thresholds["scope_block_pct"] * total:
        sys_list_findings.append(_func_make_finding(
            "ERR_SURGEON_VIOLATED", pct=sys_float_pct, block=thresholds["scope_block_pct"]))
    elif sys_int_lines * CONFIG_INT_PERCENT_BASE > thresholds["scope_warn_pct"] * total:
        sys_list_findings.append(_func_make_finding(
            "WARN_OVER_EDIT_RATIO", pct=sys_float_pct, warn=thresholds["scope_warn_pct"]))
    return sys_list_findings, sys_dict_stats


def _func_check_replacement(target: str, replacement: Optional[str], max_ratio: float) -> list[dict]:
    """Replacement phình quá max_ratio lần Target -> BLOAT; không có replacement -> INFO bỏ qua."""
    if replacement is None:
        return [_func_make_finding("INFO_REPLACEMENT_SKIPPED")]
    sys_int_target = len(_func_normalize_block(target).split("\n"))
    sys_int_rep = len(_func_normalize_block(replacement).split("\n"))
    sys_float_ratio = sys_int_rep / sys_int_target
    if sys_float_ratio <= max_ratio:
        return []
    return [_func_make_finding("WARN_REPLACEMENT_BLOAT", rep_lines=sys_int_rep, target_lines=sys_int_target,
                               ratio=sys_float_ratio, max=max_ratio)]


def _func_decide_exit(findings: list[dict]) -> int:
    """Phán quyết: có lỗi từ chối -> 2; có WARN_* -> 1; còn lại -> 0."""
    sys_set_types = {f["type"] for f in findings}
    if sys_set_types & CONFIG_SET_REJECT_TYPES:
        return CONFIG_INT_EXIT_REJECT
    if any(sys_str_type.startswith("WARN_") for sys_str_type in sys_set_types):
        return CONFIG_INT_EXIT_WARN
    return CONFIG_INT_EXIT_SAFE


def _func_make_result(sys_int_exit: int, findings: list[dict], stats: Optional[dict] = None) -> dict:
    """Đóng gói kết quả phân tích."""
    return {"exit": sys_int_exit, "findings": findings, "stats": stats}


def sys_func_analyze_edit(file_path: str, start: int, end: int,
                          target: Optional[str] = None, replacement: Optional[str] = None) -> dict:
    """Phân tích ca mổ theo thứ tự ngưỡng -> file -> range -> target -> phán quyết; trả {exit, findings, stats}."""
    sys_dict_thr, sys_str_err = _func_load_thresholds(CONFIG_PATH_SK005_CHECKLIST)
    if sys_dict_thr is None:
        return _func_make_result(CONFIG_INT_EXIT_BAD_INPUT,
                                 [_func_make_finding(sys_str_err, path=CONFIG_PATH_SK005_CHECKLIST)])
    sys_list_lines, sys_str_err = _func_read_lines(file_path)
    if sys_list_lines is None:
        return _func_make_result(CONFIG_INT_EXIT_BAD_INPUT, [_func_make_finding(sys_str_err, path=file_path)])
    sys_list_scope, sys_dict_stats = _func_check_scope(start, end, len(sys_list_lines), sys_dict_thr)
    if sys_dict_stats is None:
        return _func_make_result(CONFIG_INT_EXIT_BAD_INPUT, sys_list_scope)
    sys_list_target = _func_check_target(sys_list_lines, start, end, target)
    if {f["type"] for f in sys_list_target} & CONFIG_SET_TARGET_INPUT_ERRORS:
        return _func_make_result(CONFIG_INT_EXIT_BAD_INPUT, sys_list_target, sys_dict_stats)
    sys_list_findings = sys_list_target + sys_list_scope + _func_check_replacement(
        target, replacement, sys_dict_thr["replacement_max_ratio"])
    return _func_make_result(_func_decide_exit(sys_list_findings), sys_list_findings, sys_dict_stats)


def sys_func_run_scan(file_path: str, start: int, end: int,
                      target: Optional[str] = None, replacement: Optional[str] = None) -> int:
    """In báo cáo qua sổ thông báo và trả mã thoát 0/1/2/3 (mã 3 không in phán quyết)."""
    sys_dict_result = sys_func_analyze_edit(file_path, start, end, target, replacement)
    sys_dict_stats = sys_dict_result["stats"] or {}
    print()
    print(_func_msg("report.title", path=file_path))
    print(CONFIG_STR_RULE)
    if sys_dict_stats:
        print(_func_msg("report.total_lines", total=sys_dict_stats["total"]))
        print(_func_msg("report.scope", **sys_dict_stats))
    for sys_dict_finding in sys_dict_result["findings"]:
        print(f"   {sys_dict_finding['msg']}")
    print(CONFIG_STR_RULE)
    sys_str_verdict = CONFIG_DICT_VERDICT_MSG.get(sys_dict_result["exit"], "")
    if sys_str_verdict:
        print(_func_msg(sys_str_verdict, **sys_dict_stats))
    return sys_dict_result["exit"]


class _SurgeonArgumentParser(argparse.ArgumentParser):
    """Parser trả mã 3 (đầu vào sai) thay cho mã 2 mặc định của argparse."""

    def error(self, message: str) -> None:
        """In usage + thông báo ra stderr rồi thoát mã 3."""
        self.print_usage(sys.stderr)
        sys.stderr.write(f"{self.prog}: {message}\n")
        sys.exit(CONFIG_INT_EXIT_BAD_INPUT)


def _func_build_parser() -> argparse.ArgumentParser:
    """Dựng CLI; cặp -t/--target-file và -r/--replacement-file loại trừ nhau."""
    sys_obj_parser = _SurgeonArgumentParser(description=_func_msg("cli.description"))
    sys_obj_parser.add_argument("--file", "-f", required=True, help=_func_msg("cli.help_file"))
    sys_obj_parser.add_argument("--start", "-s", required=True, type=int, help=_func_msg("cli.help_start"))
    sys_obj_parser.add_argument("--end", "-e", required=True, type=int, help=_func_msg("cli.help_end"))
    sys_obj_target = sys_obj_parser.add_mutually_exclusive_group()
    sys_obj_target.add_argument("--target", "-t", help=_func_msg("cli.help_target"))
    sys_obj_target.add_argument("--target-file", help=_func_msg("cli.help_target_file"))
    sys_obj_rep = sys_obj_parser.add_mutually_exclusive_group()
    sys_obj_rep.add_argument("--replacement", "-r", help=_func_msg("cli.help_replacement"))
    sys_obj_rep.add_argument("--replacement-file", help=_func_msg("cli.help_replacement_file"))
    return sys_obj_parser


def _func_resolve_text(sys_str_inline: Optional[str], sys_str_path: Optional[str]) -> tuple[Optional[str], str]:
    """Lấy nội dung từ tham số trực tiếp hoặc từ file UTF-8; file lỗi -> (None, mã lỗi)."""
    if sys_str_path is None:
        return sys_str_inline, ""
    sys_list_lines, sys_str_err = _func_read_lines(sys_str_path)
    if sys_list_lines is None:
        return None, sys_str_err
    return "".join(sys_list_lines), ""


def main() -> None:
    _func_setup_stdout()
    sys_obj_args = _func_build_parser().parse_args()
    sys_list_texts = []
    for sys_str_inline, sys_str_path in ((sys_obj_args.target, sys_obj_args.target_file),
                                         (sys_obj_args.replacement, sys_obj_args.replacement_file)):
        sys_str_text, sys_str_err = _func_resolve_text(sys_str_inline, sys_str_path)
        if sys_str_err:
            print(_func_msg(sys_str_err, path=sys_str_path))
            sys.exit(CONFIG_INT_EXIT_BAD_INPUT)
        sys_list_texts.append(sys_str_text)
    sys.exit(sys_func_run_scan(sys_obj_args.file, sys_obj_args.start, sys_obj_args.end, *sys_list_texts))


if __name__ == "__main__":
    main()
