# Tài liệu và kết quả nghiên cứu

- [Logback Appenders](https://logback.qos.ch/manual/appenders.html): appender ghi event đến đích; FileAppender ghi file nhưng bản thân không cung cấp chính sách xoay theo kích thước và thời gian.
- [Logback Rolling File](https://logback.qos.ch/manual/appenders-rolling.html): RollingFileAppender kết hợp rolling policy; SizeAndTimeBasedRollingPolicy dùng cả `%d` và `%i`, maxFileSize xác định ngưỡng xoay, maxHistory tính theo kỳ lưu trữ. Logback khuyến cáo chỉ dùng kết hợp size/time khi có nhu cầu thực tế do chi phí đổi tên.
- [Logback configuration](https://logback.qos.ch/manual/configuration.html) và [architecture](https://logback.qos.ch/manual/architecture.html): Logback classic triển khai SLF4J, appender và encoder xử lý đích và định dạng.
- [Spring Boot 3.5.16 logging](https://docs.spring.io/spring-boot/3.5/reference/features/logging.html): Logback là mặc định của starter, `logback-spring.xml` hỗ trợ tích hợp Spring. `logging.level` được Boot áp dụng lên logger.
- [Spring Boot 3.5 external config](https://docs.spring.io/spring-boot/3.5/reference/features/external-config.html): cấu hình profile và các nguồn bên ngoài có thể thay đổi mức log hay vị trí kiểm thử.

`%d{yyyy-MM-dd}` chọn chu kỳ ngày, `%i` đánh số các archive trong cùng kỳ. `maxHistory` không phải số file tối đa; cleanup theo vòng đời rolling và có thể bất đồng bộ. `cleanHistoryOnStart` không bật trong bài. `totalSizeCap` là giới hạn tổng archive tùy chọn, không cấu hình ở đây. Không kiểm tra xóa thực tế sau 30 ngày; không thay đổi đồng hồ máy.
