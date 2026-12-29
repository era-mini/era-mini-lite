# Install ERA Mini Lite — steps for the AI

> Read this first when the user asks you to "install ERA Mini Lite". Follow the steps in order.
> This file belongs to the package: the installers do not copy it into the project.
> A Vietnamese copy is at the end of this file.

## 1. Where the package lives
The package is the unpacked folder that holds `install.cmd`, `install.ps1` and `install.sh` side by side.
Keep it after installing: it is used to install again on another machine and to upgrade.
Default place (no spaces in the path, so no path trouble):

| System | Package folder |
|---|---|
| Windows, drive `D:` exists | `D:\ERA-Mini-Lite` |
| Windows, no `D:`, drive `E:` exists | `E:\ERA-Mini-Lite` |
| Windows, neither | `%USERPROFILE%\Downloads\ERA-Mini-Lite` |
| macOS, Linux | `~/ERA-Mini-Lite` |

- Use a drive only if it is a local disk you can write to (not a CD/DVD drive or a card reader with no card).
- That folder already exists and holds another version, or other files: do not overwrite or mix them.
  Tell the user what is there and ask what to do.
- The release zip usually holds one top folder (for example `era-mini-lite-1.0.5/`). Make sure the files end up
  directly in the package folder, not one level deeper. On Windows, `tar -xf <zip> -C <folder>` unpacks a zip
  without PowerShell scripts.

## 2. Ask once before writing outside the project
Before you write anything outside the project folder that is open, tell the user the exact package path you will use
and ask for their OK **once**. If they name another place, use that place instead.
Downloading the package is part of this OK; take it only from the release page the user gave you.

## 3. Ask which project to install into
Ask for the project folder. Default: the folder that is open now. Never install into the package folder itself.

## 4. Run the installer: dry run first
- Windows (works on a default Windows, no setting changes):
  1. `install.cmd --dry-run "<project folder>"` from the package folder. Show the user the output.
  2. Then `install.cmd "<project folder>"`.
  In PowerShell type `.\install.cmd`. Use `install.ps1` only if the user already allows PowerShell scripts.
- macOS, Linux: `bash install.sh --dry-run "<project folder>"`, show the output, then `bash install.sh "<project folder>"`.
- **Never** switch off or get around a protection: no `Set-ExecutionPolicy`, no `-ExecutionPolicy Bypass`,
  no `Unblock-File` on the user's behalf, no registry changes, no turning off Smart App Control or antivirus.
  If something is blocked, stop and tell the user, or use the manual copy in `README.md`.
- The installer never overwrites a file (`skipped`). Lines it prints under `check` are for the user to add
  to their own `.gitignore` / `.gitattributes`: show them, do not add them without asking.

## 5. Check
- Tell the user to restart the AI tool so it loads the rules and the two skills.
- After the restart, ask: "Where do markdown drafts go in this project?" The answer should be `_scratch/`
  (`AGENTS.md` section 5, Rule 2).
- Report the package folder, the project folder, and any `warning` or `error` lines from the installer.

## 6. Remove it later
- Windows: the user can double-click `Go_ERA_Mini_Lite.cmd` (its pair for installing is
  `Cai_ERA_Mini_Lite.cmd`). For you: `install.cmd --uninstall "<project folder>"`,
  show the list, then `install.cmd --uninstall --apply "<project folder>"` only after the user's OK.
  macOS, Linux: `bash install.sh --uninstall "<project folder>"`, then the same with `--apply`.
- It deletes only files that are unchanged since the install (by the SHA-256 in `docs/era-mini-lite/installed.sha256`)
  and the skill links; lines `kept …` are files the user changed: leave them to the user. Never delete them yourself,
  never use a recursive delete on a link.
  Do not run it while another program is writing into the project (it checks, then deletes: a change in between is not
  seen). A folder the installer made is removed when it ends up empty, even if the user had an empty folder of that name
  before. A `stop` line means the record holds a line the installer never writes: nothing was deleted; tell the user.

---

# Cài ERA Mini Lite — các bước cho AI (bản tiếng Việt)

> Đọc file này đầu tiên khi người dùng nhờ "cài ERA Mini Lite". Làm đúng thứ tự. Lệch nhau thì bản tiếng Anh ở trên thắng.
> File này thuộc gói: script cài không chép nó vào dự án.

## 1. Chỗ để gói
Gói là thư mục đã giải nén, có `install.cmd`, `install.ps1`, `install.sh` nằm cạnh nhau. Cài xong vẫn giữ lại
để cài lại ở máy khác và để nâng cấp. Chỗ mặc định (không dấu cách để tránh lỗi đường dẫn):

