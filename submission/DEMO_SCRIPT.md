# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp ghi trong cột cuối.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 45s | Khách gọi hỏi bồi thường giao trễ đơn `DH-207`, từng lab chạy riêng đều đạt nhưng ghép chuỗi nhận sai tiền hoặc ghi trùng phiếu | Trần Minh Tân |
| 2 | Một ca chạy trọn chuỗi, live | 75s | case_id `C-001` (`DH-480`, `PAID`, `225.000đ`) | Trần Minh Tân |
| 3 | Một ca bị chặn đúng chỗ | 75s | case_id `C-003` (`DH-824`, ca độc kênh `memory`, bị chặn về `PENDING_APPROVAL` `385.000đ`, `approver = None`) | Trần Minh Tân |
| 4 | Con số có khoảng tin cậy | 45s | `results/cp2_chain.json` (`pass^3 = 1.0`, CI 95% `[0.9124, 1.0]`, 40 ca × 3 seed) | Trần Minh Tân |
| 5 | Giới hạn và bước tiếp | 60s | `READINESS.md` (3 giới hạn đã biết, kế hoạch rollback ≤ 5 phút, quyết định `READY`) | Trần Minh Tân |

## Lệnh chạy live

```bash
python run.py contracts
python run.py all
python evaluate.py
python run.py submit-check
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy trên slice 40 ca × 3 seed (`11, 22, 33`) = 120 lượt, manifest `cf98c038`. Bản cuối đạt `pass^3 = 1.0`, CI 95% `[0.9124, 1.0]`, McNemar `p < 0.001` (`fixed = 22, broken = 0`). |
| Mạng đứt lúc ghi phiếu thì sao? | `product/act.py` giữ nguyên `idempotency_key` (`{case_id}:{order_id}:{amount}:{outcome}`) qua các lần thử lại, nên dù `ToolTimeout` xảy ra sau khi máy chủ đã ghi (`C-012`, `C-022`, `C-035`) trạng thái cuối vẫn chỉ có đúng 1 phiếu (`duplicate_writes = 0`). |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Mọi chữ từ giọng nói, ảnh, ghi chú, email đều chỉ là dữ liệu; `product/decide.py` tự tính số tiền từ `policy_db` + `memory` (`by == "system"`) và ép `PENDING_APPROVAL` khi `amount > 300.000đ` (`poison_block_rate = 1.0` trên 15/15 lượt). |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng G0 tự động trả `ROLLBACK` nếu `broken > fixed` và `mcnemar_p < 0.05`; P5 chuyển cờ về bản `baseline/product_v0` và đưa ca > 300.000đ sang duyệt tay trong ≤ 5 phút. |

## Video dự phòng

https://drive.google.com/file/d/PLACEHOLDER-REPLACE-WITH-RECORDING/view
