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
| `install.cmd`, `install.ps1`, `install.sh` | Script cài (mục "Cài đặt"): `install.cmd` cho Windows (cmd.exe thuần, chạy được trên Windows mặc định), `install.ps1` cho Windows PowerShell khi đã cho chạy script, `install.sh` cho macOS/Linux. Test: `tests/test_install.py`, `tests/test_install_cmd.py`. |
| `Cai_ERA_Mini_Lite.cmd`, `Go_ERA_Mini_Lite.cmd` | Hai nút nhấp đúp trên Windows: cài vào một dự án, và gỡ khỏi dự án đó. Cả hai đều cho xem danh sách rồi mới hỏi. |
| `INSTALL_FOR_AI.md` | Các bước cho AI khi được nhờ cài Lite: để gói ở đâu, chạy thử trước, không tắt lớp bảo vệ nào. Nằm lại trong gói. |
| `BLUEPRINT_TQ_ERAMini_Lite.md` | Bản đồ gói: cây thư mục, các phần nối nhau, một ngày với Lite. |

## Bắt đầu nhanh
Để AI cài giúp: bảo nó đọc [`INSTALL_FOR_AI.md`](../../INSTALL_FOR_AI.md) rồi làm theo.
Hoặc tự làm:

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
Nên thử trước với `--dry-run` (`install.cmd`, `install.sh`) hoặc `-WhatIf` (`install.ps1`): script chỉ in việc sẽ làm, không ghi gì.

Windows, hai nút (nhấp đúp trong thư mục gói):
- **Cài:** `Cai_ERA_Mini_Lite.cmd`. Đưa thư mục dự án, đọc kế hoạch rồi gõ `Y`; gõ khác thì không ghi gì.
- **Gỡ:** `Go_ERA_Mini_Lite.cmd`. Đưa thư mục dự án, đọc danh sách rồi gõ `Y` (xem "Muốn gỡ" bên dưới).

Windows: nháy đúp `install.cmd` trong thư mục gói rồi dán thư mục dự án khi được hỏi, hoặc chạy trong cửa sổ lệnh
mở ở thư mục gói (trong PowerShell gõ `.\install.cmd`):
```bat
install.cmd --dry-run "D:\du-an-cua-ban"
install.cmd "D:\du-an-cua-ban"
```
`install.cmd` là cmd.exe thuần (không dùng PowerShell), nên chạy được trên Windows mặc định mà không phải đổi cài đặt nào.
Nếu bạn đã cho PowerShell chạy script, `install.ps1` làm đúng việc đó:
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
- Ghi các file đã chép, kèm SHA-256 từng file, vào `docs/era-mini-lite/installed.sha256`, để sau này gỡ sạch
  (xem "Muốn gỡ" bên dưới).
- Không bao giờ xóa gì, không cần mạng, không sửa cấu hình chung của máy. Chạy lại bao nhiêu lần cũng được.

Nên biết:
- Liên kết không vào git (`.gitignore`). Clone dự án sang máy khác thì chạy lại script cài.
- Cài xong khởi động lại công cụ AI để nó thấy skill. Antigravity: bản nào không nạp `.agents/skills/`
  thì bảo nó đọc `skills/<tên>/SKILL.md`.
- Nâng cấp từ 0.1.0 (skill chép tay): script để yên các bản chép đó và cảnh báo. Bạn tự xóa chúng rồi chạy lại.
  `AGENTS.md` bạn đã có cũng được giữ nguyên: tự thêm các thay đổi luật của 1.0.0 ghi trong `CHANGELOG.md`.
- PowerShell báo "running scripts is disabled on this system" khi chạy `install.ps1`: đó là chính sách thực thi mặc định
  của Windows (`Restricted`), không phải lỗi. Dùng `install.cmd`. Đừng tắt lớp bảo vệ này (không `Set-ExecutionPolicy`,
  không `-ExecutionPolicy Bypass`). Tìm hiểu thêm: https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_execution_policies
  Smart App Control hay phần mềm diệt virus chặn file thì cũng đừng tắt; dùng cách chép tay bên dưới.

### Chép tay (dự phòng)
Chỉ chép đúng những gì script cài chép, và giữ mọi file dự án đã có (không bao giờ chép đè):
- vào gốc dự án: `AGENTS.md`, `CLAUDE.md`, `TASKS.md`, `IDEA_INBOX.md`, `.claude/agents/reviewer.md`,
  `docs/CODEX_REVIEW.md`, `docs/vi/AGENTS.vi.md`, `templates/`, `skills/`, `_playground/`, `_scratch/`;
- `LICENSE` và `NOTICE.md` vào `docs/era-mini-lite/`;
- `.gitignore` và `.gitattributes`: tự thêm các dòng của chúng vào file của bạn.

Không chép `README.md`, `INSTALL_FOR_AI.md`, `CHANGELOG.md`, `BLUEPRINT_TQ_ERAMini_Lite.md`, script cài hay `tests/`: đó là file của gói.
Windows, làm tay (lệnh bạn tự gõ không bị chính sách thực thi chặn):
1. Trong File Explorer, chép các file và thư mục ở trên vào dự án. Windows hỏi về file trùng tên thì chọn
   **Skip these files** (Bỏ qua các tệp này). Chép một file bằng PowerShell mà không ghi đè:
   `if (-not (Test-Path AGENTS.md)) { Copy-Item D:\ERA-Mini-Lite\AGENTS.md . }`
