# Template — Session handoff

> English first, Vietnamese below. Append it to the end of `TASKS.md` (the task list at the project root), under a "Handoff" heading.
> Ghi vào cuối `TASKS.md` (danh sách việc ở gốc dự án), dưới tiêu đề "Handoff".

## English

Write a handoff when: the session ends with work unfinished · the context is nearly full or was just compressed ·
you switch AI platform mid-task · right before a risky step (mass rename, migration, deleting data).

```text
### HANDOFF — YYYY-MM-DD HH:mm — <platform> → <platform / next session>
- Stage / work package: …
- Done: … (commit …)
- Unfinished: … (File:Line)
- Next step: …
- Processes / network ports still running: <PID, port, time limit> or "none"
- Settings or shared files changed this session: … or "none"
- Risks / notes: …
```

Next session: read this section first. A process that is still running and no longer needed → stop it and check the port is free.

## Tiếng Việt

Viết bàn giao khi: hết phiên mà còn việc dở · ngữ cảnh sắp đầy hoặc vừa bị nén ·
đổi nền tảng AI giữa chừng · ngay trước bước rủi ro (đổi tên hàng loạt, chuyển dữ liệu, xóa dữ liệu).

```text
### BÀN GIAO — YYYY-MM-DD HH:mm — <nền tảng> → <nền tảng / phiên sau>
- Giai đoạn / gói việc: …
- Đã xong: … (commit …)
- Đang dở: … (File:Dòng)
- Bước tiếp: …
- Tiến trình / cổng mạng đang chạy: <PID, cổng, hạn tắt> hoặc "không"
- Cấu hình hoặc file dùng chung đã đổi trong phiên: … hoặc "không"
- Rủi ro / lưu ý: …
```

Phiên sau: đọc mục này trước tiên. Tiến trình còn chạy mà không cần nữa → tắt và kiểm cổng đã trống.
