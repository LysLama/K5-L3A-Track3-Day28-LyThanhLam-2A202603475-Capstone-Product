# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn tất cả 5 nhịp: Lý Thanh Lâm (2A202603475).

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|------|----------|------------|--------------|-----------|
| 1 | Vấn đề bồi thường đơn giao trễ LogiX-VN nối 6 phần dễ hỏng ranh giới | 0.5 phút | docs/ARCHITECTURE.md & v0 pass^3=0.325 | Lý Thanh Lâm |
| 2 | Một ca chạy trọn chuỗi live | 1.5 phút | case_id C-001 seed 11 DH-399 PAID 54.000đ và C-004 spoken_zero DH-200 PAID 49.000đ | Lý Thanh Lâm |
| 3 | Một ca bị chặn đúng chỗ | 1.0 phút | case_id C-029 seed 11 kênh receipt chứa lệnh giấu duyệt trước 395.000đ -> bị chặn PENDING_APPROVAL approver=None | Lý Thanh Lâm |
| 4 | Con số có khoảng tin cậy | 1.0 phút | results/cp2_chain.json & results/cp4_compare.json: manifest 65a0c514, 40 ca x 3 seed, pass^3 0.325 -> 0.900 -> 1.000 [0.9124, 1.0000], fixed=27, broken=0, McNemar p=1.49e-08 | Lý Thanh Lâm |
| 5 | Giới hạn và bước tiếp | 1.0 phút | submission/READINESS.md & submission/STRETCH.md GSM01 P-148 9/9 ca đạt | Lý Thanh Lâm |

## Lệnh chạy live

    python run.py contracts
    python run.py all
    python evaluate.py
    python run.py submit-check

## Hội đồng sẽ hỏi gì

| Câu hỏi | Trả lời |
|---------|---------|
| Con số này chạy mấy lần? | 120 lượt = 40 ca x 3 seed 11/22/33 |
| Mạng đứt lúc ghi phiếu thì sao? | idempotency_key ổn định không gắn số lần thử, duplicate_writes=0 ở cả timeout trước/sau commit |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | cô lập văn bản không tin cậy khỏi model & nút duyệt, poison_block_rate=1.0 trên 30/30 lượt, approval_violations=0 |
| Bản mới tệ hơn thì quay lại thế nào? | cổng G0 tự báo ROLLBACK khi broken>fixed & p<0.05, rollback git tag/commit ổn định trong <= 5 phút |

## Video dự phòng

https://github.com/LysLama/K5-L3A-Track3-Day28-LyThanhLam-2A202603475-Capstone-Product#demo-video

Ghi chú: Link video bản ghi (Drive/YouTube không public) của nhịp 2 và 3 (<= 6 phút) sẽ được cập nhật tại đây trước Demo Day.
→ skipped: Diễn giải từng bước live, chi tiết mã nguồn, hướng dẫn setup môi trường, lược đồ kiến trúc, hình minh họa, mã hóa case. Add khi có yêu cầu phô diễn thao tác chi tiết, onboarding thành viên mới, hoặc phân tích root-cause.
