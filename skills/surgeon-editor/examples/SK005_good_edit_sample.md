# ✅ [SK005 MẪU ĐÚNG] PHẪU THUẬT CỤC BỘ CHUẨN SURGEON MODE

## 📋 Tình Huống
Chủ dự án yêu cầu: **"Đổi label của nút Kết nối từ 'Connect Gmail' thành 'Kết Nối Gmail'"**  
Nút lấy chữ qua `ui_registry.get("UI_BTN_CONNECT")` (chữ hiển thị để trong file cấu hình, không viết cứng vào code), nên chữ hiển thị nằm ở **giá trị** khóa
`UI_BTN_CONNECT` trong `config/ui_registry.json`, không nằm trong file `.py`.  
File cần sửa: `config/ui_registry.json`

---

## BƯỚC 1 — ĐỌC FILE TRƯỚC (Read Before Cut)

AI dùng `view_file` để đọc nội dung thực tế (toàn file, 8 dòng):

```json
1: {
2:   "UI_TAB_CONNECTION": "Kết nối",
3:   "UI_LBL_ACCOUNT": "Tài khoản Gmail",
4:   "UI_BTN_CONNECT": "Connect Gmail",
5:   "UI_BTN_DISCONNECT": "Ngắt kết nối",
6:   "UI_BTN_REFRESH": "Làm mới",
7:   "UI_LBL_STATUS": "Trạng thái"
8: }
```

AI xác định 3 tọa độ:
- 📍 **File đích  :** `config/ui_registry.json`
- 📍 **Vùng mổ   :** Dòng 4 → 4 (1 dòng duy nhất)
- 📍 **TargetContent:** `  "UI_BTN_CONNECT": "Connect Gmail",` (nguyên văn, kể cả 2 dấu cách thụt lề)

---

## BƯỚC 2 — CHẠY SCANNER

Target và replacement ghi ra file (UTF-8) để giữ nguyên dấu nháy và thụt lề:
- `target.txt`      : `  "UI_BTN_CONNECT": "Connect Gmail",`
- `replacement.txt` : `  "UI_BTN_CONNECT": "Kết Nối Gmail",`

```bash
python -B <SKILL_DIR>/scripts/SK005_overwrite_detector.py \
  --file config/ui_registry.json \
  --start 4 --end 4 \
  --target-file target.txt --replacement-file replacement.txt
```

**Output (chạy thật, mã thoát 0):**
```
🔬 [SK005 SCANNER] Kiểm tra phạm vi phẫu thuật: config/ui_registry.json
────────────────────────────────────────────────────────────────────
   📊 Tổng dòng file  : 8
   📏 Vùng can thiệp : dòng 4 → 4 (1 dòng | 12.5%)
   ✅ [INFO_TARGET_MATCH] TargetContent khớp nguyên văn dòng 4–4.
────────────────────────────────────────────────────────────────────
✅ [AN TOÀN] Đạt chuẩn Surgeon Mode. Bảo toàn 7 dòng còn lại.
```

---

## BƯỚC 3 — PHẪU THUẬT CỤC BỘ

AI chỉ thay đúng dòng 4 bằng `replace_file_content`:

```
TargetContent  :   "UI_BTN_CONNECT": "Connect Gmail",
Replacement    :   "UI_BTN_CONNECT": "Kết Nối Gmail",
```

**Kết quả sau khi sửa:**
```json
1: {                                        ← Nguyên vẹn
2:   "UI_TAB_CONNECTION": "Kết nối",        ← Nguyên vẹn
3:   "UI_LBL_ACCOUNT": "Tài khoản Gmail",   ← Nguyên vẹn
4:   "UI_BTN_CONNECT": "Kết Nối Gmail",     ← CHỈ DÒNG NÀY ĐỔI (giá trị, khóa giữ nguyên)
5:   "UI_BTN_DISCONNECT": "Ngắt kết nối",   ← Nguyên vẹn
6:   "UI_BTN_REFRESH": "Làm mới",           ← Nguyên vẹn
7:   "UI_LBL_STATUS": "Trạng thái"          ← Nguyên vẹn
8: }                                        ← Nguyên vẹn
```

---

## BƯỚC 4 — BÁO CÁO VẾT MỔ

```
📍 File    : config/ui_registry.json
📏 Vùng sửa: Dòng 4 → 4 (1 dòng | 12.5% file)
✂️  Đã thay : Giá trị khóa UI_BTN_CONNECT từ "Connect Gmail" → "Kết Nối Gmail"
✅ Bảo toàn: 7 dòng ngoài vùng còn nguyên vẹn; file .py không đổi
```

---

## 💡 GHI CHÚ QUAN TRỌNG
Theo quy ước của dự án mẫu, chữ hiển thị trên UI nằm trong `config/ui_registry.json`, code chỉ gọi khóa.  
Vì vậy sửa **giá trị** của khóa `UI_BTN_CONNECT` là đủ để UI đổi chữ; không sửa comment hay  
chuỗi trong file `.py`, không đổi tên khóa (đổi khóa sẽ làm `ui_registry.get(...)` hụt).
