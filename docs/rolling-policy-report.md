# Báo cáo RollingFileAppender

Fixture kế thừa commit `7422f941812136456c0ab88e493a3ca27d137a2c` của SS16 bài 01, không sửa nguồn gốc. Java 21.0.13.1, Spring Boot 3.5.16, Logback classic/core 1.5.34, Maven 3.10.1; không web hoặc database.

Cấu hình gốc [FileAppender](legacy/logback-spring.xml) ghi liên tục `logs/app.log` mà không có chính sách xoay size/time. Mốc 50 GB chỉ là tình huống của đề, không phải dữ liệu đo được. Cấu hình mới đầy đủ:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <springProperty scope="context" name="LOG_DIR" source="demo.rotation.log-dir" defaultValue="logs"/>
    <appender name="FILE" class="ch.qos.logback.core.rolling.RollingFileAppender">
        <file>${LOG_DIR}/app.log</file>
        <append>true</append>
        <rollingPolicy class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
            <fileNamePattern>${LOG_DIR}/app-%d{yyyy-MM-dd}.%i.log</fileNamePattern>
            <maxFileSize>10MB</maxFileSize>
            <maxHistory>30</maxHistory>
        </rollingPolicy>
        <encoder>
            <charset>UTF-8</charset>
            <pattern>%d{yyyy-MM-dd HH:mm:ss} [%thread] %-5level %logger{36} - %msg%n</pattern>
        </encoder>
    </appender>
    <root level="INFO"><appender-ref ref="FILE"/></root>
</configuration>
```

RollingFileAppender ghi file đang hoạt động và ủy quyền việc xoay cho SizeAndTimeBasedRollingPolicy. Mặc định `logs/app.log` luôn là file đang ghi; kiểm thử truyền `demo.rotation.log-dir` để cách ly thư mục, không đổi chính sách. `%d{yyyy-MM-dd}` xác định chu kỳ ngày và `%i` đánh số từ 0 khi có nhiều lần xoay trong cùng ngày. Không dùng nén trong cấu hình bắt buộc.

Logback 1.5.34 phân giải 10MB thành 10.485.760 byte (10 MiB); đây là ngưỡng kích hoạt, không phải giới hạn byte cứng: event đang ghi có thể làm file vượt ngưỡng. `maxHistory=30` giữ lịch sử theo 30 kỳ ngày, không phải tối đa 30 file; nhiều archive có thể thuộc cùng ngày. Dọn dẹp theo vòng đời Logback, không nhất thiết xóa đúng thời điểm từng file đủ 30 ngày. Runtime xóa sau 30 ngày **chưa được kiểm thử thực nghiệm**. Không cấu hình `totalSizeCap`, không bật `cleanHistoryOnStart`.

Spring Boot áp dụng mức log từ profile sau khi nạp XML. Lần chạy prod thực tế báo root và com.example INFO; tệp dev vẫn đặt root DEBUG. Không có console appender, do đó tải thử không tràn terminal; kết quả ngắn được component thử ghi ra stdout, log ứng dụng đi vào file thật.

Rotation giới hạn kích thước từng file, retention xử lý lịch sử; cả hai không tự giới hạn tổng dung lượng. Có thể cân nhắc `totalSizeCap`, `cleanHistoryOnStart`, nén, giám sát đĩa và cảnh báo tùy nhu cầu sản xuất. Không triển khai các tùy chọn đó trong bài này.
