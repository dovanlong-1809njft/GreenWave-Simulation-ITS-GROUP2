# Luồng xử lý thực tế
1. Khởi động: main.py:main → Settings.__post_init__ → SimulationEngine.__init__ → scenario_manager.offsets → calculate_offsets → TrafficSignal. Chương trình chưa chạy vật lý khi đang chờ ENTER.
2. Chọn chế độ: Application.handle_key(1/2) → tạo SimulationEngine mới với SINGLE/MULTI; xóa thời gian, xe, sự kiện, bộ tích lũy, thống kê của phiên cũ; giữ Settings và tốc độ phát.
3. Chọn phương án: handle_key(B/G) → engine mới → offsets: bốn số 0 hoặc calculate_offsets. Lịch yêu cầu đầu vào luôn tính từ departure và flow.
4. Offset: calculate_offsets(Settings) dùng vị trí tích lũy (0,500,1000,1500), chia design_speed và modulo cycle → (0,50,100,30).
5. Tín hiệu: TrafficSignal.state(t) tính (t-offset)%C; [0,G) xanh, [G,G+Y) vàng, còn lại đỏ. remaining(t) làm tròn lên. Không dùng giờ hệ điều hành. C tại t=0 đang xanh vì mô hình tín hiệu tuần hoàn đã có pha trước t=0.
6. Xe chạy/dừng: SimulationEngine.step → spawn → giới hạn bởi leader → kiểm tra từng vạch theo thời điểm đầu xe chạm vạch → record_arrival → chỉ state(at)==GREEN mới đặt passed và next_signal. Vàng cũng dừng. Đã qua vạch không bị đèn phía sau kéo lại.
7. Hàng chờ: danh sách active theo thứ tự ID. Xe sau bị chặn ở leader.x - vehicle_length - safe_gap; leader được cập nhật trước. Xe mới chỉ vào tại x=0 khi đủ chỗ. Thiếu chỗ giữ yêu cầu FIFO ở nguồn, không vẽ xe ngoài tuyến. Chờ ở nguồn được đo riêng, không ngụy trang thành chờ trên làn.
8. Thống kê & Đại lượng ITS: step cộng delay=thời gian bước thuộc hành trình-travel_distance/design_speed; tăng stops chỉ khi chuyển từ không chặn sang chặn; record_arrival lưu expected/arrival/arrival_state. Qua D đặt finished, chuyển completed một lần. `summarize` đọc `completed`/`active` và gọi `_circular_bandwidth` để tính đồng thời các đại lượng ITS (Bài 02 & 04): `BW`, `BE`, `BC`, `q_in`, `h`, `q`, `u_s (SMS)`, `k`, `T_ave`, `d`, `Stops`, `nonstop_rate_pct` và `Queue_A..D`; UI gọi mỗi lần vẽ, không giữ biến tổng hợp cũ tồn đọng.
9. Xuất: `handle_action("export")` gọi `_export_with_fallback` → `export` → `write_csv` vào thư mục `Downloads` (tự động thêm hậu tố `_2`, `_3`… nếu file CSV cũ đang mở trong Excel/WPS); `main(--compare)` → `compare` → tám engine cùng `Settings`/lịch yêu cầu → `export` → `results/comparison.csv`. `S`/`L` gọi `save_scenario`/`load_scenario` theo khóa chuẩn ITS (tương thích ngược JSON cũ), tải xong tạo engine mới.
10. Reset: handle_key(R) tạo engine mới và tạm dừng. Pause không cập nhật accumulator. Resume tiếp tục cùng trạng thái. Hết duration dừng vật lý; đồng hồ UI vẫn vẽ.

