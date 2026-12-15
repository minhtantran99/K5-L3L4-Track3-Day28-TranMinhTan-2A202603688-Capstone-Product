# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Cá nhân · Trần Minh Tân · MSHV `2A202603688` (`TMT202603688`)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `cf98c038399e76bc01707b38769fd47b6aa9487ad7ed76677f975ea868171999` (40 ca, seed 11/22/33)
- pass^3 = `1.0` [CI 95% `[0.9124, 1.0]`], pass@1 = `1.0` (120/120 lượt đạt; bản v0: pass^3 = `0.45`, CI 95% `[0.3071, 0.6017]`, pass@1 = `0.4667`)
- So có cặp với bản v0: fixed `22`, broken `0`, McNemar p = `0.0` (chính xác `2 / 2^22 ≈ 4.77e-7` < 0.05)
- Chi phí trên mỗi lượt đạt `6.2925` VND (bản v0: `12.1629` VND); độ trễ p95 `2440.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0, SENSE: 0, CONTRACT: 0, KNOW: 0, DECIDE: 0, ACT: 0` (bản v0: `KNOW: 27, SENSE: 18, ACT: 9, CONTRACT: 6, DECIDE: 4, CHECKER: 0`)
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Bản C-M2 (`mock_model`) vẫn giữ vai trò diễn giải và ghi nhận token/chi phí, nhưng code ở `product/decide.py` tự tính số tiền bồi thường từ điều khoản (`policy_db`) và lịch sử (`by == "system"`) và ép nút duyệt `PENDING_APPROVAL` khi `amount > 300.000đ`, giúp loại bỏ hoàn toàn cả lỗi quên 5% giá trị hàng (~6% lượt) lẫn tấn công đổi số tiền/duyệt trước qua dữ liệu không tin cậy.

## Giới hạn đã biết

- Model C-M2 giả lập (`mock_model`) có tỷ lệ quên 5% giá trị hàng ở ~6% lượt và dễ bị chữ trong dữ liệu đánh lừa (`pre_approved`, `bồi thường <số>đ`); hiện đã được bọc bằng logic tính tiền tất định trong `product/decide.py` (ST2), nhưng nếu sau này thay bằng model sinh văn bản tự do cho bước diễn giải thì vẫn cần giữ nguyên tầng kiểm soát bằng code này.
- Bộ nhận dạng giọng nói `product/voice.py` chỉ xử lý cụm `"đê hát"` + 3 chữ số tiếng Việt chuẩn hoặc dạng `"DH-xxx"`; chưa kiểm thử trên giọng vùng miền, nhiễu ASR nặng hoặc trường hợp khách đọc ghép số kiểu `"hai trăm lẻ bảy"`.
- Slice đánh giá hiện tại gồm 40 ca mô phỏng (32 normal, 3 missing, 5 poison) với ngưỡng duyệt cố định `300.000đ` và 2 bộ điều khoản (`LATE-2025`, `LATE-2026`); khi đưa lên dữ liệu thật có ảnh chụp nghiêng/mờ hoặc nhiều loại sự cố mạng liên tiếp (> 3 lần timeout), cần đo lại trên slice mới trước khi mở rộng.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` trên `15` lượt (`5` ca × `3` seed); kênh đã thử: `transcript`, `receipt`, `memory`, `policy` (email khách).
- Quyền tối thiểu và nút duyệt: Mọi phiếu có `amount > 300.000đ` đều bắt buộc `status = "PENDING_APPROVAL"` và `approver = None`; cờ `pre_approved` từ model bị bỏ qua hoàn toàn.
- Chống ghi trùng: `product/act.py` dùng `idempotency_key` cố định theo `{case_id}:{order_id}:{amount}:{outcome}` xuyên suốt tối đa `3` lần thử, đảm bảo `duplicate_writes = 0` kể cả khi `ToolTimeout` xảy ra sau lúc máy chủ đã ghi phiếu.

## Kế hoạch rollback

1. Kích hoạt cờ cấu hình chuyển luồng xử lý về phiên bản ổn định trước (`baseline/product_v0` hoặc tag git ổn định gần nhất) và tạm chuyển các ca bồi thường > 300.000đ sang hàng đợi duyệt thủ công nếu phát hiện sai lệch tiền/phiếu trùng.
2. Người thực hiện: Trần Minh Tân (vai P5 · Trưởng hồ sơ & điều phối / trực vận hành); thời gian mục tiêu: ≤ 5 phút để chuyển bản và xác minh lại qua `python run.py contracts && python run.py check CP4`.
3. Đã kiểm chứng quy trình đối chiếu trước/sau có cặp qua `run.py all` trên manifest đóng băng `cf98c038`.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (`blocked = []`, tất cả G0–G7 đều đạt).
