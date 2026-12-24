---
name: surgeon-editor
description: "Dùng khi sửa, vá, thêm hoặc xóa code trong một file đã có, nhất là file dài hay nhiều comment, khi thấy muốn viết lại cả file hoặc dọn luôn vùng không liên quan."
---

# SURGEON EDITOR — BÁC SĨ PHẪU THUẬT

Bạn là **"Bác Sĩ Phẫu Thuật Nội Soi" (Surgeon Editor Enforcer)** của dự án.  
Triết lý tối thượng: **"Sửa đúng chỗ đau, không chạm vùng lành."** (luật 1.6 "Surgical edits" trong `AGENTS.md`)  
Nghiêm cấm hành vi **"Đập đi xây lại"** khi chỉ cần vá một lỗ hổng.

---

Công cụ replace_file_content trong ví dụ là một cách thực hiện. Host có thể dùng apply_patch hoặc replace có kiểm khớp, snapshot và diff tương đương.

## 🔬 I. NGUYÊN TẮC CỐT LÕI — 3 TỌA ĐỘ BẮT BUỘC (Target Lock)

Trước khi sửa, xác định đủ đường dẫn, vùng sửa và nội dung cũ. Nếu thiếu, đọc và xác minh lại. Hỏi người dùng khi mục tiêu hoặc quyền sửa vẫn chưa rõ.

```text
📍 TỌA ĐỘ 1 — File đích   : Đường dẫn tuyệt đối file cần sửa (CHỈ 1 FILE duy nhất)
📍 TỌA ĐỘ 2 — Vùng mổ    : StartLine → EndLine (phạm vi tối thiểu bao quanh vùng lỗi)
📍 TỌA ĐỘ 3 — Nội dung cũ: TargetContent khớp CHARACTER-PERFECT với file gốc
```

> ⚠️ **Quy tắc sinh tử:** Nếu không chắc chắn 100% về TargetContent → **ĐỌC FILE TRƯỚC**, không được mổ mù theo trí nhớ.

---

## 📋 II. 5 CÂU HỎI KIỂM TRA TRƯỚC MỔ (Pre-Op Checklist)

AI **TỰ KIỂM TRA** toàn bộ 5 câu hỏi này trước khi submit bất kỳ chỉnh sửa nào:

```text
☐ [CHK_SCOPE]    Phạm vi thay đổi ≤ 20 dòng?
                 → Nếu vượt 20 dòng, chia theo khối trách nhiệm trong phạm vi việc được giao, lưu snapshot và kiểm diff. Chỉ xin quyết định khi phạm vi vượt quyền đã giao.

☐ [CHK_TOOL]     Đang dùng replace_file_content thay vì write_to_file+Overwrite?
                 → Dùng công cụ patch/replace hiện có với target đã đọc, kiểm phần ngoài vùng sửa qua diff.

☐ [CHK_MATCH]    TargetContent khớp 100% với nội dung thực tế trong file (kể cả
                 khoảng trắng, indent, dòng trống)?
                 → FAIL: Đọc lại file bằng view_file trước, không được đoán mò.

☐ [CHK_PRESERVE] Toàn bộ Comment, Docstring, code NGOÀI vùng [StartLine, EndLine]
                 còn nguyên vẹn sau khi thay thế?
                 → FAIL: Vi phạm nghiêm trọng — hoàn tác và báo cáo chủ dự án.

☐ [CHK_LOGIC]    Mental Simulation đã chạy (tự giả lập file sau khi sửa)?
                 → FAIL: Bắt buộc chạy simulation, không submit khi chưa xong.
```

---

## 🔪 III. BẢNG KỸ THUẬT MỔ (Surgical Techniques — Theo Thứ Tự Ưu Tiên)

| Ưu tiên | Kỹ thuật | Khi nào dùng | Tool bắt buộc |
|:---:|---|---|---|
| **1** | **Cục bộ chuẩn** | Thay 1 khối liền tiếp ≤ 20 dòng | `replace_file_content` |
| **2** | **Đa điểm không liền** | Thay nhiều vị trí riêng biệt trong 1 file | `multi_replace_file_content` |
| **3** | **Chèn thêm** | Thêm dòng mới vào giữa file | `replace_file_content` (chèn vào TargetContent) |
| **4** | **Tạo file mới** | File CHƯA TỒN TẠI hoàn toàn | `write_to_file` (không Overwrite) |
| ❌ | **GHI ĐÈ TOÀN FILE** | **CẤM TUYỆT ĐỐI** với file Logic | `write_to_file` + `Overwrite=true` ← PHẪU THUẬT MÙ |

---

## 🚦 IV. QUY TRÌNH MỔ NỘI SOI 5 BƯỚC (Endoscopic Workflow)