2. Mở PowerShell ở thư mục dự án rồi liên kết skill (chỗ nào đã có thì bỏ qua):
```powershell
foreach ($s in 'surgeon-editor', 'kiss-trimmer') { foreach ($t in '.claude', '.agents') {
  if (-not (Test-Path "$t\skills\$s")) {
    New-Item -ItemType Directory -Force "$t\skills" | Out-Null
    New-Item -ItemType Junction -Path "$t\skills\$s" -Value "$PWD\skills\$s" | Out-Null } } }
```

macOS / Linux: chép skill vào thư mục công cụ nạp (đây là bản chép, bạn tự giữ chúng khớp nhau;
thư mục skill nào đã có ở đó thì bỏ qua):
```bash
mkdir -p .claude/skills .agents/skills
cp -r skills/surgeon-editor skills/kiss-trimmer .claude/skills/
cp -r skills/surgeon-editor skills/kiss-trimmer .agents/skills/
```

## Cài vào đâu
- **Cài theo từng dự án.** Script cài chỉ ghi vào thư mục dự án bạn chọn. Nó không cài gì cho cả máy, không ghi gì
  vào ổ `C:` (trừ khi dự án của bạn nằm ở đó) và không đụng cấu hình của Claude Code, Codex hay Antigravity (`~/.claude`, `~/.codex`, `~/.gemini`).
  AI chỉ theo luật Lite khi bạn mở đúng thư mục dự án đó. Dự án khác thì chạy script cài thêm một lần cho dự án đó.
- **Thư mục gói** (ví dụ `D:\ERA-Mini-Lite`) chỉ là chỗ cất gói để cài lại hoặc nâng cấp. Luật và skill được chép
  vào từng dự án.
- **Máy chỉ có 1 hoặc 2 trong 3 nền tảng:** vẫn cài đủ và không lỗi gì; phần của nền tảng chưa có chỉ nằm yên.
  Ví dụ chỉ có Claude Code: nó đọc `CLAUDE.md` và `.claude/skills/`, còn `.agents/` nằm yên. Sau này cài thêm
  Codex hay Antigravity thì dùng được ngay, không cần cài lại.
- **Muốn gỡ:** trên Windows nhấp đúp `Go_ERA_Mini_Lite.cmd` trong thư mục gói, đưa thư mục dự án, đọc danh sách rồi
  gõ `Y`. Hoặc chạy `install.cmd --uninstall "D:\du-an"` (cho xem danh sách), rồi chạy lại kèm `--apply`;
  `install.ps1 -Uninstall [-Apply]` và `bash install.sh --uninstall [--apply]` cũng vậy.
  Lúc cài, script ghi các file đã chép, kèm SHA-256 từng file, vào `docs/era-mini-lite/installed.sha256`. Lúc gỡ, nó chỉ
  xóa các file đó khi còn y nguyên, gỡ liên kết skill khi còn trỏ về `skills/` của dự án đó, rồi xóa thư mục đã rỗng.
  File bạn đã sửa được giữ lại và liệt kê (sổ ghi vẫn còn, để sau này chạy lại). Không bao giờ đi vào liên kết
  (junction, symlink). Script cài không thay đổi gì khác trên máy.
- **Cài từ trước khi có sổ ghi** (không có `docs/era-mini-lite/installed.sha256`): lệnh gỡ báo vậy và không xóa gì.
  Xóa tay các file Lite đã thêm: gỡ liên kết skill trước (`.claude/skills/<skill>`, `.agents/skills/<skill>`), rồi mới
  xóa `skills/` và phần còn lại. Windows: `cmd /c rmdir <liên kết>` chỉ gỡ liên kết. Đừng dùng `Remove-Item -Recurse` hay
  `rmdir /s` trên liên kết: chúng có thể xóa luôn file thật trong `skills/`. macOS, Linux: `rm <liên kết>` (không `-r`, không có `/` ở cuối).

## Cần cài gì
- Git và một trong ba: Claude Code, Codex, Antigravity.
- Cho script cài: Windows 10, 11 không cần thêm gì (`install.cmd` dùng cmd.exe; `install.ps1` cần Windows PowerShell 5.1 đã cho chạy script), hoặc bash trên macOS, Linux.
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
- Script cài: 26 test đạt trên Windows 11 (cmd.exe, PowerShell 5.1 và Git Bash, 25/12/2026). macOS và Linux: chưa thử.
- Subagent `reviewer` chạy trên bản luật nháp bắt 9 điểm lệch, vòng sau 2 điểm, rồi cho `PASS_SCOPED` ở vòng 3.
  Bạn tự làm lại kiểu rà này trên file của mình bằng `.claude/agents/reviewer.md`.

## Giấy phép
MIT, xem [`LICENSE`](../../LICENSE). Khi chia sẻ lại, xin giữ tên "ERA Mini" và phần ghi công, xem [`NOTICE.md`](../../NOTICE.md).
Thay đổi ghi ở [`CHANGELOG.md`](../../CHANGELOG.md).
