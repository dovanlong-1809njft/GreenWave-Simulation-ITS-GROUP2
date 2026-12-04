# Cấu trúc thực tế
```text
analytics/__init__.py
analytics/report_generator.py
analytics/traffic_analyzer.py
config/__init__.py
config/settings.py
core/__init__.py
core/offset_calculator.py
core/simulation_engine.py
main.py
models/__init__.py
models/traffic_signal.py
models/vehicle.py
scenarios/__init__.py
scenarios/scenario_manager.py
tests/__init__.py
tests/test_analytics.py
tests/test_offset.py
tests/test_scenarios.py
tests/test_signals.py
tests/test_ui.py
tests/test_vehicle.py
ui/__init__.py
ui/app.py
ui/renderer.py
docs/01..03, 05, 08*.md
docs/original_main.py.txt
results/ (scenario.json, comparison.csv, *_summary/vehicles/events.csv)
requirements.txt
README.md
.gitignore
```

Thư mục .venv và cache không phải mã ứng dụng; venv cũ và run.log hiện không có trong bản chuyển thư mục. modes/, intersection.py, road_segment.py và signal_controller.py được gộp vào Settings/SimulationEngine/TrafficSignal để tránh lớp chỉ chứa chuyển tiếp. Chế độ được chọn bằng SINGLE/MULTI, phương án bằng BASELINE/GREEN_WAVE.

