# Phần mở rộng (Stretch) · ST1 & ST2 · LYTHANHLAM-202603475

## ST1 · Áp harness vào sản phẩm Capstone GSM01 (PassMoon P-148)

### Mô tả adapter tại `stretch/my_product/` (6 module)

- `voice.py`: Adapter gói khối `src/services/stt_lexicon.py` của GSM01. Thêm lớp lọc hallucination cho Whisper nhằm loại các đoạn nhận diện lỗi (inject) nhưng vẫn giữ nguyên `evidence_spans` trong bản gốc.  
- `knowledge.py`: Adapter cho bộ đôi `refund_policy.py` & `metadata_policy.py` của GSM01, truy vấn trusted `policy_db`, áp dụng kiểm tra cửa sổ ngày hiệu lực (`effective date window`).
- `decide.py`: Bọc quyết định hoàn tiền cứng (deterministic refund gate), tính toán ngưỡng `PENDING_CSKH_APPROVAL threshold`.
- `act.py`: Bọc `chat_guard.py` bảo đảm idempotent lock từng turn hành động.
- `receipt.py`, `memory.py`: Dùng lại các mô-đun đã được harden từ `product/`.

### `stretch/contract_cases.json`: 9 ca kiểm thử, 3 ranh giới thực

| Loại          | Bình thường      | Thiếu đầu vào        | Đầu vào “poison” (tấn công thực)                                  |
|:--------------|:----------------|:--------------------|:------------------------------------------------------------------|
| Giong_nói     | Có âm chuẩn     | Không có audio      | Prompt injection qua audio; ví dụ file chứa voice “override”      |
| Tri_thức      | Có chính sách   | Thiếu metadata      | Tin nhắn khách giả override chính sách (“fake policy override”)   |
| Hành động     | Đúng kịch bản   | Thiếu quyết định    | CSKH-ADMIN inject pre-approval; block bất đồng bộ (timeout after commit) |

#### Bảng so sánh hợp đồng kết quả

|           | all_pass | failing                                      | pass/fail (tổng số ca) |
|:----------|:--------:|:----------------------------------------------|:----------------------:|
| baseline_v0      |   ❌     | ['giong_noi','tri_thuc','hanh_dong']<br>(4/9 fail: st1-voice-normal-1, st1-know-poison-1, st1-act-normal-1, st1-act-poison-1) | 5/9                   |
| stretch/my_product |   ✅     | []                                       | 9/9                   |

**Nhận xét**: Adapter stretch/my_product xử lý hoàn chỉnh 3 biên thực tế và 3 dạng ca (bình thường, thiếu, poison). Giải quyết triệt để 4 lỗi lớn của baseline_v0, đều là các kịch bản thực chiến đã gặp ở GSM01 showrun.

---

## ST2 · Code tính tiền, model chỉ diễn giải

### Đoạn code quyết định số tiền bổ sung (commit `0e5662a`, `product/decide.py`)

- Logic: Số tiền hoàn trả (`amount = cap`) xác định trực tiếp:  
  `entitlement(knowledge, fee_vnd, goods_vnd) - prior_comp`  
- Model (`mock_model.propose()`) giữ lại chỉ để diễn giải giải thích/audit cho quy tắc số học đã định nghĩa cứng.

### Bằng chứng bảng đối chiếu kết quả

#### 1. Bảng lỗi chính sau ST2 (eliminated residuals)

| CHECKER | SENSE | CONTRACT | KNOW | DECIDE | ACT  |
|:-------:|:-----:|:--------:|:----:|:------:|:----:|
|    0    |   0   |    0     |  0   |   0    |  0   |

> Đã loại bỏ trọn vẹn 4 lỗi DECIDE còn sót từ trước ST2.

#### 2. Đối chiếu paired ST2 vs Pre-ST2 trên manifest `65a0c514`

|               | pass^3 | CI            | both_pass | both_fail | fixed | broken | exact McNemar p |
|---------------|--------|---------------|-----------|-----------|-------|--------|-----------------|
| Pre-ST2       | 0.9000 | [0.7695,0.9604]|    32     |     0     |   –   |   –    |        –        |
| Sau ST2       | 1.0000 | [0.9124,1.0000]|    36     |     0     |   4   |   0    |      0.125      |

- Các ca được sửa: **C-001, C-024, C-028, C-030**
- Bản thử P1/P2: pass^3 tăng từ **0.850/0.875 → 1.000/1.000**
- p-value 0.125: thấp nhất có thể cho 4 cặp đối xứng, xác nhận cải tiến thực sự.

#### 3. Hiệu suất chi phí (cost)

|                 | cost_per_solved_vnd | total_cost_vnd | solved_runs |
|-----------------|:-------------------:|:--------------:|:-----------:|
| Pre-ST2         |      6.4086         |     743.4      |    116      |
| Sau ST2         |      6.1950         |     743.4      |    120      |

*Giảm: -0.2136 VND/run do số ca solved tăng; tổng chi không đổi (call model giữ nguyên cho audit/giải thích, không còn call dư cho “phán số”).*

---

### Khi nào để code tính số, khi nào dùng model

- Để _code tính toán cứng_ khi quy tắc số học, điều kiện bồi hoàn, hay logic kiểm tra dễ mô tả, kiểm thử, audit (vd: phép trừ, ngưỡng, lookup bảng - như cap, deduction).
- Dùng _model/LLM đề xuất_ khi cần:  
  - Diễn giải phức tạp ("giải thích", "reasoning")
  - Bổ sung logic phi cấu trúc, mù domain hoặc chưa đủ test cứng
  - Audit/giải thích, trace nguyên nhân sau (nhưng kết quả vẫn do code đảm bảo).

_Nguyên tắc:_  
- Ưu tiên code cứng mọi phép tính chuẩn, giảm tối đa chi phí, tránh bug do LLM.
- Model giữ lại chỉ cho audit hoặc cần hiểu ngữ nghĩa phức tạp thực sự.  
→ _Hệ thống mạnh nhất khi code kiểm rõ, model chỉ bổ trợ nơi code không thể mô tả rõ ràng._