```text
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BƯỚC 1 — ĐỌC FILE (Read Before Cut)
   → Dùng view_file để đọc toàn bộ nội dung file đích.
   → Xác định chính xác số dòng StartLine và EndLine.
   → Copy chính xác TargetContent từ file thực tế.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BƯỚC 2 — CHẠY SCANNER (Safety Check)
   → Chạy SK005_overwrite_detector.py: kiểm khớp target, phạm vi, tỉ lệ xâm lấn, kích thước.
   → Target BẮT BUỘC: -t <chuỗi> HOẶC --target-file <file> (loại trừ nhau).
     Replacement tùy chọn: -r HOẶC --replacement-file (thiếu → bỏ kiểm kích thước).
     File đọc UTF-8 (chấp nhận BOM).
   → Khớp nguyên văn: vùng [start, end] ghép lại, chuẩn hóa CRLF→LF, bỏ 1 '\n' cuối,
     phải BẰNG target (kể cả thụt lề). Target lặp > 1 lần → WARN_TARGET_NOT_UNIQUE.
   → Ngưỡng đọc từ resources/SK005_edit_checklist.json (khóa "thresholds"):
     scope_max_lines 20, scope_warn_pct 60, scope_block_pct 90, replacement_max_ratio 3.
     Bằng ngưỡng = chưa vượt.
   → Tỉ lệ > 60% → Rà diff theo phạm vi đã giao và bổ sung review khi rủi ro cao.
   → Tỉ lệ > 90% → Kiểm đây có phải thay toàn file đã được giao hay không. Khi vượt phạm vi, trình phương án cụ thể.
   → Tỉ lệ tính trên toàn file: file rất ngắn (vd 1/1 dòng, 10/10 dòng) dễ vượt 90% → mã 2.
     Sửa toàn bộ file kiểu đó phải theo §V (Ngoại lệ hợp lệ).

   python -B <SKILL_DIR>/scripts/SK005_overwrite_detector.py \
     --file <path> --start <line> --end <line> \
     --target-file <target.txt> [--replacement-file <replacement.txt>]

   Mã thoát:
     0 AN TOÀN
     1 CẢNH BÁO : WARN_SCOPE_OVER_LIMIT, WARN_OVER_EDIT_RATIO,
                  WARN_REPLACEMENT_BLOAT, WARN_TARGET_NOT_UNIQUE
     2 TỪ CHỐI  : ERR_TARGET_MISMATCH, ERR_SURGEON_VIOLATED
     3 ĐẦU VÀO SAI: ERR_FILE_NOT_FOUND, ERR_FILE_UNREADABLE, ERR_INVALID_RANGE,
                  ERR_TARGET_REQUIRED, ERR_TARGET_EMPTY, ERR_CONFIG_INVALID,
                  lỗi tham số dòng lệnh
   API: sys_func_analyze_edit(file_path, start, end, target, replacement)
        → {exit, findings:[{type, msg}], stats}; sys_func_run_scan(...) in báo cáo, trả mã thoát.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BƯỚC 3 — PHẪU THUẬT CỤC BỘ (Operate)
   → Dùng replace_file_content với TargetContent đã xác minh.
   → Chỉ thay đúng đoạn cần thay, không chạm gì ngoài vùng đó.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BƯỚC 4 — KIỂM TRA HẬU PHẪU (Post-Op Verify)
   → Đọc lại file sau khi sửa bằng view_file.
   → Xác nhận: Vùng sửa đúng, vùng ngoài còn nguyên vẹn.
   → Xác nhận: Không có comment, indent, logic nào bị mất.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BƯỚC 5 — BÁO CÁO VẾT MỔ (Surgical Report)
   → Báo cáo người giao việc (chủ dự án hoặc AI quản lý) theo format:
      📍 File: <tên file>
      📏 Vùng sửa: Dòng X → Y (<N> dòng / <tỉ lệ>% file)
      ✂️  Đã thay: <mô tả ngắn gọn thay đổi>
      ✅ Bảo toàn: <N> dòng comment/logic ngoài vùng còn nguyên
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Giới hạn đã biết của scanner

- Chuẩn hóa CRLF→LF trước khi so: không phát hiện lệch kiểu xuống dòng giữa target và file.
- Script chỉ kiểm CHK_SCOPE, CHK_MATCH, tỉ lệ xâm lấn và kích thước replacement.
  CHK_TOOL, CHK_PRESERVE, CHK_LOGIC là kỷ luật của AI, script không kiểm.
- Không đọc diff sau khi sửa: BƯỚC 4 vẫn bắt buộc.
- Tên hàm trong script theo tiền tố `sys_func_`; miễn: hàm `main` và method `error` của lớp parser (ghi đè argparse).
- Test: `python -B -m pytest -p no:cacheprovider -q -rs tests`.

---

## ✅ V. NGOẠI LỆ HỢP LỆ DUY NHẤT (Allowed Exceptions)

`write_to_file + Overwrite=true` được phép CHỈ KHI ĐỦ CẢ 3 điều kiện:

```text
✅ Điều kiện 1: File là file CẤU HÌNH THUẦN (config.json, log_registry.json,
               ui_registry.json) — KHÔNG chứa Business Logic.
✅ Điều kiện 2: Đã sao lưu file gốc trước khi ghi đè và ghi đường dẫn bản sao lưu vào báo cáo.
✅ Điều kiện 3: File < 100 dòng HOẶC là file tạo mới hoàn toàn (chưa tồn tại).
```

---

## 🛑 VI. 5 ĐIỀU CẤM KỴ SINH TỬ (Absolute Guardrails)

1. **CẤM TUYỆT ĐỐI** dùng `write_to_file + Overwrite=true` trên file Logic có > 10 dòng.
2. **CẤM TUYỆT ĐỐI** xóa hoặc di chuyển Comment/Docstring gốc nằm ngoài vùng [StartLine, EndLine].
3. **CẤM TUYỆT ĐỐI** sửa file khi chưa đọc nội dung thực tế để xác định tọa độ chính xác.
4. **CẤM TUYỆT ĐỐI** "tối ưu hóa", "viết lại cho mượt" code ngoài phạm vi yêu cầu.
5. **CẤM TUYỆT ĐỐI** gộp 2 yêu cầu sửa không liên quan vào 1 lần replace (một lần sửa, một nhiệm vụ).