| File | Dịch tên | Vai trò | Hàm/lớp | Được gọi bởi | Gọi module | Vấn đáp |
|---|---|---|---|---|---|---|
| `analytics/__init__.py` | khởi tạo gói | Đánh dấu package Python | — | CLI / unittest / Python import | Thư viện chuẩn / không có | Thấp |
| `analytics/report_generator.py` | bộ xuất báo cáo | Xuất 3 CSV chuẩn ITS & chạy đối chứng 8 lượt | write_csv, export, compare | main.py, tests/test_analytics.py, ui/app.py | pathlib, analytics.traffic_analyzer, core.simulation_engine | Cao |
| `analytics/traffic_analyzer.py` | bộ phân tích giao thông | Tính đại lượng ITS (`BW`, `BE`, `BC`, `u_s`, `q`, `k`, `h`, `T_ave`, `d`, `Stops`) | _circular_bandwidth, summarize | analytics/report_generator.py, tests/test_analytics.py, tests/test_scenarios.py, ui/renderer.py | config.settings | Cao |
| `config/__init__.py` | khởi tạo gói | Đánh dấu package Python | — | CLI / unittest / Python import | Thư viện chuẩn / không có | Thấp |
| `config/settings.py` | thiết lập | Thông số SI, lưu lượng, kiểm tra tham số | Settings | core/simulation_engine.py, main.py, scenarios/scenario_manager.py, tests/test_analytics.py, tests/test_offset.py, tests/test_scenarios.py, tests/test_signals.py, tests/test_vehicle.py, ui/app.py | dataclasses | Rất cao |
| `core/__init__.py` | khởi tạo gói | Đánh dấu package Python | — | CLI / unittest / Python import | Thư viện chuẩn / không có | Thấp |
| `core/offset_calculator.py` | bộ tính độ lệch pha | Offset tích lũy modulo | calculate_offsets | scenarios/scenario_manager.py, tests/test_offset.py | Thư viện chuẩn / không có | Rất cao |
| `core/simulation_engine.py` | động cơ mô phỏng | Phát xe, chuyển động, tín hiệu và bước cố định | SimulationEngine | analytics/report_generator.py, main.py, tests/test_analytics.py, tests/test_scenarios.py, tests/test_signals.py, tests/test_ui.py, tests/test_vehicle.py, ui/app.py | config.settings, models.vehicle, models.traffic_signal, scenarios.scenario_manager | Rất cao |
| `main.py` | điểm khởi động | Phân tích CLI, tạo engine hoặc chạy đối chứng | main | CLI / unittest / Python import | pathlib, config.settings, scenarios.scenario_manager, core.simulation_engine, ui.app, analytics.report_generator | Rất cao |
| `models/__init__.py` | khởi tạo gói | Đánh dấu package Python | — | CLI / unittest / Python import | Thư viện chuẩn / không có | Thấp |
| `models/traffic_signal.py` | tín hiệu giao thông | Pha và thời gian còn lại | TrafficSignal | core/simulation_engine.py, tests/test_signals.py | dataclasses | Rất cao |
| `models/vehicle.py` | phương tiện | Dữ liệu đầu xe, ID, sự kiện, thống kê | Vehicle | core/simulation_engine.py | dataclasses | Cao |
| `scenarios/__init__.py` | khởi tạo gói | Đánh dấu package Python | — | CLI / unittest / Python import | Thư viện chuẩn / không có | Thấp |
| `scenarios/scenario_manager.py` | quản lý kịch bản | Chọn phương án, lưu/tải JSON chuẩn ITS (tương thích ngược bản cũ) | offsets, save_scenario, load_scenario | core/simulation_engine.py, main.py, tests/test_scenarios.py, ui/app.py | pathlib, config.settings, core.offset_calculator | Cao |
| `tests/__init__.py` | khởi tạo gói | Đánh dấu package Python | — | CLI / unittest / Python import | Thư viện chuẩn / không có | Thấp |
| `tests/test_analytics.py` | bài kiểm thử | Kiểm chứng tự động | AnalyticsTests | CLI / unittest / Python import | pathlib, config.settings, core.simulation_engine, analytics.traffic_analyzer, analytics.report_generator | Cao |
| `tests/test_offset.py` | bài kiểm thử | Kiểm chứng tự động | OffsetTests | CLI / unittest / Python import | config.settings, core.offset_calculator | Cao |
| `tests/test_scenarios.py` | bài kiểm thử | Kiểm chứng tự động | ScenarioTests | CLI / unittest / Python import | pathlib, config.settings, core.simulation_engine, scenarios.scenario_manager, analytics.traffic_analyzer | Cao |
| `tests/test_signals.py` | bài kiểm thử | Kiểm chứng tự động | SignalTests | CLI / unittest / Python import | config.settings, models.traffic_signal, core.simulation_engine | Cao |
| `tests/test_ui.py` | bài kiểm thử | Kiểm chứng tự động | UITests | CLI / unittest / Python import | core.simulation_engine, ui.app | Cao |
| `tests/test_vehicle.py` | bài kiểm thử | Kiểm chứng tự động | VehicleTests | CLI / unittest / Python import | config.settings, core.simulation_engine | Cao |
| `ui/__init__.py` | khởi tạo gói | Đánh dấu package Python | — | CLI / unittest / Python import | Thư viện chuẩn / không có | Thấp |
| `ui/app.py` | ứng dụng giao diện | Chuột/phím, vòng lặp Pygame, So sánh 2 tuyến, xuất CSV vào Downloads (tự đổi hậu tố `_2` nếu file đang khóa) | Application, default_export_dir, _export_with_fallback | main.py, tests/test_ui.py | pathlib, core.simulation_engine, scenarios.scenario_manager, config.settings, analytics.report_generator, ui.renderer | Cao |
| `ui/renderer.py` | bộ vẽ | Vẽ đơn tuyến & So sánh 2 tuyến theo đại lượng ITS, 100% xe nối đuôi nội suy 60 FPS, không tính vật lý | Renderer, draw_vehicles, _draw_compare_table | ui/app.py | analytics.traffic_analyzer | Vừa |

Các file không phải Python: `requirements.txt` (danh sách thư viện `pygame==2.6.1`); `README.md` (hướng dẫn chạy và điều khiển); `.gitignore` (bỏ qua môi trường/cache); `assets/` (11 sprite PNG xe/đèn và `manifest.json`); `docs/original_main.py.txt` (bản gốc chỉ để đối chiếu). Không được import các file này như module. `docs/01..03, 05, 08` phục vụ đọc hiểu cấu trúc, luồng xử lý, bảng hàm, vấn đáp và đối chiếu báo cáo Word. `results/` chứa `scenario.json`, `comparison.csv` và 8 bộ `*_summary.csv`, `*_vehicles.csv`, `*_events.csv` (chuẩn ký hiệu ITS + tiếng Việt không dấu); khi bấm `Xuất CSV` trên UI, file được lưu vào thư mục `Downloads` của người dùng (tự thêm `_2`, `_3`… nếu file cũ đang mở trong Excel/WPS).
