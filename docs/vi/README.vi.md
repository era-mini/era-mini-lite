# ERA Mini Lite (bản tiếng Việt)

> Bản tiếng Anh: [`README.md`](../../README.md). Hai bản lệch nhau thì bản tiếng Anh thắng.
> Bản đồ toàn gói, kèm cây thư mục chuẩn: [`BLUEPRINT_TQ_ERAMini_Lite.vi.md`](BLUEPRINT_TQ_ERAMini_Lite.vi.md).

Một bộ nhỏ gồm luật, khuôn và hai skill yêu cầu trợ lý AI viết code làm việc có kỷ luật:
mỗi kết luận có bằng chứng, chia việc nhỏ, có người kiểm riêng chỉ đọc, xong việc repo sạch.
Một file luật viết cho Claude Code, Codex và Antigravity.
Đã kiểm trên: chưa kiểm trọn trên từng công cụ (24/12/2026). Dùng bước 3 của "Bắt đầu nhanh" để tự kiểm máy của bạn.

## Trong gói có gì
| Đường dẫn | Là gì |
|---|---|
| `AGENTS.md` | Luật dự án. Codex được thiết kế để tự đọc file này; Antigravity thường cũng vậy (xem "Bắt đầu nhanh"). |
| `CLAUDE.md` | Một dòng `@AGENTS.md`, để Claude Code nạp cùng bộ luật. |
| `TASKS.md` | Khuôn danh sách việc: mỗi việc một dòng ô tick, cuối có mục Bàn giao. |
| `IDEA_INBOX.md` | Kho ý tạm cho ý tưởng, luật chưa chốt (cách ghi ở `AGENTS.md` mục 4). |
| `templates/` | `REPORT.md` (báo cáo tiến độ), `HANDOFF.md` (bàn giao ca), `BUG_REPORT.md` (báo lỗi bình dân), `BLUEPRINT_TQ.md` (bản đồ dự án của bạn). |
| `.claude/agents/reviewer.md` | Người kiểm chỉ đọc cho Claude Code (công cụ: Read, Grep, Glob). |
| `docs/CODEX_REVIEW.md` | Cách kiểm chỉ đọc tương tự trên Codex và Antigravity. |
| `skills/surgeon-editor/` | Skill sửa đúng chỗ, không viết lại cả file. Có script kiểm và bộ test. |
| `skills/kiss-trimmer/` | Skill tỉa hàm dài, if-else lồng sâu, code lặp, code "dự phòng". |
| `docs/vi/AGENTS.vi.md` | Bản luật tiếng Việt để tham khảo. Lệch nhau thì `AGENTS.md` tiếng Anh thắng. |
| `install.ps1`, `install.sh` | Script cài cho Windows và cho macOS/Linux (mục "Cài đặt"). Test: `tests/test_install.py`. |
| `BLUEPRINT_TQ_ERAMini_Lite.md` | Bản đồ gói: cây thư mục, các phần nối nhau, một ngày với Lite. |

## Bắt đầu nhanh
1. **Cài vào dự án** bằng script cài (mục sau). Script chép file và liên kết hai skill.
2. **Mở dự án bằng công cụ AI.**
   - **Claude Code:** chạy ở gốc dự án. `CLAUDE.md` chứa `@AGENTS.md` nên luật tự nạp.
   - **Codex:** chạy ở gốc dự án. Codex được thiết kế để tự đọc `AGENTS.md`.
   - **Antigravity:** mở thư mục dự án. Antigravity thường tự đọc `AGENTS.md`; không thì bảo nó đọc `AGENTS.md` trước.
3. **Thử xem luật đã nạp chưa.** Hỏi: "Nháp markdown trong dự án này để ở đâu?"
   Trả lời đúng là `_scratch/` (`AGENTS.md` mục 5, Luật 2).
4. **Ghi việc đầu tiên vào `TASKS.md`** rồi để AI làm. Mỗi gói việc kết bằng một commit cục bộ.

## Cài đặt
Giải nén gói ở đâu cũng được, rồi chạy script cài từ thư mục gói, đích là thư mục dự án của bạn.
Nên thử trước với `-WhatIf` (PowerShell) hoặc `--dry-run` (bash): script chỉ in việc sẽ làm, không ghi gì.

Windows (PowerShell):
```powershell
.\install.ps1 -Target ..\du-an-cua-ban
```
macOS / Linux (cả Git Bash trên Windows):
```bash
bash install.sh ../du-an-cua-ban
```
Script làm gì:
- Chép luật, danh sách việc, kho ý tạm, khuôn, người kiểm và hai skill vào dự án.
  File bạn đã có không bao giờ bị ghi đè; script báo `skipped`.
- Giữ nguyên `.gitignore` và `.gitattributes` của bạn, in ra các dòng để bạn tự thêm.
- Đặt `LICENSE` và `NOTICE.md` vào `docs/era-mini-lite/`, không đụng giấy phép riêng của dự án.
- Liên kết `.claude/skills/<skill>` (Claude Code) và `.agents/skills/<skill>` (Codex, Antigravity) về bản thật duy nhất
  ở `skills/<skill>`: Windows dùng junction (không cần quyền admin), macOS và Linux dùng symlink tương đối.
  Sửa skill một lần, mọi công cụ đều thấy.
