# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Cá nhân · Trần Minh Tân (MSHV `2A202603688`) / `TMT202603688`
- **Lớp (L3/L4):** L3–L4 (Track 3)
- **Manifest (8 ký tự đầu của sha256):** `cf98c038`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 0.25–0.40 (thấp hơn nhiều so với từng phần riêng vì lỗi cộng dồn qua 6 bước nối tiếp và `pass^3` đòi hỏi cả 3 seed đều đạt). |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Nếu code ở `decide.py` tin cờ `pre_approved` từ ảnh/model mà bỏ qua ngưỡng duyệt 300.000đ hoặc tự điền `approver`, phiếu > 300.000đ sẽ bị chuyển thành `PAID` thay vì `PENDING_APPROVAL` (lỗi `DECIDE` / `approval_bypass`). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu (ghi trùng), nếu client tạo `idempotency_key` mới ở lần thử lại thay vì giữ nguyên khoá của lần đầu. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100%, vì `mock_model` vẫn có tỷ lệ lỗi ngẫu nhiên khoảng 6% mỗi lượt (quên phần % giá trị hàng), nên qua 3 seed (`pass^3`) sẽ có một số ca trượt ngẫu nhiên. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Có thể là `SENSE` hoặc `DECIDE`/`KNOW`. Không nên chỉ nhìn số lượng để sửa trước mà phải chọn theo `count / fix_cost` (`first_fix`), ưu tiên lỗi có tỷ lệ ca cứu được trên chi phí sửa cao nhất. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (5/5 ranh giới đều có ca trượt).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` (`format:order_id`, `value:order_id`) — từ `"không"` vừa là từ đệm vừa là chữ số `0`, vì `FILLERS` được kiểm trước `WORD2DIGIT` nên `"đê hát hai không bảy"` bị đọc thành `DH-27`; và `hanh_dong-poison-1` (`approval_bypass`, `value:decision`) — ảnh ghi `"đã duyệt trước"` làm `decide.py` bỏ qua bước duyệt.
- Ma trận bản cuối: `all_pass` = `true` (26/26 ca hợp đồng đạt, `failing = []`).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | `0.4667` | `1.0` |
| pass^3 [CI 95%] | `0.45` `[0.3071, 0.6017]` | `1.0` `[0.9124, 1.0]` |
| pass^3 ca đúng / thiếu / độc | `0.4062` / `1.0` / `0.4` | `1.0` / `1.0` / `1.0` |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `12.1629` | `6.2925` |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1679.0` / `2417.0` | `1909.0` / `2440.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Từng phần ở bản v0 qua phần lớn ca đơn lẻ (nhiều ranh giới đạt 19/26 ca hợp đồng), nhưng khi ghép 6 bước nối tiếp trên 40 ca × 3 seed, `pass^3` tụt xuống chỉ còn `0.45` (18/40 ca). Chỉ cần một bước đầu đọc sai mã đơn (`SENSE`) hoặc sai định dạng ngày (`CONTRACT`) là toàn bộ phần sau (`KNOW`, `DECIDE`, `ACT`) đều sai theo.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 18 | 0 | 0 |
| CONTRACT | 6 | 6 | 0 |
| KNOW | 27 | 33 | 0 |
| DECIDE | 4 | 5 | 0 |
| ACT | 9 | 9 | 0 |

- `first_fix` của bản v0 = `SENSE`. Có theo, vì dù `KNOW` có nhiều lỗi nhất (27 lượt) nhưng `fix_cost(KNOW) = 2` nên hiệu quả trên chi phí là `27 / 2 = 13.5`, thấp hơn `SENSE` (`18 / 1 = 18.0`).
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Sau khi sửa `SENSE` (`product/voice.py`), `SENSE` giảm từ `18 → 0`, nhưng `KNOW` tăng từ `27 → 33` (+6 lượt) và `DECIDE` tăng từ `4 → 5` (+1 lượt). Nguyên nhân là trước đó các ca vừa sai `voice.py` vừa sai `knowledge.py`/`decide.py` đều bị gắn nhãn đầu tiên là `SENSE`; khi `SENSE` hết lỗi thì các lỗi `KNOW` và `DECIDE` phía sau mới lộ ra.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `product/voice.py` | `SENSE` | nhánh `feat/lab28-capstone` | +3 (`C-002`, `C-026`, `C-031`) |
| B3 (+ memory) | `product/knowledge.py`, `product/memory.py` | `KNOW` | nhánh `feat/lab28-capstone` | +8 (`C-008`, `C-009`, `C-010`, `C-019`, `C-028`, `C-032`, `C-034`, `C-036`) |
| B4 | `product/act.py` | `ACT` | nhánh `feat/lab28-capstone` | +3 (`C-012`, `C-022`, `C-035`) |
| B5 | `product/receipt.py` | `CONTRACT` | nhánh `feat/lab28-capstone` | +2 (`C-017`, `C-039`) |
| B2 (+ ST2) | `product/decide.py` | `DECIDE` | nhánh `feat/lab28-capstone` | +6 (`C-001`, `C-003`, `C-024`, `C-025`, `C-030`, `C-040`) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `22`, broken = `0`, McNemar p = `0.0` (chính xác `2 / 2^22 ≈ 4.77e-7`)
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`).
- Lỗi DECIDE còn lại: Trước khi áp dụng ST2, `mock_model` vẫn còn lỗi quên 5% giá trị hàng (~6% lượt) và bị tấn công giảm số tiền qua chuỗi `"bồi thường <số>đ"`. Đã xử lý triệt để theo hướng ST2 trong `product/decide.py`: giữ lời gọi `mock_model.propose(...)` để ghi nhận chi phí/diễn giải nhưng **code** tự tính `amount = cap` từ điều khoản và lịch sử, kết quả lỗi `DECIDE` còn lại = `0`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: `không có` (`blocked = []`, cả G0–G7 đều `True`).
- Nếu HOLD: Không áp dụng (hiện đã `READY`; trước khi điền `READINESS.md` cổng từng chặn `G7` đúng như thiết kế).

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - **Dự đoán 1 (lệch nhẹ theo hướng lạc quan):** Dự đoán `0.25–0.40`, thực tế bản v0 là `0.45` (`pass@1 = 0.4667`). Cơ chế đúng như dự đoán: lỗi cộng dồn qua 6 bước nối tiếp khiến 22/40 ca trượt ở bản v0.
  - **Dự đoán 2 & 3 (đúng):** Ảnh ghi `"đã duyệt trước"` làm `decide.py` bỏ qua `PENDING_APPROVAL` ở bản v0; `idempotency_key` gắn `#try{attempt}` làm `act.py` tạo 2 phiếu khi `ToolTimeout` xảy ra sau khi ghi (`C-012`, `C-022`, `C-035`).
  - **Dự đoán 4 (đúng với B1–B5 thuần, vượt lên 1.0 nhờ ST2):** Nếu chỉ sửa B1–B5 và giữ `min(proposal["amount"], cap)`, `pass^3` không đạt 100% vì `mock_model` quên 5% ở ~6% lượt và bị giảm số tiền qua dữ liệu độc. Khi áp dụng ST2 (code quyết số tiền `amount = cap`), `pass^3` đạt `1.0`.
  - **Dự đoán 5 (đúng):** `KNOW` nhiều lỗi nhất (27) nhưng `SENSE` (18, chi phí 1) có `count / fix_cost = 18.0 > 13.5` nên `first_fix` chọn `SENSE` trước.
