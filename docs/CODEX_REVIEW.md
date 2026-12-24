# Read-only review on Codex and Antigravity

> Claude Code has a read-only subagent: `.claude/agents/reviewer.md` (tools Read, Grep, Glob).
> Codex and Antigravity have no such subagent, so the reviewer is a **separate session** that only reads.

## Codex
1. Open a **new** Codex session in the project folder, with the sandbox set to read-only
   (for example `codex --sandbox read-only`, or choose the read-only mode in the app).
2. Paste the body of `.claude/agents/reviewer.md` (everything below the `---` header) as the first message,
   then the task: which commit or files to check, and the command output the maker produced.
3. In line 2 of the answer write: `Platform: Codex · Read-only by: sandbox read-only · Checked: <commit or files>`.
4. Copy the `VERDICT:` line and the findings into the managing AI's report.

## Antigravity
Antigravity cannot force a session to be read-only. Do the review in a new session with the same prompt as above,
and tell it not to edit files. Because nothing enforces read-only, add the label **NOT_INDEPENDENT** to the verdict,
e.g. `VERDICT: PASS_SCOPED (AGENTS.md sections 1–5, commit abc123) · NOT_INDEPENDENT`.

## Rule for every platform
- The session that did the work never reviews itself.
- If read-only cannot be enforced (no sandbox, no tool limit), the verdict carries `NOT_INDEPENDENT`.

---

# Kiểm chỉ đọc trên Codex và Antigravity (tiếng Việt)

> Claude Code có subagent chỉ đọc `.claude/agents/reviewer.md`. Codex và Antigravity không có, nên người kiểm là **một phiên riêng** chỉ đọc.

- **Codex:** mở phiên Codex **mới** trong thư mục dự án, sandbox chỉ đọc (ví dụ `codex --sandbox read-only`).
  Dán phần thân `reviewer.md` (dưới dòng `---`) làm tin nhắn đầu, rồi giao việc: commit/file cần kiểm và output lệnh của người làm.
  Dòng 2 ghi: `Platform: Codex · Read-only by: sandbox read-only · Checked: <commit hoặc file>`.
- **Antigravity:** không ép được chỉ đọc. Kiểm trong phiên mới với cùng lời dặn, dặn không sửa file,
  và gắn nhãn **NOT_INDEPENDENT** vào phán quyết.
- Mọi nền tảng: phiên làm việc không tự kiểm mình; không cưỡng chế được chỉ đọc thì phán quyết mang nhãn `NOT_INDEPENDENT`.