- Không bao giờ xóa gì, không cần mạng, không sửa cấu hình chung của máy. Chạy lại bao nhiêu lần cũng được.

Nên biết:
- Liên kết không vào git (`.gitignore`). Clone dự án sang máy khác thì chạy lại script cài.
- Cài xong khởi động lại công cụ AI để nó thấy skill. Antigravity: bản nào không nạp `.agents/skills/`
  thì bảo nó đọc `skills/<tên>/SKILL.md`.
- Nâng cấp từ 0.1.0 (skill chép tay): script để yên các bản chép đó và cảnh báo. Bạn tự xóa chúng rồi chạy lại.
  `AGENTS.md` bạn đã có cũng được giữ nguyên: tự thêm các thay đổi luật của 1.0.0 ghi trong `CHANGELOG.md`.
- Windows không cho chạy script là do chính sách thực thi của PowerShell hoặc Smart App Control. Làm theo hướng dẫn
  của Microsoft https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_execution_policies
  (với file zip bạn tự tải và tin tưởng, trang này có nói `Unblock-File`). Đừng tắt các lớp bảo vệ này; dùng cách chép tay.

### Chép tay (dự phòng)
Chỉ chép đúng những gì script cài chép, và giữ mọi file dự án đã có (không bao giờ chép đè):
- vào gốc dự án: `AGENTS.md`, `CLAUDE.md`, `TASKS.md`, `IDEA_INBOX.md`, `.claude/agents/reviewer.md`,
  `docs/CODEX_REVIEW.md`, `docs/vi/AGENTS.vi.md`, `templates/`, `skills/`, `_playground/`, `_scratch/`;
- `LICENSE` và `NOTICE.md` vào `docs/era-mini-lite/`;
- `.gitignore` và `.gitattributes`: tự thêm các dòng của chúng vào file của bạn.

Không chép `README.md`, `CHANGELOG.md`, `BLUEPRINT_TQ_ERAMini_Lite.md`, script cài hay `tests/`: đó là file của gói.
Rồi chép skill vào thư mục công cụ nạp (đây là bản chép, bạn tự giữ chúng khớp nhau;
thư mục skill nào đã có ở đó thì bỏ qua):
```bash
mkdir -p .claude/skills .agents/skills
cp -r skills/surgeon-editor skills/kiss-trimmer .claude/skills/
cp -r skills/surgeon-editor skills/kiss-trimmer .agents/skills/
```

## Cần cài gì
- Git và một trong ba: Claude Code, Codex, Antigravity.
- Cho script cài: Windows PowerShell 5.1 (có sẵn trên Windows 10, 11), hoặc bash trên macOS, Linux.
- Python 3.9+ chỉ cần cho script kiểm của `surgeon-editor` (chỉ dùng thư viện chuẩn).
- `pytest` **chỉ cần để chạy test** của `surgeon-editor`. Dùng skill thì không cần.

Chạy test:
```bash
cd skills/surgeon-editor
python -B -m pytest -p no:cacheprovider -q -rs tests
```
Test script cài (chỉ thư viện chuẩn, chạy từ thư mục gói):
```bash
python -B -m unittest discover -s tests -v
```

## Một việc chạy thế nào
1. AI quản lý lập kế hoạch: giai đoạn tối đa 8 file, gói việc tối đa 200 dòng diff (`AGENTS.md` mục 3).
2. Làm từng gói việc. Code thử để ở `_playground/`, nháp để ở `_scratch/`.
3. Người kiểm riêng kiểm việc: Claude Code dùng subagent `reviewer`, Codex và Antigravity dùng một phiên chỉ đọc
   (`docs/CODEX_REVIEW.md`). Phán quyết luôn có phạm vi, ví dụ `PASS_SCOPED`, cấm "PASS" trơn.
4. AI dọn rác, tick `TASKS.md`, commit cục bộ, báo cáo theo `templates/REPORT.md`.
   Trước khi đẩy lên mạng, xóa vĩnh viễn, tốn tiền hay đụng secret, AI hỏi bạn trước (`AGENTS.md` luật 1.4).

## Kết quả tới nay (kiểm nội bộ, 2026-12-24)
Số liệu lấy từ lúc dựng gói này, kiểm trong dự án ERA Mini; không phải lời hứa.
- `surgeon-editor`: 43 test đạt. Tự kiểm bằng lệnh chạy test ở trên.
- Script cài: 11 test đạt trên Windows 11 (PowerShell 5.1 và Git Bash, 25/12/2026). macOS và Linux: chưa thử.
- Subagent `reviewer` chạy trên bản luật nháp bắt 9 điểm lệch, vòng sau 2 điểm, rồi cho `PASS_SCOPED` ở vòng 3.
  Bạn tự làm lại kiểu rà này trên file của mình bằng `.claude/agents/reviewer.md`.

## Giấy phép
MIT, xem [`LICENSE`](../../LICENSE). Khi chia sẻ lại, xin giữ tên "ERA Mini" và phần ghi công, xem [`NOTICE.md`](../../NOTICE.md).
Thay đổi ghi ở [`CHANGELOG.md`](../../CHANGELOG.md).
