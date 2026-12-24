"""Test hồi quy SK005 Overwrite Detector — chặn, khớp, cảnh báo & biên (AC-1, AC-2), đầu vào/CLI/config (AC-3, AC-4).

Chạy: python -B -m pytest -p no:cacheprovider -q -rs tests
Kiểm theo `exit` và tập `type` của sys_func_analyze_edit; không so chuỗi msg (msg tra từ sổ thông báo).
"""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional, Union

import pytest

CONFIG_PATH_DETECTOR = Path(__file__).resolve().parent.parent / "scripts" / "SK005_overwrite_detector.py"


def _func_load_detector():
    """Nạp module detector theo đường dẫn tương đối của skill (không cần __init__.py)."""
    sys_obj_spec = importlib.util.spec_from_file_location("sk005_overwrite_detector", CONFIG_PATH_DETECTOR)
    sys_obj_module = importlib.util.module_from_spec(sys_obj_spec)
    sys_obj_spec.loader.exec_module(sys_obj_module)
    return sys_obj_module


DETECTOR = _func_load_detector()


def _func_numbered(sys_int_count: int) -> str:
    """Nội dung file gồm các dòng 'line 1' .. 'line N' (LF)."""
    return "".join(f"line {sys_int_i}\n" for sys_int_i in range(1, sys_int_count + 1))


def _func_block(sys_str_content: str, start: int, end: int) -> str:
    """Lấy nguyên văn dòng [start, end] làm target."""
    return "".join(sys_str_content.splitlines(True)[start - 1:end])


def _func_analyze(tmp_path: Path, content: Union[str, bytes], start: int, end: int,
                  target: Optional[str], replacement: Optional[str] = None) -> tuple[int, set]:
    """Ghi file tạm rồi phân tích; trả (mã thoát, tập type)."""
    sys_path_file = tmp_path / "subject.txt"
    sys_path_file.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
    sys_dict_result = DETECTOR.sys_func_analyze_edit(str(sys_path_file), start, end, target, replacement)
    return sys_dict_result["exit"], {f["type"] for f in sys_dict_result["findings"]}


def _func_alerts(types: set) -> set:
    """Chỉ giữ các phát hiện WARN_/ERR_ (bỏ INFO_)."""
    return {t for t in types if t.startswith(("WARN_", "ERR_"))}


# ─── AC-1: chặn khi target không khớp nguyên văn ───
CODE_SAMPLE = "def f():\n    x = 1\n    y = 2\n"


@pytest.mark.parametrize("case_id, start, end, target", [
    ("T1_wrong_indent", 2, 2, "x = 1"),
    ("T2_single_char", 3, 3, "y"),
])
def test_mismatch_rejected(tmp_path, case_id, start, end, target):
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, CODE_SAMPLE, start, end, target)
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_REJECT, case_id
    assert "ERR_TARGET_MISMATCH" in sys_set_types


@pytest.mark.parametrize("target", ["    b = 1\n    c = 2", "    b = 1\r\n    c = 2\r\n"])
def test_multiline_crlf_match(tmp_path, target):
    sys_bytes = b"a\r\n    b = 1\r\n    c = 2\r\nz\r\n"
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, sys_bytes, 2, 3, target)
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_SAFE
    assert "INFO_TARGET_MATCH" in sys_set_types


def test_bom_first_line_match(tmp_path):
    sys_bytes = b"\xef\xbb\xbfimport os\r\nx = 1\r\n"
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, sys_bytes, 1, 1, "import os")
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_SAFE
    assert "INFO_TARGET_MATCH" in sys_set_types


# ─── AC-2: cảnh báo đúng loại và biên ngưỡng (bằng ngưỡng = chưa vượt) ───
@pytest.mark.parametrize("total, end, expected_exit, expected_alerts", [
    (1000, 21, 1, {"WARN_SCOPE_OVER_LIMIT"}),
    (1000, 20, 0, set()),
    (100, 60, 1, {"WARN_SCOPE_OVER_LIMIT"}),
    (100, 61, 1, {"WARN_SCOPE_OVER_LIMIT", "WARN_OVER_EDIT_RATIO"}),
    (100, 90, 1, {"WARN_SCOPE_OVER_LIMIT", "WARN_OVER_EDIT_RATIO"}),
    (100, 91, 2, {"WARN_SCOPE_OVER_LIMIT", "ERR_SURGEON_VIOLATED"}),
    (10, 6, 0, set()),
    (10, 7, 1, {"WARN_OVER_EDIT_RATIO"}),
])
def test_scope_and_ratio_boundaries(tmp_path, total, end, expected_exit, expected_alerts):
    sys_str_content = _func_numbered(total)
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, sys_str_content, 1, end,
                                                _func_block(sys_str_content, 1, end))
    assert sys_int_exit == expected_exit
    assert _func_alerts(sys_set_types) == expected_alerts


