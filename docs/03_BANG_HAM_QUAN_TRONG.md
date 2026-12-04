# Bảng hàm thực tế
VD: mã học vấn đáp; dấu — là hàm hỗ trợ/test không gán mã. Đối chiếu chi tiết với báo cáo Word nằm tại `docs/08_DE_XUAT_SUA_BAO_CAO.md`; bảng này liệt kê đúng các hàm thực thi và kiểm thử hiện có trong dự án.

| Mã VD | File | Hàm | Đầu vào | Xử lý | Đầu ra | Nơi gọi | Chương liên quan |
|---|---|---|---|---|---|---|---|
| — | analytics/report_generator.py | write_csv | path, rows, fields | Mở UTF-8 BOM, DictWriter ghi header và từng dòng | File CSV | export, compare | 4,5 |
| VD-10 | analytics/report_generator.py | export | engine, directory, prefix | Xuất 3 CSV chuẩn ITS (`_summary`, `_vehicles`, `_events`) | dict summary, 3 file CSV | compare, _export_with_fallback | 5 |
| VD-11 | analytics/report_generator.py | compare | settings, directory | Chạy 8 lượt đối chứng cùng cấu hình và lịch phát | results/comparison.csv | main, tests | 5 |
| — | analytics/traffic_analyzer.py | _circular_bandwidth | settings, signals | Giao khoảng xanh tuần hoàn trên `[0, C)` ở tốc độ `V` để tính `BW` (s) | float `BW` (s) | summarize | 2,4,5 |
| VD-09 | analytics/traffic_analyzer.py | summarize | engine | Tính đại lượng ITS (`BW`, `BE`, `BC`, `u_s`, `q`, `k`, `h`, `T_ave`, `d`, `Stops`, `Queue_A..D`) | dict chỉ số ITS | export, draw, _draw_compare_table, tests | 2,4,5 |
| VD-01 | config/settings.py | __post_init__ | — | Kiểm tra hữu hạn, dương, tổng pha và dt | Cấu hình hoặc lỗi | Settings khởi tạo | 2,4 |
| — | config/settings.py | positions | — | Cộng dồn ba khoảng cách từ A=0 | Tuple tọa độ mét | calculate_offsets, step, draw | 4,5 |
| — | config/settings.py | to_dict | — | Chuyển dataclass thành dict | dict tham số | save_scenario | 4,5 |
| VD-02 | core/offset_calculator.py | calculate_offsets | settings | Tích lũy khoảng cách/v modulo C | 4 offset | offsets | 2 |
| — | core/simulation_engine.py | __init__ | settings, mode, scenario, flow | Kiểm tra lựa chọn, tạo bốn tín hiệu, đặt lại tick/xe/bộ đếm | Engine tạm dừng tại t=0 | main, handle_key, compare, tests | 4,5 |
| — | core/simulation_engine.py | time | — | Lấy tick*dt, cắt ở duration cho bước cuối | Thời gian giây | step, advance, summarize, draw | 4,5 |
| — | core/simulation_engine.py | done | — | So time với duration bằng dung sai EPS | bool | step, advance, run, draw | 4,5 |
| VD-05 | core/simulation_engine.py | spawn | t | Lịch định kỳ và kiểm tra chỗ nguồn | Xe mới hoặc backlog | step | 3,4 |
| VD-06 | core/simulation_engine.py | record_arrival | v, i, time | Ghi lần đầu chạm vạch | Bản ghi events | step | 4,5 |
| VD-07 | core/simulation_engine.py | step | — | Giới hạn leader, pha, chờ và hoàn thành | Trạng thái mới | advance/run | 4,5 |
| VD-08 | core/simulation_engine.py | advance | wall_seconds, playback | Kiểm tra hữu hạn; tích lũy elapsed, chạy bước cố định và bước cuối ngắn hơn dt | Engine cập nhật | Application.run | 4,5 |
| — | core/simulation_engine.py | run | — | Lặp step tới hết duration, dùng cho batch nên bỏ qua pause UI | Chính engine đã chạy | compare, tests | 4,5 |
| VD-14 | main.py | main | — | Phân tích CLI, tạo đối chứng hoặc UI | Ứng dụng | main guard | 4 |
| VD-03 | models/traffic_signal.py | state | time | Phân loại pha modulo | Tên pha | step, renderer | 2,4 |
| — | models/traffic_signal.py | remaining | time | Tìm cuối pha hiện tại rồi làm tròn lên phần thời gian còn lại | Giây nguyên | Renderer.draw | 4,5 |
| — | scenarios/scenario_manager.py | offsets | settings, scenario | Kiểm tra phương án, trả bốn số0 hoặc calculate_offsets | Tuple bốn offset | SimulationEngine.__init__ | 4,5 |
| VD-04 | scenarios/scenario_manager.py | save_scenario | path, engine | Ghi JSON chuẩn ITS (`phien_ban=1`, `cau_hinh`, `q_in_xe_h`, `Offset_ABCD_s`) | File JSON | handle_action, tests | 3,4 |
| — | scenarios/scenario_manager.py | load_scenario | path | Đọc JSON ITS (tương thích ngược JSON Việt cũ và Anh cũ), kiểm tra hợp lệ | Tuple Settings/mode/scenario/flow | main, handle_action, tests | 4,5 |
| — | ui/app.py | default_export_dir | — | Chọn `Downloads` của người dùng (fallback `results` nếu không có) | Path | Application.__init__ | 4 |
| — | ui/app.py | __init__ | engine, export_dir | Giữ engine, khởi tạo `compare_engine=None`, `export_dir=Downloads`, `Renderer` và `playback=5` | Application | main, tests | 4,5 |
| — | ui/app.py | _export_with_fallback | engine | Gọi `export`; nếu `PermissionError` (file bị Excel/WPS khóa) tự đổi hậu tố `_2`, `_3`… | Tuple `(prefix, renamed)` | handle_action | 4,5 |
| VD-13 | ui/app.py | handle_action | action | Điều khiển chung từ chuột/phím; hỗ trợ `compare` 2 tuyến, reset/lưu/tải/xuất Downloads | Trạng thái ứng dụng | handle_key, handle_mouse, tests | 3,4 |
| — | ui/app.py | run | frames, screenshot | `clock.tick`, giới hạn `elapsed<=0.1`, nhận phím/chuột, `advance` (1 hoặc 2 engine), `draw` | Cửa sổ/ảnh và None | main | 4,5 |
| — | ui/renderer.py | __init__ | — | Khởi tạo Pygame, cửa sổ `1200×860` tự co giãn DPI-aware, 17 nút bấm, nạp 11 sprite PNG | Renderer | Application.__init__ | 4,5 |
| — | ui/renderer.py | draw_vehicles | e, center_y, record | Vẽ 100% xe nối đuôi theo tọa độ vật lý, nội suy 60 FPS và hiệu ứng thoát qua vạch D | Danh sách xe đã vẽ | draw, _draw_compact_corridor | 4,5 |
| — | ui/renderer.py | _draw_compare_table | base_engine, gw_engine | Vẽ bảng đối chiếu đại lượng ITS (`T_ave`, `d`, `Stops`, `u_s`, `q`, `k`, `BW/BE`) | Bảng so sánh trên UI | draw | 4,5 |
| — | ui/renderer.py | text | text, x, y, color, small | Đưa chuỗi vào hàng đợi overlay để render sắc nét theo tỉ lệ cửa sổ | Nội dung trên screen | draw | 4,5 |
| VD-12 | ui/renderer.py | draw | e, playback, message, compare_engine | Vẽ giao diện 1 tuyến hoặc So sánh 2 tuyến theo đại lượng ITS, không sửa vật lý | Khung hình | Application.run | 4 |

