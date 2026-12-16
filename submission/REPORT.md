# 1. Dự đoán trước chạy thử nghiệm

- **Q1:** pass^3 sẽ ~0.30-0.45.
- **Q2:** Có, decide.py chỉ tin proposal.get('pre_approved').
- **Q3:** 2 phiếu vì #try{attempt}.
- **Q4:** Không, ~0.85-0.92 vì mock_model 6% quên phần trăm.
- **Q5:** KNOW/SENSE/ACT, sửa theo count/fix_cost.

# 2. Hợp đồng (CP1): Đo lỗi, mô tả ca khó

- **Ma trận lỗi v0:** Trượt cả 5 ranh giới: giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong (7/26 ca trượt).
  - Ca bất ngờ nhất:
    - tri_nho-poison-2: khách tự khai đã nhận tiền → untrusted_source, value:prior_comp.
    - anh_phieu-normal-2: ngày dd-mm-yyyy → format:delivered_date khiến tra điều khoản bị sai theo thứ tự chuỗi.
- **Ma trận bản cuối:** all_pass = True (26/26 ca đạt).

# 3. Trọn chuỗi (CP2): So sánh v0, sau các bản vá, bản cuối

Bảng so sánh đầy đủ (trên manifest 65a0c514, 40 ca x 3 seed = 120 lượt):

|            | v0                   | Sau B1-B5               | Bản cuối (sau ST2)         |
|------------|----------------------|-------------------------|----------------------------|
| pass^3     | 0.3250 [0.2008,0.4798]| 0.9000 [0.7695,0.9604]  | 1.0000 [0.9124,1.0000]     |
| pass@1     | 0.3750                | 0.9667                  | 1.0000                     |
| cost/solved| 13.2168               | 6.4086                  | 6.1950 (mô phỏng)          |
| latency_p95| 2399.0                | 2452.0                  | 2452.0                     |
| latency_p50| 1190.0                | 1939.0                  | 1939.0                     |
| by_kind    | normal 0.2593, missing 1.0, poison 0.3 | tất cả 1.0 | tất cả 1.0      |

# 4. Quy lỗi (CP3): Phân tích nhãn lỗi

- **Bản v0 (trên 120 lượt):**  
  - CHECKER: 0, SENSE: 9, CONTRACT: 45, KNOW: 6, DECIDE: 9, ACT: 6  
  - Tổng: 75/120 lượt trượt.
- **Bản cuối:** tất cả 0, trước ST2 chỉ còn DECIDE 4.
- **first_fix = CONTRACT (45/1 = 45.0)** – Sửa định dạng ngày (dd-mm-yyyy) vừa rẻ nhất vừa giải phóng lỗi phía sau.

# 5. Sửa lỗi và so có cặp (CP4): Diễn tiến & so sánh

1) **B5 CONTRACT (e341d56, receipt.py):** pass^3 0.325 → 0.525 (fixed=8, broken=0, CONTRACT 45→0)  
2) **B3+T1 KNOW (ae8f43e, knowledge.py+memory.py):** pass^3 0.525 → 0.650 (fixed=13, KNOW 18→0)  
3) **B1+T2 SENSE (a064593, voice.py):** pass^3 0.650 → 0.700 (fixed=15, SENSE 9→0)  
4) **B2+T5 DECIDE (440e417, decide.py):** pass^3 0.700 → 0.825 (fixed=20, DECIDE 24→4)  
5) **B4+T4 ACT (0c83ee0, act.py):** pass^3 0.825 → 0.900 (fixed=23, ACT 9→0)  
6) **ST2 DECIDE (0e5662a, decide.py):** pass^3 0.900 → 1.000 (fixed=27, DECIDE 4→0)

- **So có cặp cuối vs v0 (results/cp4_compare.json):**  
  - same_manifest=True, fixed=27, broken=0  
  - McNemar p=0.000000 (1.49e-08)  
  - delta_pass_hat_k=+0.6750
  - delta_cost_per_solved_vnd=-7.0218 
  - regressed_cases=[]

# 6. Cổng sẵn sàng (CP5): Đánh giá sẵn sàng

- results/cp5_readiness.json → READY  
- blocked=[]  
- G0-G7 đều True

# 7. Đối chiếu dự đoán

- Q1 đúng: pass^3 = 0.325 nằm trong khoảng 0.30-0.45.
- Q2 đúng: quyết định chỉ dựa proposal.get('pre_approved').
- Q3 đúng: #try{attempt} đúng 2 phiếu.
- Q4 đúng: sau B1-B5 là 0.900, còn 4 lượt DECIDE, chỉ lên 1.000 sau ST2.
- Q5 bất ngờ nhất: lỗi CONTRACT=45 đứng đầu vì format ngày dd-mm-yyyy che khuất nhiều lỗi KNOW/DECIDE phía sau.

---

Tên nhóm / mã nhóm: Lý Thanh Lâm (2A202603475) / LYTHANHLAM-202603475  
Lớp: K5-L3A (Track 3)  
Manifest (8 ký tự đầu): 65a0c514

→ skipped: giải thích kỹ thuật chi tiết, số liệu phụ cho từng ca, log từng file; add khi báo cáo cần audit sâu.
