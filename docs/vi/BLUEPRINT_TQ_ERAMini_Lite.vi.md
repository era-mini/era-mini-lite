# BLUEPRINT_TQ — ERA Mini Lite (bản tiếng Việt)

| Mục | Giá trị |
|---|---|
| Gói | ERA Mini Lite — luật, khuôn và hai skill cho AI viết code có kỷ luật |
| Phiên bản | 1.0.5 |
| Trạng thái | PHÁT HÀNH |
| Dùng với | Claude Code, Codex, Antigravity |
| Giấy phép | MIT (`LICENSE`, ghi công ở `NOTICE.md`) |
| Tên | TQ = tổng quan (bản đồ toàn gói) |

> Blueprint là bản đồ, không cấp quyền, không giữ luật riêng: lệch với `AGENTS.md` thì `AGENTS.md` đúng.
> Bản tiếng Anh: [`BLUEPRINT_TQ_ERAMini_Lite.md`](../../BLUEPRINT_TQ_ERAMini_Lite.md); hai bản lệch nhau thì bản tiếng Anh thắng. Thay đổi từng phiên bản: `CHANGELOG.md`.

## 0. Cách đọc
- Mục 1 nói Lite để làm gì. Mục 2 là cây thư mục: chỉ có một phút thì đọc mục này trước.
- Mục 3 cho thấy các phần nối nhau thế nào, mục 4 là một ngày làm việc, mục 5 là đường nâng cấp.
- Muốn có bản đồ như vậy cho dự án của bạn? Chép `templates/BLUEPRINT_TQ.md`.

## 1. Là gì, cho ai
- **Mục tiêu:** để trợ lý AI viết code làm việc như một đồng nghiệp cẩn thận: kết luận có bằng chứng, chia việc nhỏ,
  có người kiểm riêng chỉ đọc, xong việc repo sạch.
- **Cho ai:** lập trình viên làm một mình và nhóm nhỏ dùng Claude Code, Codex hoặc Antigravity trên dự án thật.
- **Phạm vi:** một file luật (`AGENTS.md`), danh sách việc, kho ý tạm, bốn khuôn, người kiểm chỉ đọc,
  hai skill và script cài tự tạo liên kết skill cho từng công cụ.
- **Không có:** server, dịch vụ trả phí, gọi mạng, sửa cấu hình chung của máy.
- **Cài vào đâu:** theo từng dự án, chỉ vào thư mục bạn chọn; không cài cho cả máy, không đổi cấu hình riêng của
  các công cụ. Thư mục gói chỉ để cất gói cho lần cài lại và nâng cấp. Máy chỉ có 1 hoặc 2 trong 3 công cụ thì phần
  của công cụ còn lại nằm yên. Chi tiết: mục "Cài vào đâu" trong `docs/vi/README.vi.md`.

## 2. Cây thư mục chuẩn
Gói khi tải về:
```text
era-mini-lite/
├── AGENTS.md                      luật dự án (AI nạp file này)
├── CLAUDE.md                      một dòng @AGENTS.md, để Claude Code nạp cùng bộ luật
├── README.md                      đọc đầu tiên
├── INSTALL_FOR_AI.md              các bước cho AI khi được nhờ cài Lite (nằm lại trong gói)
├── BLUEPRINT_TQ_ERAMini_Lite.md   bản đồ này
├── CHANGELOG.md                   mỗi phiên bản đổi gì
├── LICENSE                        MIT
├── NOTICE.md                      tên và ghi công
├── TASKS.md                       danh sách việc: mỗi việc một dòng ô tick, cuối có mục Bàn giao
├── IDEA_INBOX.md                  ý tưởng, luật chưa chốt
├── install.cmd                    script cài cho Windows (cmd.exe thuần, chạy được trên Windows mặc định)
├── Cai_ERA_Mini_Lite.cmd          Windows, nhấp đúp: cài vào một dự án (có hỏi trước)
├── Go_ERA_Mini_Lite.cmd           Windows, nhấp đúp: gỡ khỏi một dự án (có hỏi trước)
├── install.ps1                    script cài cho Windows PowerShell, khi đã cho chạy script
├── install.sh                     script cài cho macOS và Linux (bash)
├── .gitattributes                 xuống dòng: LF toàn bộ, riêng tệp .cmd là CRLF
├── .gitignore                     bí mật, nháp, code thử, liên kết skill
├── .claude/
│   └── agents/reviewer.md         người kiểm chỉ đọc cho Claude Code (Read, Grep, Glob)
├── docs/
│   ├── CODEX_REVIEW.md            cách kiểm tương tự trên Codex và Antigravity
│   └── vi/                        bản tiếng Việt: AGENTS, README, blueprint này
├── skills/                        bản thật duy nhất của mỗi skill
│   ├── surgeon-editor/            sửa đúng chỗ; script kiểm + 43 test
│   └── kiss-trimmer/              tỉa hàm dài, lồng sâu, code "dự phòng"
├── templates/
│   ├── REPORT.md                  báo cáo tiến độ
│   ├── HANDOFF.md                 bàn giao ca
│   ├── BUG_REPORT.md              báo lỗi bình dân
│   └── BLUEPRINT_TQ.md            bản đồ trống cho dự án của bạn
├── tests/                         test script cài: test_install.py (ps1, sh), test_install_cmd.py (cmd)
├── _playground/                   code thử (không vào git)
└── _scratch/                      nháp markdown (không vào git)
```

