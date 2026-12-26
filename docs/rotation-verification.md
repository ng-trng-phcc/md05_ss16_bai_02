# Xác minh xoay log

Lệnh, thời điểm, số event, đường dẫn cách ly và mã thoát được ghi trong [run-details.txt](evidence/run-details.txt). Ứng dụng thực sự chạy profile prod; thông tin appender và policy đang chạy có trong [execution-output.txt](evidence/execution-output.txt). Không có lỗi khởi tạo Logback. Workload là 30.000 event INFO, payload tổng hợp 1.024 byte/event; giới hạn chương trình ngăn tải vô hạn.

Các file được Logback tạo từ lần chạy ngày 2026-12-26:

```text
app-2026-12-26.0.log: 10486626 bytes (10.001 MiB); events=9338; first=1; last=9338
app-2026-12-26.1.log: 10486259 bytes (10.000 MiB); events=9330; first=9339; last=18668
app-2026-12-26.2.log: 10485796 bytes (10.000 MiB); events=9329; first=18669; last=27997
app.log: 2251372 bytes (2.147 MiB); events=2003; first=27998; last=30000
Total: 33710053 bytes
```

Mức vượt ngưỡng archive lần lượt 866, 499 và 36 byte so với 10.485.760 byte. Mỗi archive chứa event thực tế; file hoạt động chứa event 27998–30000, chứng minh tiếp tục ghi. Streaming parser kiểm tra thứ tự, số lượng, trùng, thiếu và ID ngoài phạm vi: 30.000 thu hồi, 30.000 duy nhất, thiếu 0, trùng 0, ngoài phạm vi 0. Xem [kết quả](evidence/verification-summary.txt), [hash](evidence/log-file-checksums.sha256) và [trích đoạn](evidence/archived-log-excerpts.txt); trích đoạn có rút ngắn payload, không phải toàn bộ log.

Policy đang chạy là SizeAndTimeBasedRollingPolicy, pattern theo ngày, maxHistory 30, cleanup-on-start false; status Logback xác nhận 10 MB. Kiểm thử đã xác minh cấu hình retention, **không xác minh thực nghiệm xóa sau 30 ngày**, và không giả lập qua thay đổi đồng hồ.
