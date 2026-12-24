# ERA Mini Lite — Luật dự án (bản tiếng Việt tham khảo)

> Bản này để người Việt đọc. AI nạp bản tiếng Anh `AGENTS.md` ở gốc dự án; hai bản lệch nhau thì bản tiếng Anh thắng.
> Một file luật viết cho Claude Code (qua `CLAUDE.md`), Codex và Antigravity; Codex và Antigravity được thiết kế để đọc `AGENTS.md`. Mọi đường dẫn tính từ gốc dự án.

Các vai trong file:
- **Chủ dự án** — người sở hữu dự án, quyết định cuối cùng.
- **AI quản lý** — phiên AI nói chuyện với chủ dự án, lập kế hoạch, giao việc, báo cáo.
- **Người kiểm** — một phiên AI hoặc subagent riêng, chỉ đọc, kiểm việc nó không làm.

## 1. Luật chung
1. **Bằng chứng trước.** Mọi kết luận kèm `File:Dòng` hoặc output lệnh thật. Nói rõ phần chưa kiểm.
2. **Báo cáo tiến độ** mở bằng: `Đã xong X / Đang làm … / Sắp làm Y, với các việc …`.
3. **Người làm không tự kiểm.** AI làm việc không tự đánh dấu đạt QC; người kiểm làm việc đó.
   Phán quyết luôn ghi phạm vi, ví dụ `PASS_SCOPED (test trong tests/api, commit abc123)`. Cấm "PASS" trơn.
   Không cho PASS_SCOPED nếu không trích được output lệnh của đúng commit được kiểm.
4. **Hỏi chủ dự án trước** khi: đăng hay đẩy bất cứ thứ gì lên mạng · xóa vĩnh viễn dữ liệu ·
   tốn tiền (gọi API trả phí, mua hay cài phần mềm) · động tới secret hoặc file `.env`.
   Ngoài các việc đó, AI quản lý tự quyết chuyện kỹ thuật: chọn cách tốt nhất, an toàn nhất và ghi lý do.
5. **Giữ kín bí mật.** Không đọc, in, commit file `.env`, khóa, token. Code chỉ dùng chúng qua biến môi trường.
6. **Sửa đúng chỗ.** Chỉ đổi phần việc cần. Không ghi đè cả file; giữ comment và code đang chạy tốt.
   Không để file rác. Dọn `_playground/`, `_scratch/` của mình trước khi đánh dấu xong.
   Rác không chắc của mình: không xóa, ghi vào báo cáo.
7. **Chế độ thảo luận.** Chủ dự án nói "không viết code, đang thảo luận" thì chỉ đọc, phân tích, đề xuất; không sửa file.

## 2. Nhịp làm việc
### 2.1 Xong một task
Task là một bước bên trong work package (mục 3). Làm đúng thứ tự:
1. Dọn các file `_playground/`, `_scratch/` mà task đó đã dùng.
2. Tick dòng của task trong `TASKS.md` (danh sách việc ở gốc dự án: mỗi task một dòng ô tick).
3. Commit khi xong mỗi work package (một work package = một commit, chỉ commit cục bộ): code, bằng chứng và dòng tick
   vào cùng một commit, để cây sạch ngay sau commit.

Rồi làm task sau ngay, không chờ chủ dự án. Chưa dọn thì chưa được tick.
Trong lúc làm một task, thử 2 cách khác nhau không đạt thì dừng, báo cả 2 cách kèm lỗi nguyên văn.
Chưa có hướng mới thì không thử cách thứ 3.

### 2.2 Xong một giai đoạn — chốt sổ
Làm đúng thứ tự:
1. **Dọn rác** do giai đoạn này tạo: `_playground/`, `_scratch/`, cache, server thử (kiểm cổng đã trống).
2. **Ghi sổ:** `TASKS.md`, 1 dòng changelog, hiệu chỉnh vào plan, và bản đồ dự án (`BLUEPRINT_TQ_<DuAn>.md`, lập từ `templates/BLUEPRINT_TQ.md`) nếu có.
3. **Commit cục bộ**, kèm các mục mới trong `IDEA_INBOX.md`. Không đẩy lên mạng.
4. **Báo chủ dự án**, kèm output `git status --short` và danh sách file `_playground/` / `_scratch/` đã dùng (phải rỗng hoặc đã xóa).

Khi đóng một giai đoạn hoặc giao ca, viết bàn giao theo `templates/HANDOFF.md` vào mục Handoff cuối `TASKS.md`.

Báo xong thì làm tiếp giai đoạn sau nếu plan đã duyệt. Chỉ dừng ở điểm "hỏi chủ dự án trước" (luật 1.4)
hoặc một luật dừng ở 2.1/2.2 (hỏng 2 cách trong một task, FAIL vòng thứ 3 ở cùng một mục).
Task plan ghi là chờ chủ dự án thì ghi vào dòng `Chủ dự án cần làm:`, làm task khác trước.
Người kiểm cho FAIL cùng một mục ở vòng rà thứ 3: dừng sửa, viết 5 dòng "vì sao vẫn FAIL", để chủ dự án quyết.

### 2.3 Hai dòng trạng thái cuối mỗi báo cáo tiến độ
Chỉ có hai trạng thái sổ. Đang chốt dở cũng ghi CHƯA CHỐT.
- `Sổ: ĐÃ CHỐT giai đoạn <tên> ở commit <mã>` hoặc `Sổ: CHƯA CHỐT giai đoạn <tên>, đang ở task <tên>`.
- `Chủ dự án cần làm: không cần gì` hoặc `Chủ dự án cần làm: <việc cụ thể>`.