## Đồng hồ và mô hình
- Simulation time: tick*dt, cắt tại duration ở bước cuối; dt mặc định 0,05s.
- Wall-clock time: clock.tick đo thời gian thật giữa hai khung hình, chỉ cung cấp thời lượng cho bộ tích lũy.
- Playback speed: hệ số 1..20 nhân thời lượng thật, không nhân vận tốc thiết kế.
- Delta time: bước vật lý dt, khác elapsed của khung hình. advance tích lũy elapsed*playback và chạy nhiều step cố định; không bỏ bước khi FPS thấp.
- Tại bước chứa vạch, at=t+(line-old_x)/design_speed; giả định xe chạy với tốc độ thiết kế rồi chờ nếu bị chặn trong bước. Pha tại at quyết định việc qua; làm tròn thời gian 9 chữ số để ổn định ranh giới số thực. Vận tốc hiển thị là trung bình quãng đường/bước, bằng 0 khi đứng yên toàn bước.
- Arrival là lần đầu đầu xe thực sự chạm vạch; hàng chờ có thể khiến arrival trễ. Expected là lịch yêu cầu + x/v, không phải kết quả thực đo. Passed là thời điểm được phép đi qua; nếu đã chạm vạch lúc đỏ, passed là thời điểm xanh sau đó. Xe đến đúng vạch được coi qua ngay khi xanh (quy ước điểm qua), không mô phỏng thời gian đuôi xe ra khỏi giao lộ.
- A=0 tại đầu xe; thân xe nằm phía sau. Hoàn thành khi đầu xe qua D=1500; hành trình đo từ entered tại A đến finished tại D, không thêm quãng đường ngoài tuyến.

```mermaid
flowchart LR
  main --> Settings --> Engine
  Engine --> Spawn --> Motion --> Events --> Analytics --> Renderer
  UI -->|pause/reset/chọn| Engine
  Events --> CSV
```

## Chỉnh sau nghiệm thu
advance dùng min(dt, duration-time) khi kiểm tra/trừ accumulator, nên bước cuối lẻ được xử lý giống run. Đầu vào thời lượng thật và tốc độ phát phải hữu hạn. handle_key(E/S) bắt OSError khi file CSV/JSON đang khóa hoặc không ghi được, báo lỗi và giữ engine hiện tại; có thể còn file xuất dở nên chỉ dùng kết quả khi thông báo thành công. Đây là xử lý lỗi ghi, không phải cơ chế lưu giao dịch nguyên tử.


## Giao diện chuột & chế độ so sánh (bản hiện tại)
- `Renderer.__init__` tạo `buttons`/`labels`: 17 nút bấm (gồm cả `So sánh 2 tuyến`) làm nguồn tọa độ chung cho vẽ và hit-test trên canvas gốc `1200×860` tự co giãn theo cửa sổ.
- `Application.run` nhận `MOUSEBUTTONDOWN` → `to_canvas` → `handle_mouse(pos, button)` → `handle_action(action)`. Chỉ chuột trái có tác dụng; vùng trống không đổi trạng thái.
- `handle_key` ánh xạ phím tắt (`ENTER`, `SPACE`, `R`, `1/2`, `B/G/C`, `F`, `↑/↓`, `E/S/L`, `ESC`) vào cùng `handle_action`, không có hai bộ logic điều khiển lệch nhau.
- `handle_action(compare)` tạo đồng thời hai `SimulationEngine` chạy cùng `Settings`, `mode`, `flow`: tuyến trên `BASELINE`, tuyến dưới `GREEN_WAVE`, đồng bộ từng bước trong `Application.run`.
- `handle_action("export")` gọi `_export_with_fallback` để xuất CSV (UTF-8 BOM, tiêu đề chuẩn ITS + tiếng Việt không dấu) vào thư mục `Downloads` (3 file ở chế độ 1 tuyến, 6 file ở chế độ So sánh 2 tuyến; nếu file cũ bị Excel/WPS khóa thì tự lưu sang tên `_2`, `_3`…). `save`/`load` ghi và đọc `results/scenario.json` theo khóa ITS.
- `Renderer.draw`, `_draw_compare_table` và `draw_vehicles` hiển thị trực tiếp các đại lượng ITS (`V`, `L`, `C`, `G/Y/R`, `Offset`, `BW`, `BE`, `BC`, `q_in`, `h`, `T_ave`, `d`, `Stops`, `u_s`, `q`, `k`), vẽ 100% xe trong `active` nối đuôi theo tọa độ vật lý thực, nội suy mượt 60 FPS từ `engine.accumulator` và cho xe chạy thoát qua vạch D. Vẽ/hover không làm thay đổi trạng thái vật lý của `SimulationEngine`.
