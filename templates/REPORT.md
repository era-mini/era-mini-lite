# Template — Progress report

> Follows `AGENTS.md` rules 1.1, 1.2, 2.3 and 5 Rule 3. English first, Vietnamese below.
> Use it for every progress report from the managing AI to the project owner. Keep the order of the parts.

## English

```text
Done: <what is finished, with commit hash>
Doing: <what is in progress, File:Line>
Next: <what comes next>, with tasks <task 1>, <task 2>, …

Evidence:
- <claim> — <File:Line or the command and its real output>
- Not checked: <what was not checked, or "nothing">

Files saved:
| File | Full path (from the drive root) | Change |
|---|---|---|
| <name> | <full path> | created / edited / deleted |

Ledger: CLOSED stage <name> at commit <hash>   (or: OPEN stage <name>, at task <name>)
Owner needs to: nothing   (or: <specific action>)
```

Rules for filling it in:
- No "Files saved" table when files were created or edited → the report is not accepted. No files touched → write `Files saved: none`.
- A verdict quoted in the report keeps its scope, e.g. `PASS_SCOPED (tests in tests/api, commit abc123)`. Never a bare "PASS".
- Half-closed counts as `OPEN`. The last two lines are always `Ledger:` then `Owner needs to:`.

## Tiếng Việt

```text
Đã xong: <việc đã xong, kèm mã commit>
Đang làm: <việc đang dở, File:Dòng>
Sắp làm: <việc tiếp theo>, với các việc <việc 1>, <việc 2>, …

Bằng chứng:
- <kết luận> — <File:Dòng hoặc lệnh kèm output thật>
- Chưa kiểm: <phần chưa kiểm, hoặc "không có">

File đã lưu:
| File | Đường dẫn đầy đủ (từ ổ đĩa) | Thay đổi |
|---|---|---|
| <tên> | <đường dẫn đầy đủ> | tạo / sửa / xóa |

Sổ: ĐÃ CHỐT giai đoạn <tên> ở commit <mã>   (hoặc: CHƯA CHỐT giai đoạn <tên>, đang ở task <tên>)
Chủ dự án cần làm: không cần gì   (hoặc: <việc cụ thể>)
```

Cách điền:
- Có tạo/sửa file mà thiếu bảng "File đã lưu" → báo cáo chưa đạt. Không đụng file nào → ghi `File đã lưu: không có`.
- Phán quyết trích trong báo cáo giữ nguyên phạm vi, ví dụ `PASS_SCOPED (test trong tests/api, commit abc123)`. Cấm "PASS" trơn.
- Chốt dở cũng ghi `CHƯA CHỐT`. Hai dòng cuối luôn là `Sổ:` rồi `Chủ dự án cần làm:`
  (bản tiếng Anh: `Ledger:` và `Owner needs to:`).