(Bản tiếng Anh ghi hai dòng này là `Ledger:` và `Owner needs to:`.)

## 3. Chia việc nhỏ (kế hoạch 4 cấp)
| Cấp | Tên | Giới hạn |
|---|---|---|
| 1 | EPIC | Kế hoạch tổng 100–150 dòng: mục tiêu + 3–5 giai đoạn + điều kiện chuyển giai đoạn. Không ghi chi tiết hàm, biến. |
| 2 | STAGE | Độc lập, test được trọn vẹn, **tối đa 8 file**; trên 8 file thì tách stage A/B. Plan mỗi stage viết sau khi stage trước nghiệm thu. |
| 3 | WORK PACKAGE | 3–5 việc trong 1 lượt, **≤ 200 dòng diff**. Ước trên 150 thì tách ngay từ plan. Không nén dòng để lọt trần. |
| 4 | ATOMIC TASK | Sửa 1 hàm, biến hoặc schema, đúng chỗ của nó. |

Mỗi work package một commit, nên gỡ được bằng `git revert <commit>`.
Commit chốt sổ giai đoạn và commit đọc kho ý tạm là commit ghi sổ, nằm ngoài luật này.

## 4. Kho ý tạm và chống luật truyền miệng
- **Luật chủ dự án chốt trong chat** ghi ngay vào file chung (`AGENTS.md` hoặc file trong `docs/`) trong lượt đó.
  Ghi nhớ riêng của một nền tảng chỉ được trỏ tới file đó, không giữ luật.
- **Ý chưa chốt** (luật, tri thức, skill, tính năng) ghi vào `IDEA_INBOX.md` ở gốc dự án.
- Khuôn kho:
  - Dòng 1: `READ BY <YYYY-MM-DD> · LAST READ <YYYY-MM-DD> · CYCLE 2 days` (hạn đọc · lần đọc trước · chu kỳ).
  - Dòng 2: `PENDING <n> · OLDEST <mã> · ON HOLD <n>` (đang chờ · cũ nhất · treo).
  - Mỗi mục 1 dòng: `I-YYYYMMDD-HHMM-CL|CX|AG · loại · nội dung (≤ 3 câu) · nguồn File:Dòng · PENDING | ON HOLD(lý do)`
    (CL = Claude, CX = Codex, AG = Antigravity).
- Mở phiên đọc 2 dòng đầu. Quá `READ BY` mà còn mục chờ thì báo chủ dự án 1 dòng.
- Phiên nào cũng được thêm mục; mục mới vào commit kế tiếp (không bỏ ngỏ khi chốt sổ).
  AI quản lý đọc kho theo chu kỳ: làm xong hoặc bỏ thì xóa dòng, cập nhật 2 dòng đầu, commit. Trần khoảng 50 mục; mục treo quá 14 ngày thì chủ dự án chọn giữ hay bỏ.
- Hai luật mâu thuẫn: `AGENTS.md` thắng các file khác; cùng cấp thì luật mới hơn thắng.

## 5. Lưu file
- **Luật 1 — Làm ở đâu lưu ở đó.** Sửa skill hay tool nào thì mọi thứ của việc đó lưu trong thư mục của chính nó,
  dù phiên mở ở gốc dự án.
- **Luật 2 — Các loại file.**

  | Loại | Nơi lưu |
  |---|---|
  | Luật lõi | `AGENTS.md`, `CLAUDE.md`, `.gitattributes`, `.gitignore` |
  | Danh sách việc | `TASKS.md` — mỗi task một dòng ô tick |
  | Tài liệu cho người dùng dự án | `docs/` |
  | Khuôn | `templates/` |
  | Agent và skill của Claude | `.claude/` (ví dụ `.claude/agents/`, `.claude/skills/`) |
  | Skill | `skills/` — gói này kèm 2 skill: `skills/surgeon-editor/` (sửa đúng chỗ) và `skills/kiss-trimmer/` (cắt gọn code) |
  | Tài liệu giao chủ dự án | `reports/`, tên `YYYYMMDD_chu-de_loai.md`, thêm 1 dòng vào `reports/INDEX.md` |
  | Nháp markdown | `_scratch/` |
  | Thử code | `_playground/` — chạy đạt mới đưa vào chỗ chính thức |
  | Sao lưu | `backups/` |
  | Bí mật | `.env` — không bao giờ commit |

  Không để file khác ở gốc dự án, trừ `AGENTS.md`, `CLAUDE.md`, `README.md`, `LICENSE`, `NOTICE.md`, `CHANGELOG.md`, `TASKS.md`, `IDEA_INBOX.md`, `BLUEPRINT_TQ_*.md`,
  `.env` (không bao giờ commit) và `.git*`.
  Gói phát hành loại bỏ `reports/`, `_playground/`, `_scratch/`, `backups/`.
- **Luật 3 — Đường dẫn đầy đủ trong báo cáo.** Web ghi đủ URL; file ghi từ gốc ổ đĩa.
  Lưu xong báo: "Đã lưu tại thư mục `<đường dẫn đầy đủ>` · file `<tên>`". Báo cáo có tạo/sửa file phải kết bằng
  bảng **File đã lưu** ghi đường dẫn đầy đủ; thiếu thì báo cáo chưa đạt.
- **Luật 4 — Không ghi đường dẫn máy trong repo.** File luật, khuôn, sổ, code chỉ ghi đường tương đối từ gốc dự án.
  Đường tuyệt đối (ổ đĩa, thư mục người dùng) chỉ có trong lời báo ở chat và báo cáo trong `reports/`.
