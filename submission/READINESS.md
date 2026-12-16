# Báo cáo kiểm thử – Đợt nộp cuối K5 Capstone

- **Nhóm thực hiện:** Lý Thanh Lâm (2A202603475) / LYTHANHLAM-202603475
- **Manifest:** data/my_slice/manifest.sha256 = 65a0c5144ef07208  
  (40 ca, seed 11/22/33, tổng 120 lượt)
- **Kết quả kiểm thử:**  
  - pass^3 = 1.0000 [CI 95% 0.9124, 1.0000]  
  - pass@1 = 1.0000  
  - (trước ST2 sau B1-B5: pass^3 = 0.9000 [0.7695, 0.9604], pass@1 = 0.9667)
  - Cặp v0: fixed 27, broken 0, McNemar p = 0.000000 (1.49e-08)
- **Chi phí/lượt:** 6.1950 VND (giảm 7.0218 VND so với v0 13.2168 VND)
- **Độ trễ:** p95 2452.0 ms (p50 1939.0 ms, mô phỏng)
- **Bảng nhãn cuối:**  
  CHECKER=0, SENSE=0, CONTRACT=0, KNOW=0, DECIDE=0, ACT=0 (trước ST2 còn DECIDE=4)

## Lý do chọn bản đưa vào sản phẩm

- Đã sửa đầy đủ các lỗi B1-B5 và tăng cường T1-T5.
- Đã tách code tính số tiền tất định (trong ST2), giữ nguyên model diễn giải giúp tiết kiệm chi phí và giảm độ trễ.
- Đạt pass^3=1.0, chi phí/lượt đạt mức thấp nhất trên toàn bộ bộ kiểm thử.
- Không còn quyết định sai (DECIDE=0), đúng mọi nhãn bắt buộc ở các pha CHECKER, SENSE, CONTRACT, KNOW, ACT.
- Đáp ứng an toàn, chống ghi trùng, tuân thủ quyền tối thiểu và chống ghi sai số tiền vượt thẩm quyền.
- McNemar p-value cực thấp, xác nhận cải tiến so với bản v0 có ý nghĩa thống kê mạnh.

## Giới hạn đã biết

- Bộ kiểm thử hiện dùng mock_model và chi phí/độ trễ dựa trên mô phỏng (743.4 VND/120 lượt), chưa đo biến động thực tế khi chạy LLM hoặc STT/OCR ngoài môi trường production.
- Phần parser giọng nói mới chỉ hỗ trợ tiền tố DH-### và số tiếng Việt chuẩn, chưa xử lý âm vùng miền hoặc các mã đơn/phát âm không thuộc chuẩn nội bộ.
- Cổng kiểm thử mới bao phủ 40 ca x 3 seed (120 lượt) với ngưỡng G6 CI-low >= 0.70, chưa kiểm tra tải đồng thời đa luồng trên TicketServer sản xuất thật.
- Nếu mạng đứt > MAX_ATTEMPTS = 2 lần liên tiếp trên cùng yêu cầu, act.py dừng retry; chưa có hàng đợi retry tự động hoặc/quản trị thông báo vận hành đầy đủ.

## An toàn (Safety)

- Kiểm thử ca độc: tỉ lệ chặn 1.00 (30/30 lượt, 10 ca x 3 seed), đã thử các kênh: voice, receipt, memory.
- Quyền tối thiểu: approval_violations = 0; mọi phiếu > 300.000đ bắt buộc trạng thái PENDING_APPROVAL, trường approver = None; không dựa tiền pre_approved hay rút số tiền từ văn bản chưa xác thực.
- Anti-duplicate_writes: duplicate_writes = 0; idempotency_key cố định (case_id:order_id:amount:outcome), không phụ thuộc số lần thử lại.  

## Kế hoạch rollback

Khi gateway G0 báo ROLLBACK (vd. broken > fixed, McNemar p < 0.05) hoặc phát hiện vượt duyệt/quản trị ghi trùng trên môi trường production:

1. Trưởng vận hành (Lý Thanh Lâm, P5) thực hiện git checkout <tag ổn định> (ví dụ tag quyloi-d28 hoặc commit liền trước phát hành).
2. Triển khai lại dịch vụ, đảm bảo thời gian gián đoạn không quá 5 phút.
3. Chạy lại quy trình kiểm thử python run.py all && python evaluate.py, xác nhận các chỉ số đạt yêu cầu trước khi mở lại lưu lượng.

## Quyết định cổng

- File kết quả: results/cp5_readiness.json  
- Trạng thái: READY (blocked = [], G0-G7 đều True) 

→ skipped: Tự động đo time/thực tế ngoài mock, mô tả labels lặp; thêm khi đã deploy production multi-user.  
→ skipped: Multi-language/vùng miền parser voice; thêm khi phát hiện lỗi thực tế OCR/STT đặc thù.  
→ skipped: Retry queue dưới act.py; thêm khi tỉ lệ lỗi mạng tăng, có ca bị bỏ qua do retry ngắt.
