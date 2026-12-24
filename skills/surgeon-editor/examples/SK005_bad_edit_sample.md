# ❌ [SK005 MẪU SAI] HỘI CHỨNG GHI ĐÈ TOÀN BỘ — AI OVERWRITE SYNDROME

## ⚠️ Đây là file CHỨA BỆNH để AI học cách NHẬN DẠNG và TRÁNH. KHÔNG LÀM THEO.

---

## 📋 Tình Huống
Chủ dự án yêu cầu: **"Fix lỗi ở hàm parse_invoice_amount(), nó đang bị lỗi khi amount = None"**  
File cần sửa: `core/modules/tab1_invoice_parser.py` (tổng 312 dòng)

---

## ❌ CÁCH AI CÓ BỆNH XỬ LÝ (Overwrite Syndrome)

### Triệu chứng 1 — Ghi đè toàn bộ file:
```
AI dùng write_to_file với Overwrite=true và xuất lại 312 dòng từ đầu.
```

**Hậu quả thảm khốc:**
```
✗ Mất toàn bộ 47 dòng comment kiến trúc gốc (giải thích tại sao thiết kế vậy).
✗ Mất 3 hàm helper đang chạy tốt bên dưới (AI quên mất chúng không liên quan đến lỗi).
✗ AI tự ý "tối ưu hóa" thêm 5 hàm khác không được yêu cầu → Gây lỗi regression.
✗ Chủ dự án mất 2 tiếng review lại toàn bộ 312 dòng để tìm những gì AI đã tự ý thay đổi.
```

---

### Triệu chứng 2 — Viết lại toàn bộ hàm khi chỉ cần thêm 2 dòng:

**File gốc (đang chạy tốt):**
```python
# Hàm trích xuất số tiền từ chuỗi hóa đơn.
# Lý do dùng regex thay vì float(): Chuỗi tiền tệ có dạng "1,234,567.89 VND"
# Không thể dùng float() trực tiếp — đây là trade-off đã được chủ dự án phê duyệt.
def parse_invoice_amount(tab1_str_raw_amount: str) -> float:
    pattern = r"[\d,.]+"
    match = re.search(pattern, tab1_str_raw_amount)
    if not match:
        return 0.0
    clean = match.group().replace(",", "")
    return float(clean)
```

**AI có bệnh làm: Xóa sạch toàn bộ, viết lại từ đầu:**
```python
# (Comment giải thích trade-off đã bị XÓA MẤT — không bao giờ tìm lại được)
def parse_invoice_amount(tab1_str_raw_amount):  # Type hint cũng bị xóa
    # AI tự ý đổi sang cách parse hoàn toàn khác mà không thông báo chủ dự án
    try:
        return float(tab1_str_raw_amount.replace(",", "").split()[0])
    except:
        return 0.0  # except rỗng — nuốt mọi lỗi
```

**Những gì AI đã phá:**
```
✗ Xóa comment giải thích trade-off quan trọng (tại sao dùng regex)
✗ Xóa type hint → mất kiểm tra kiểu dữ liệu
✗ Đổi thuật toán mà không xin phép chủ dự án → Gây regression
✗ Thêm except rỗng → nuốt mọi lỗi, che giấu bug
```

---

## ✅ CÁCH ĐÚNG (Sau Khi Kích Hoạt SK005)

AI chỉ thêm **2 dòng null-check** vào đúng đầu hàm:

```
📍 File   : core/modules/tab1_invoice_parser.py
📍 Vùng   : Dòng 45 → 46 (chèn sau dòng def)
📍 Target : Dòng 46 (nguyên văn, giữ 4 dấu cách thụt lề):
    pattern = r"[\d,.]+"
```

```python
# Kết quả sau khi phẫu thuật cục bộ (chỉ thêm 2 dòng, giữ nguyên TẤT CẢ còn lại):
# Hàm trích xuất số tiền từ chuỗi hóa đơn.       ← COMMENT GỐC BẢO TOÀN
# Lý do dùng regex thay vì float(): ...            ← TRADE-OFF DOCUMENT BẢO TOÀN
def parse_invoice_amount(tab1_str_raw_amount: str) -> float:  ← TYPE HINT BẢO TOÀN
    if not tab1_str_raw_amount:           # ← CHỈ THÊM DÒNG NÀY (null-check)
        return 0.0                        # ← VÀ DÒNG NÀY (safe fallback)
    pattern = r"[\d,.]+"                  ← NGUYÊN VẸN
    match = re.search(pattern, tab1_str_raw_amount)  ← NGUYÊN VẸN
    if not match:                          ← NGUYÊN VẸN
        return 0.0                         ← NGUYÊN VẸN
    clean = match.group().replace(",", "") ← NGUYÊN VẸN
    return float(clean)                    ← NGUYÊN VẸN
```

**Báo cáo vết mổ:**
```
📍 File    : core/modules/tab1_invoice_parser.py
📏 Vùng sửa: Dòng 45 → 46 (2 dòng | 0.6% của 312 dòng file)
✂️  Đã thêm : 2 dòng null-check ở đầu hàm parse_invoice_amount()
✅ Bảo toàn: 310 dòng comment, trade-off doc, type hints còn nguyên vẹn
```
