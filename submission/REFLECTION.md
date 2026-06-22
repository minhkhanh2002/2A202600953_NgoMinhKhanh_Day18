# Reflection — Lakehouse Anti-Patterns

Trong 5 anti-patterns của Data Lakehouse, đội ngũ của chúng tôi dễ mắc phải sai lầm **"Bỏ qua OPTIMIZE dẫn đến small-file problem"** (Anti-pattern #3) nhất.

### Nguyên nhân:
Hệ thống nhận dữ liệu dạng streaming liên tục (như log cuộc gọi LLM trong bài lab). Nếu ghi trực tiếp vào Delta Lake mà không có cơ chế tự động chạy gom file (`OPTIMIZE` định kỳ), hàng triệu file Parquet dung lượng nhỏ (vài KB đến vài MB) sẽ được tạo ra. Việc này làm tăng lượng metadata trong transaction log (`_delta_log/`), làm chậm đáng kể quá trình query do engine phải mở/đóng file quá nhiều lần và vô hiệu hóa tính năng Z-order/file skipping (bởi Z-order chỉ phát huy hiệu quả khi có nhiều dòng dữ liệu tập trung trong một số file lớn vừa phải thay vì trải rộng trên quá nhiều file nhỏ).

### Giải pháp khắc phục:
Chúng tôi cần thiết lập một cron job tự động chạy `OPTIMIZE` hàng đêm (hoặc sử dụng auto-compaction nếu dùng managed catalogs) để gom các file nhỏ về kích thước tối ưu (từ 128 MB đến 1 GB) và duy trì hiệu năng truy vấn ổn định.