Dự án của bạn sau khi chạy script cài:
```text
du-an-cua-ban/
├── AGENTS.md  CLAUDE.md  TASKS.md  IDEA_INBOX.md
├── BLUEPRINT_TQ_<DuAn>.md         tùy chọn: bản đồ riêng, lập từ templates/BLUEPRINT_TQ.md
├── skills/surgeon-editor/  skills/kiss-trimmer/        file thật
├── .claude/skills/<skill>  → skills/<skill>            liên kết, cho Claude Code
├── .agents/skills/<skill>  → skills/<skill>            liên kết, cho Codex và Antigravity
├── .claude/agents/reviewer.md
├── docs/CODEX_REVIEW.md  docs/vi/AGENTS.vi.md
├── docs/era-mini-lite/LICENSE  docs/era-mini-lite/NOTICE.md
├── .gitignore  .gitattributes    giữ dòng của bạn; dòng thiếu được in ra
├── templates/
├── reports/                       tài liệu giao bạn, cần mới tạo
└── _playground/  _scratch/
```
Script cài không bao giờ ghi đè file bạn đã có; nó báo "skipped".
Liên kết tạo mới trên từng máy (Windows: junction; macOS, Linux: symlink tương đối),
nên clone dự án sang chỗ khác thì chạy lại script cài.

## 3. Các phần nối nhau
```mermaid
flowchart LR
  Owner[Bạn, chủ dự án] -->|giao việc, duyệt| AI[AI quản lý]
  AI -->|nạp| Rules[AGENTS.md]
  Claude[CLAUDE.md] -->|@AGENTS.md| Rules
  AI -->|lập kế hoạch, tick| Tasks[TASKS.md]
  AI -->|ý chưa chốt| Inbox[IDEA_INBOX.md]
  AI -->|dùng| Skills[skills/]
  Links[.claude/skills + .agents/skills] -->|liên kết tới| Skills
  AI -->|báo cáo theo| Tpl[templates/]
  Reviewer[Người kiểm chỉ đọc] -->|kiểm, cho PASS_SCOPED hoặc FAIL| AI
```
- Một file luật cho ba công cụ: Claude Code đọc qua `CLAUDE.md`, Codex và Antigravity đọc `AGENTS.md`.
- Mỗi skill một bản: thư mục của công cụ chỉ liên kết tới `skills/`, nên không bao giờ sinh bản lệch.
- Người làm không tự kiểm: người kiểm chỉ đọc (`.claude/agents/reviewer.md`, `docs/CODEX_REVIEW.md`).

## 4. Một ngày với Lite
1. Mở dự án bằng công cụ AI. Nó nạp `AGENTS.md` và đọc 2 dòng đầu `IDEA_INBOX.md`.
2. Bạn nói việc. AI lập kế hoạch: giai đoạn tối đa 8 file, gói việc tối đa 200 dòng diff.
3. Làm từng gói việc: code thử ở `_playground/`, nháp ở `_scratch/`, chạy đạt mới đưa vào file thật.
4. Xong mỗi gói việc: dọn rác, tick `TASKS.md`, một commit cục bộ.
5. Người kiểm đối chiếu output lệnh thật, cho phán quyết có phạm vi.
6. Cuối giai đoạn AI chốt sổ, báo cáo theo `templates/REPORT.md`, kết bằng hai dòng:
   trạng thái sổ và việc bạn cần làm (thường là không cần gì).
7. AI chỉ dừng hỏi bạn trước khi đẩy lên mạng, xóa vĩnh viễn, tốn tiền hoặc đụng bí mật.

## 5. Đường nâng cấp
Lite là điểm bắt đầu miễn phí của ERA Mini. Các bản lớn hơn có thêm skill, cắm/rút skill theo từng việc
và hội đồng kiểm đầy đủ hơn. Liên kết sẽ ghi vào đây khi phát hành.

## 6. Giới hạn đã biết
- Chưa kiểm trọn trên từng công cụ; dùng bước 3 "Bắt đầu nhanh" trong README để tự kiểm.
- Script cài đã thử trên Windows; macOS và Linux chưa thử.
- Hai skill viết bằng tiếng Việt; tên và lệnh bằng tiếng Anh.