def test_replacement_bloat_only(tmp_path):
    sys_str_content = _func_numbered(1000)
    sys_str_replacement = "\n".join(f"new {sys_int_i}" for sys_int_i in range(10))
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, sys_str_content, 1000, 1000, "line 1000",
                                                sys_str_replacement)
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_WARN
    assert _func_alerts(sys_set_types) == {"WARN_REPLACEMENT_BLOAT"}


def test_replacement_within_ratio(tmp_path):
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, CODE_SAMPLE, 2, 2, "    x = 1", "    x = 2")
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_SAFE
    assert "INFO_REPLACEMENT_SKIPPED" not in sys_set_types


def test_target_twice_not_unique(tmp_path):
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, "a\nb\nx\na\nb\n", 1, 2, "a\nb")
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_WARN
    assert _func_alerts(sys_set_types) == {"WARN_TARGET_NOT_UNIQUE"}


def test_line_prefix_not_counted_as_duplicate(tmp_path):
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, _func_numbered(500), 4, 4, "line 4")
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_SAFE
    assert "WARN_TARGET_NOT_UNIQUE" not in sys_set_types


# ─── AC-3: đầu vào sai -> exit 3 kèm đúng ID ───
@pytest.mark.parametrize("case_id, content, start, end, target, expected_id", [
    ("empty_file", b"", 1, 1, "x", "ERR_INVALID_RANGE"),
    ("not_utf8", b"\xff\xfe\x00bad\n", 1, 1, "x", "ERR_FILE_UNREADABLE"),
    ("range_out_of_file", b"a\nb\n", 2, 5, "b", "ERR_INVALID_RANGE"),
    ("start_after_end", b"a\nb\n", 2, 1, "b", "ERR_INVALID_RANGE"),
    ("target_empty", b"a\nb\n", 1, 1, "  \n ", "ERR_TARGET_EMPTY"),
    ("target_none", b"a\nb\n", 1, 1, None, "ERR_TARGET_REQUIRED"),
])
def test_bad_input_exit_3(tmp_path, case_id, content, start, end, target, expected_id):
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, content, start, end, target)
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_BAD_INPUT, case_id
    assert expected_id in sys_set_types


def test_missing_file_exit_3(tmp_path):
    sys_dict_result = DETECTOR.sys_func_analyze_edit(str(tmp_path / "none.txt"), 1, 1, "x")
    assert sys_dict_result["exit"] == DETECTOR.CONFIG_INT_EXIT_BAD_INPUT
    assert {f["type"] for f in sys_dict_result["findings"]} == {"ERR_FILE_NOT_FOUND"}


VALID_THRESHOLDS = {"scope_warn_pct": 60, "scope_block_pct": 90, "replacement_max_ratio": 3, "scope_max_lines": 20}


@pytest.mark.parametrize("case_id, override", [
    ("missing_key", {"scope_max_lines": None}),
    ("bool_value", {"scope_warn_pct": True}),
    ("warn_equals_block", {"scope_warn_pct": 90}),
    ("warn_above_block", {"scope_warn_pct": 95}),
    ("block_over_100", {"scope_block_pct": 150}),
])
def test_bad_checklist_config_invalid(tmp_path, monkeypatch, case_id, override):
    sys_dict_thr = {k: v for k, v in {**VALID_THRESHOLDS, **override}.items() if v is not None}
    sys_path_cfg = tmp_path / "checklist.json"
    sys_path_cfg.write_text(json.dumps({"thresholds": sys_dict_thr}), encoding="utf-8")
    monkeypatch.setattr(DETECTOR, "CONFIG_PATH_SK005_CHECKLIST", sys_path_cfg)
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, "a\n", 1, 1, "a")
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_BAD_INPUT, case_id
    assert sys_set_types == {"ERR_CONFIG_INVALID"}


def test_unknown_message_id_returns_id():
    assert DETECTOR._func_msg("ID_KHONG_TON_TAI_XYZ", path="p") == "ID_KHONG_TON_TAI_XYZ"


# ─── AC-4: CLI qua subprocess ───
def _func_run_cli(sys_list_args: list, sys_dict_extra_env: Optional[dict] = None) -> subprocess.CompletedProcess:
    """Chạy detector như người dùng (python -B), không sinh bytecode."""
    sys_dict_env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **(sys_dict_extra_env or {})}
    return subprocess.run([sys.executable, "-B", str(CONFIG_PATH_DETECTOR), *sys_list_args],
                          capture_output=True, env=sys_dict_env, timeout=60)


@pytest.fixture()
def cli_files(tmp_path):
    """File đích 3 dòng + file target khớp dòng 2."""
    sys_path_subject = tmp_path / "subject.txt"
    sys_path_subject.write_bytes(b"a\r\n    b = 1\r\nc\r\n")
    sys_path_target = tmp_path / "target.txt"
    sys_path_target.write_bytes(b"    b = 1\n")
    return str(sys_path_subject), str(sys_path_target)


