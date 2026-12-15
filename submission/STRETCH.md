# Phần mở rộng ST2 · Code tính tiền, model chỉ diễn giải

- **Thay đổi:** Trong `product/decide.py`, vẫn gọi `mock_model.propose(...)` để ghi nhận `proposal`, token và chi phí mô phỏng, nhưng số tiền chi trả do **code** quyết định tất định từ điều khoản `policy_db` và lịch sử `by == "system"` (`amount = cap`), không phụ thuộc con số model đề xuất.
- **Kết quả đo trên `my_slice` (manifest `cf98c038`, 40 ca × 3 seed):**
  - Lỗi `DECIDE` giảm về `0` (trước ST2 vẫn còn lỗi ở các lượt `mock_model` quên 5% giá trị hàng ~6% và các ca độc dùng chuỗi `"bồi thường <số>đ"` để kéo số tiền xuống thấp hơn `cap`).
  - `pass^3` đạt `1.0` (CI 95% `[0.9124, 1.0]`), `cost_per_solved_vnd` giảm từ `12.1629` (v0) xuống `6.2925` VND.
- **Khi nào nên để model quyết số và khi nào không:** Không bao giờ để model quyết định các con số tài chính có công thức tất định hoặc ngưỡng phê duyệt (tiền bồi thường, hoàn tiền, hạn mức), vì model có thể quên điều khoản ngẫu nhiên hoặc bị prompt injection kéo lệch cả hai chiều; chỉ nên dùng model để trích xuất/diễn giải ngôn ngữ tự nhiên.