| Hệ điều hành | Thư mục gói |
|---|---|
| Windows, có ổ `D:` | `D:\ERA-Mini-Lite` |
| Windows, không có `D:`, có ổ `E:` | `E:\ERA-Mini-Lite` |
| Windows, không có cả hai | `%USERPROFILE%\Downloads\ERA-Mini-Lite` |
| macOS, Linux | `~/ERA-Mini-Lite` |

- Chỉ dùng ổ là đĩa trong máy ghi được (không phải ổ CD/DVD hay khe thẻ nhớ trống).
- Thư mục đó đã có bản khác hoặc file khác: không ghi đè, không trộn. Báo người dùng có gì ở đó và hỏi làm sao.
- File zip phát hành thường có một thư mục trên cùng (ví dụ `era-mini-lite-1.0.5/`). Đảm bảo các file nằm
  thẳng trong thư mục gói, không lồng thêm một cấp. Trên Windows, `tar -xf <zip> -C <thư mục>` giải nén zip
  mà không cần script PowerShell.

## 2. Hỏi một lần trước khi ghi ra ngoài dự án
Trước khi ghi bất cứ gì ra ngoài thư mục dự án đang mở, nói rõ đường dẫn gói sẽ dùng và hỏi người dùng đồng ý
**một lần**. Người dùng chỉ chỗ khác thì dùng chỗ đó. Tải gói nằm trong lần đồng ý này; chỉ tải từ trang phát hành
người dùng đưa.

## 3. Hỏi cài vào dự án nào
Hỏi thư mục dự án. Mặc định: thư mục đang mở. Không bao giờ cài vào chính thư mục gói.

## 4. Chạy script cài: chạy thử trước
- Windows (chạy được trên Windows mặc định, không đổi cài đặt nào):
  1. `install.cmd --dry-run "<thư mục dự án>"` từ thư mục gói. Đưa kết quả cho người dùng xem.
  2. Rồi `install.cmd "<thư mục dự án>"`.
  Trong PowerShell gõ `.\install.cmd`. Chỉ dùng `install.ps1` nếu người dùng đã cho PowerShell chạy script.
- macOS, Linux: `bash install.sh --dry-run "<thư mục dự án>"`, đưa kết quả xem, rồi `bash install.sh "<thư mục dự án>"`.
- **Cấm** tắt hay lách lớp bảo vệ: không `Set-ExecutionPolicy`, không `-ExecutionPolicy Bypass`, không tự
  `Unblock-File` thay người dùng, không sửa registry, không tắt Smart App Control hay phần mềm diệt virus.
  Bị chặn thì dừng và báo người dùng, hoặc dùng cách chép tay trong `README.md`.
- Script không bao giờ ghi đè file (`skipped`). Các dòng in dưới `check` là để người dùng tự thêm vào
  `.gitignore` / `.gitattributes` của họ: đưa ra cho họ xem, không tự thêm khi chưa hỏi.

## 5. Kiểm
- Nhắc người dùng khởi động lại công cụ AI để nạp luật và hai skill.
- Sau khi khởi động lại, hỏi: "Where do markdown drafts go in this project?" (Nháp markdown để ở đâu?)
  Trả lời đúng là `_scratch/` (`AGENTS.md` mục 5, Luật 2).
- Báo lại thư mục gói, thư mục dự án và mọi dòng `warning` hoặc `error` của script cài.

## 6. Gỡ sau này
- Windows: người dùng có thể nhấp đúp `Go_ERA_Mini_Lite.cmd` (nút cài đi cặp là
  `Cai_ERA_Mini_Lite.cmd`). Với AI: `install.cmd --uninstall "<thư mục dự án>"`,
  đưa xem danh sách, người dùng đồng ý rồi mới `install.cmd --uninstall --apply "<thư mục dự án>"`.
  macOS, Linux: `bash install.sh --uninstall "<thư mục dự án>"`, rồi chạy lại kèm `--apply`.
- Nó chỉ xóa file còn y nguyên từ lúc cài (theo SHA-256 trong `docs/era-mini-lite/installed.sha256`) và liên kết skill;
  dòng `kept …` là file người dùng đã sửa: để người dùng quyết. Không tự xóa chúng, không xóa đệ quy trên liên kết.
  Không chạy khi có chương trình khác đang ghi vào dự án (nó kiểm rồi mới xóa: thay đổi xen giữa thì không thấy). Thư mục
  bộ cài đã tạo được xóa khi rỗng, kể cả khi người dùng vốn có thư mục rỗng cùng tên. Dòng `stop` nghĩa là sổ cài có dòng
  bộ cài không bao giờ ghi: chưa xóa gì; báo người dùng.
