# Session 16 — Bài 02: Xoay log theo ngày và kích thước

Ứng dụng giáo dục Spring Boot non-web kế thừa fixture của bài 01 tại commit `7422f941812136456c0ab88e493a3ca27d137a2c`; dự án bài 01 được giữ nguyên. FileAppender ban đầu ghi liên tục `app.log` mà không xoay size/time; 50 GB là tình huống của đề, không phải dữ liệu thực nghiệm.

```xml
<configuration>
    <appender name="FILE"
              class="ch.qos.logback.core.FileAppender">
        <file>logs/app.log</file>

        <encoder>
            <pattern>%d{yyyy-MM-dd HH:mm:ss} [%thread] %-5level %logger{36} - %msg%n</pattern>
        </encoder>
    </appender>

    <root level="INFO">
        <appender-ref ref="FILE" />
    </root>
</configuration>
```

Cấu hình thay thế đầy đủ:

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

```text
Spring Boot application
          |
      SLF4J / Logback
          |
    RollingFileAppender
          |
       app.log
          |
    Size or date rollover
          |
          +-- app-YYYY-MM-DD.0.log
          +-- app-YYYY-MM-DD.1.log
          +-- app-YYYY-MM-DD.2.log
          |
     Retention: 30 daily periods
```

`%d{yyyy-MM-dd}` quy định kỳ ngày, `%i` phân biệt archive trong cùng ngày. `maxFileSize=10MB` là ngưỡng xoay 10.485.760 byte, không phải giới hạn tuyệt đối từng byte. `maxHistory=30` là 30 kỳ ngày, không phải 30 file. Xoay và lưu giữ là hai việc khác nhau; cấu hình này không giới hạn tổng dung lượng. Việc dọn archive theo vòng đời Logback, chưa được kiểm chứng thực tế qua 30 ngày.

Lần chạy prod thực tế tạo 30.000 event tổng hợp bằng SLF4J, không thiếu/trùng, ghi tiếp đến event 30000 sau khi xoay. Mức runtime root và com.example là INFO. Các file đo được:

```text
app-2026-12-26.0.log: 10486626 bytes (10.001 MiB); events=9338; first=1; last=9338
app-2026-12-26.1.log: 10486259 bytes (10.000 MiB); events=9330; first=9339; last=18668
app-2026-12-26.2.log: 10485796 bytes (10.000 MiB); events=9329; first=18669; last=27997
app.log: 2251372 bytes (2.147 MiB); events=2003; first=27998; last=30000
Total: 33710053 bytes
```

```bash
mvn clean package
scripts/verify-rolling-logs.sh
```

Script tạo thư mục riêng trong `logs/` và thực thi workload giới hạn; log đầy đủ giữ tại máy, không commit. Chạy bình thường `java -jar target/logging-profile-demo.jar --spring.profiles.active=prod`; bật tải kiểm thử cần `--demo.rotation.enabled=true`. Cấu hình dev/prod bài 01 được giữ nguyên; không có console appender cho tải lớn.

Xem [nghiên cứu](docs/research-notes.md), [báo cáo cấu hình](docs/rolling-policy-report.md), [xác minh xoay log](docs/rotation-verification.md) và [kết quả](docs/verification-results.md).

## Ảnh bằng chứng

![01_original_file_appender](homework/session_16/exercise_02/01_original_file_appender.png)

![02_rolling_file_appender_configuration](homework/session_16/exercise_02/02_rolling_file_appender_configuration.png)

![03_size_and_time_rolling_policy](homework/session_16/exercise_02/03_size_and_time_rolling_policy.png)

![04_application_logging_workload](homework/session_16/exercise_02/04_application_logging_workload.png)

![05_rotated_log_files](homework/session_16/exercise_02/05_rotated_log_files.png)

![06_log_archive_size_verification](homework/session_16/exercise_02/06_log_archive_size_verification.png)

![07_archived_log_content](homework/session_16/exercise_02/07_archived_log_content.png)

![08_active_log_after_rotation](homework/session_16/exercise_02/08_active_log_after_rotation.png)

![09_retention_policy_verified](homework/session_16/exercise_02/09_retention_policy_verified.png)

![10_log_event_continuity_verified](homework/session_16/exercise_02/10_log_event_continuity_verified.png)

![11_rolling_log_verification_passed](homework/session_16/exercise_02/11_rolling_log_verification_passed.png)

