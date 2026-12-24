# Template — Bug report in plain words

> English first, Vietnamese below. Use it when the AI reports a bug to the project owner.
> No code in the report. Always 4 parts, in this order. The owner picks the fix.

## English

```text
### BUG — <short name>
- Where: <which file> · <which place on the screen or which command shows it>
- What happens: <the flow in everyday words, with a simple real-life comparison>
- Which variable: <variable name> — <what it means> — <what it is used for>
- Ways to fix: 1) <option> — good … / bad … · 2) <option> — good … / bad … → owner chooses
```

Example:
```text
### BUG — total price shows 0
- Where: src/cart.py · the "Total" box on the checkout page
- What happens: like a cashier who adds up the basket before you put the items in it — the sum runs too early.
- Which variable: cart_total — the basket's total price — shown in the "Total" box
- Ways to fix: 1) add up after each item is added — good: always right / bad: a little slower ·
  2) add up once when the page opens — good: fast / bad: wrong if items change → owner chooses
```

## Tiếng Việt

```text
### BÁO LỖI — <tên lỗi ngắn>
- Ở đâu: <file nào> · <chỗ nào trên màn hình hoặc lệnh nào thấy lỗi>
- Chuyện gì: <luồng chạy kể bằng lời thường, có ví von đời thường>
- Biến nào: <tên biến> — <nghĩa> — <dùng để làm gì>
- Hướng sửa: 1) <hướng> — lợi … / hại … · 2) <hướng> — lợi … / hại … → chủ dự án chọn
```

Không viết code trong lời báo; đủ 4 phần, đúng thứ tự.