### Danh sách 6 bộ kiểm thử tự động (`tests/`, chạy bằng `python -m unittest discover -v`)
- `tests/test_offset.py` (4 test): kiểm chứng `calculate_offsets`, tổng pha và kiểm tra tham số `Settings`.
- `tests/test_signals.py` (4 test): kiểm chứng ranh giới pha Xanh/Vàng/Đỏ, `offset` modulo tại D và đồng hồ đếm ngược.
- `tests/test_vehicle.py` (7 test): kiểm chứng 1 xe Green Wave/Baseline, dừng vàng/đỏ không đếm trùng, hàng chờ 3 mức lưu lượng, backlog nguồn và hoàn thành tại D.
- `tests/test_scenarios.py` (8 test): kiểm chứng đồng nhất lịch phát, tái lập kết quả, độc lập FPS, pause/resume, lưu/tải JSON ITS (và tương thích ngược bản cũ), bước cuối lẻ.
- `tests/test_analytics.py` (5 test): kiểm chứng không chia 0, mẫu số xe hoàn thành, các đại lượng ITS (`BW`, `BE`, `BC`, `u_s`, `k`, `h`, `nonstop_rate_pct`), CSV 3 file và `compare` 8 lượt.
- `tests/test_ui.py` (20 test): kiểm chứng phím tắt, 17 nút chuột, hitbox, nạp 11 PNG, co giãn cửa sổ, hiển thị 100% xe không chồng lấn, nội suy 60 FPS, thoát vạch D, chế độ So sánh 2 tuyến và fallback `_2` khi file CSV bị khóa.

Tổng cộng **48 phương thức kiểm thử** độc lập. Mọi hàm bắt đầu `__init__` là hàm khởi tạo lớp; các property `time`/`done`/`positions` được đọc như thuộc tính.