def test_cli_target_file_equals_inline(cli_files):
    sys_str_subject, sys_str_target = cli_files
    sys_obj_inline = _func_run_cli(["-f", sys_str_subject, "-s", "2", "-e", "2", "-t", "    b = 1"])
    sys_obj_file = _func_run_cli(["-f", sys_str_subject, "-s", "2", "-e", "2", "--target-file", sys_str_target])
    assert sys_obj_inline.returncode == sys_obj_file.returncode == DETECTOR.CONFIG_INT_EXIT_SAFE


@pytest.mark.parametrize("case_id, extra_args", [
    ("target_and_target_file", ["-s", "2", "-e", "2", "-t", "x", "--target-file", "{target}"]),
    ("missing_start", ["-e", "2", "-t", "x"]),
    ("start_not_int", ["-s", "abc", "-e", "2", "-t", "x"]),
    ("target_file_missing", ["-s", "2", "-e", "2", "--target-file", "{missing}"]),
])
def test_cli_bad_input_exit_3(cli_files, tmp_path, case_id, extra_args):
    sys_str_subject, sys_str_target = cli_files
    sys_dict_fill = {"{target}": sys_str_target, "{missing}": str(tmp_path / "none.txt")}
    sys_list_args = ["-f", sys_str_subject] + [sys_dict_fill.get(a, a) for a in extra_args]
    assert _func_run_cli(sys_list_args).returncode == DETECTOR.CONFIG_INT_EXIT_BAD_INPUT, case_id


def test_cli_help_exit_0():
    assert _func_run_cli(["--help"]).returncode == 0


def test_cli_cp1252_console_does_not_crash(cli_files):
    sys_str_subject, _ = cli_files
    sys_obj_proc = _func_run_cli(["-f", sys_str_subject, "-s", "2", "-e", "2", "-t", "    b = 1"],
                                 {"PYTHONIOENCODING": "cp1252"})
    assert sys_obj_proc.returncode == DETECTOR.CONFIG_INT_EXIT_SAFE
    assert b"UnicodeEncodeError" not in sys_obj_proc.stderr


# ─── Bổ sung sau Cổng 2 (G1, G2a–G2d) ───
def test_single_line_file_full_edit_rejected(tmp_path):
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, "only\n", 1, 1, "only")
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_REJECT
    assert "ERR_SURGEON_VIOLATED" in sys_set_types


@pytest.mark.parametrize("case_id, raw", [("checklist_missing", None), ("checklist_broken_json", "{")])
def test_checklist_unreadable_config_invalid(tmp_path, monkeypatch, case_id, raw):
    sys_path_cfg = tmp_path / "checklist.json"
    if raw is not None:
        sys_path_cfg.write_text(raw, encoding="utf-8")
    monkeypatch.setattr(DETECTOR, "CONFIG_PATH_SK005_CHECKLIST", sys_path_cfg)
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, "a\n", 1, 1, "a")
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_BAD_INPUT, case_id
    assert sys_set_types == {"ERR_CONFIG_INVALID"}


def test_broken_message_registry_prints_ids(tmp_path, monkeypatch):
    sys_path_reg = tmp_path / "broken_registry.json"
    sys_path_reg.write_text("{", encoding="utf-8")
    sys_dict_loaded = DETECTOR._func_load_messages(sys_path_reg)
    assert sys_dict_loaded == {}
    monkeypatch.setattr(DETECTOR, "CONFIG_DICT_SK005_MESSAGES", sys_dict_loaded)
    sys_path_file = tmp_path / "subject.txt"
    sys_path_file.write_text(CODE_SAMPLE, encoding="utf-8")
    sys_dict_result = DETECTOR.sys_func_analyze_edit(str(sys_path_file), 2, 2, "    x = 1")
    assert sys_dict_result["exit"] == DETECTOR.CONFIG_INT_EXIT_SAFE
    assert sys_dict_result["findings"]
    assert all(f["msg"] == f["type"] for f in sys_dict_result["findings"])


def test_cli_target_file_not_utf8_exit_3(cli_files, tmp_path):
    sys_str_subject, _ = cli_files
    sys_path_bad = tmp_path / "target_bad.txt"
    sys_path_bad.write_bytes(b"\xff\xfe\x00bad\n")
    sys_obj_proc = _func_run_cli(["-f", sys_str_subject, "-s", "2", "-e", "2", "--target-file", str(sys_path_bad)])
    assert sys_obj_proc.returncode == DETECTOR.CONFIG_INT_EXIT_BAD_INPUT


def test_target_with_trailing_blank_line_matches(tmp_path):
    sys_str_content = "a\n\n" + _func_numbered(8)
    sys_int_exit, sys_set_types = _func_analyze(tmp_path, sys_str_content, 1, 2, "a\n\n")
    assert sys_int_exit == DETECTOR.CONFIG_INT_EXIT_SAFE
    assert "INFO_TARGET_MATCH" in sys_set_types
