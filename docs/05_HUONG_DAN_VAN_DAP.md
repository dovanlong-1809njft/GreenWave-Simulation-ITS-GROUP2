# Hướng dẫn ôn vấn đáp
Ôn theo thứ tự: `README.md` → `01` → `02` → `03` → mở code cạnh câu trả lời → chạy `unittest` và mở CSV. Khi demo: chạy `SINGLE` trước để giải thích nguyên lý, sau đó bật `MULTI` + `So sánh 2 tuyến` (`MEDIUM`) để thấy trực tiếp sự khác biệt.

### 1. Vì sao chọn Pygame?
Giữ công nghệ dự án, vẽ 2D và nhận phím đơn giản; ui/renderer.py chỉ hiển thị trạng thái.

### 2. Vì sao hai chế độ?
SINGLE kiểm chứng nguyên lý; MULTI trong SimulationEngine.spawn khảo sát hàng chờ, là phạm vi mở rộng.

### 3. Baseline là gì?
scenario_manager.offsets trả [0,0,0,0]: đối chứng đồng pha đơn giản, không đại diện mọi hệ độc lập thực tế.

### 4. Offset là gì?
Độ lệch thời điểm bắt đầu xanh so với đồng hồ chung; calculate_offsets tính từ thời gian tự do tích lũy.

### 5. Vì sao D=30?
1500/10=150 giây; 150 modulo 120 bằng 30, trong calculate_offsets.

### 6. Pha tính thế nào?
TrafficSignal.state dùng p=(t-O)%C; xanh p<40, vàng p<43, còn lại đỏ.

### 7. Xe biết đèn đỏ ra sao?
SimulationEngine.step hỏi signal.state(at) tại thời điểm đầu xe chạm vạch.

### 8. Xe dừng ở đâu trong code?
SimulationEngine.step chặn target=line khi state khác GREEN; nếu xe trước chặn thì target bị giới hạn bởi leader.

### 9. Có được vượt vàng không?
Không. step chỉ ghi passed khi GREEN, đây là quy tắc bảo thủ của mô hình.

### 10. Nhiều xe không chồng thế nào?
step chặn đầu xe sau ở đầu xe trước trừ chiều dài 4,5m và khoảng hở 2,5m.

### 11. Giải phóng hàng chờ thế nào?
step cập nhật xe trước rồi xe sau, giữ FIFO (vào trước ra trước), không có vượt làn.

### 12. Luồng từ main đến màn hình?
main → Settings → SimulationEngine → Application.run → advance/step → Renderer.draw.

### 13. Chờ được tính ở đâu?
step cộng phần thời gian không đi được ở vận tốc thiết kế; Vehicle.waiting lưu tổng.

### 14. So sánh thế nào?
report_generator.compare dùng cùng Settings, departure và lịch yêu cầu định kỳ cho tám lượt.

### 15. Giới hạn lớn nhất?
Dừng/khởi hành tức thời, không gia tốc, một làn không rẽ; không coi là dữ liệu hiện trường.

### 16. Chức năng mở rộng nào?
MULTI, ba mức lưu lượng, hàng chờ, lưu/tải JSON, xuất CSV; nguyên lý chính vẫn là một xe.

### 17. Vận tốc thiết kế khác thực tế?
Settings.design_speed=10m/s là mục tiêu. Vehicle.speed=distance/dt của bước, bằng 0 khi chờ cả bước.

### 18. Vì sao không phụ thuộc FPS?
advance tích lũy thời gian phát và chỉ gọi step với dt cố định 0,05s; test_playback_fps_independent kiểm tra.

### 19. Arrival và passed khác gì?
record_arrival ghi lần đầu chạm vạch; passed chỉ ghi khi được qua xanh. Có thể cách nhau thời gian chờ.

### 20. Expected có phải đo không?
Không, record_arrival ghi scheduled+x/v để tham chiếu tự do; arrival/passed mới là sự kiện mô phỏng.

### 21. Một xe Green Wave cho kết quả gì?
test_single_wave_pass_times kiểm tra qua [0,50,100,150], không dừng; CSV ghi cùng sự kiện.

### 22. Một xe Baseline thế nào?
test_baseline_stops_resume kiểm tra [0,120,240,360], chờ 210s, dừng ba lần.

### 23. Có đếm trùng dừng không?
step tăng stops chỉ khi blocked đổi False sang True; test_red_standing_not_duplicate_stops kiểm tra.

### 24. Xe kết thúc khi nào?
step đặt finished tại passed của D rồi chuyển khỏi active sang completed một lần.

### 25. Trung bình hành trình lấy mẫu nào?
summarize chỉ dùng completed; không có xe xong thì None, CSV để trống.

### 26. Thông lượng là gì?
summarize: số xe hoàn thành chia thời gian mô phỏng rồi nhân 3600, đơn vị xe/h; không phải tốc độ xe.

### 27. Xe chưa vào được làn tính thế nào?
spawn giữ yêu cầu ở source_backlog. source_delay=entered-scheduled, tách với waiting trên tuyến.

### 28. Các mức lưu lượng từ đâu?
FLOW_RATES: 180/600/1800 xe/h, giả định thí nghiệm, không khảo sát hiện trường.

### 29. Cần seed ngẫu nhiên không?
Không: lịch phát định kỳ hoàn toàn xác định, được so bằng test_same_input_schedule và test_reproducible.

### 30. Lưu/tải được gì?
`save_scenario`/`load_scenario` lưu `cau_hinh` theo khóa chuẩn ITS (`L_khoang_cach_m`, `V_thiet_ke_ms`, `G_xanh_s`, `Y_vang_s`, `R_do_s`, `C_chu_ky_s`…), kèm `che_do`, `phuong_an`, `muc_luu_luong`, `q_in_xe_h`, `Offset_ABCD_s` vào `results/scenario.json` (`phien_ban = 1`, vẫn tương thích ngược với JSON cũ); không lưu vị trí xe và đồng hồ phiên đang chạy.

### 31. Chỉnh cấu hình và xuất CSV thế nào?
Bấm `Lưu JSON` (`S`) → sửa các thông số trong `results/scenario.json` → bấm `Tải JSON` (`L`) hoặc chạy `main.py --load results/scenario.json`. Bấm `Xuất CSV` (`E`) sẽ lưu thẳng 3 file CSV chuẩn ITS (`_summary`, `_vehicles`, `_events`) vào thư mục `Downloads` (tự động lưu hậu tố `_2`, `_3`… nếu file cũ đang mở trong Excel/WPS).

### 32. Reset giữ gì?
Application.handle_key tạo engine mới với lựa chọn hiện tại; giữ playback, xóa mọi trạng thái vật lý/thống kê.

### 33. Vì sao C xanh tại t=0?
state dùng chu kỳ modulo liên tục; offset100 tương đương bắt đầu xanh ở -20 của chu kỳ trước.

### 34. Green Wave luôn tốt hơn không?
Không. compare chỉ kết luận cho lịch phát, vận tốc, thời lượng đã chạy; source backlog và xe dở dang gây thiên lệch chọn mẫu.

### 35. Băng thông xanh đã triển khai đủ chưa?
Demo đã tính tự động bằng giải tích các đại lượng băng thông 1 chiều lý thuyết `BW` (`_circular_bandwidth`), `BE = BW/C × 100%` và `BC = 3600·BW·N/(C·h)` (Bài giảng 04.28) hiển thị trên UI và CSV; tuy nhiên chưa vẽ đồ thị Time–Space trực tiếp trong cửa sổ Pygame hay thuật toán tối ưu 2 chiều.

### 36. Đã khớp toàn bộ mã báo cáo chưa?
Các yêu cầu FR01–FR13, REQ01–REQ15, SC01–SC05 từ Word gốc được giữ nguyên mã và đối chiếu chi tiết trong `docs/08_DE_XUAT_SUA_BAO_CAO.md`; CSDL 3 tầng, form nhập số trực tiếp, đồ thị Time–Space trong app và gia tốc IDM vẫn thuộc hướng phát triển.

### 37. Giao diện chuột và chế độ So sánh 2 tuyến hoạt động thế nào?
`Application.run` bắt `MOUSEBUTTONDOWN`, quy đổi tọa độ qua `to_canvas`, dò hitbox trong `Renderer.buttons` rồi gọi `handle_action` (chung với `handle_key`). Khi chọn `So sánh 2 tuyến` (phím `C`), app tạo 2 `SimulationEngine` chạy đồng bộ: `BASELINE` ở trên, `GREEN_WAVE` ở dưới, kèm bảng đối chiếu các đại lượng ITS (`T_ave`, `d`, `Stops`, `u_s`, `q`, `k`, `BW/BE`) theo thời gian thực.

### 38. Vì sao nhiều xe dồn hàng sát nhau không bị biến mất hay đè hình?
`Renderer.draw_vehicles` giữ nguyên toàn bộ 100% xe trong `active` (không ẩn bớt), tự điều chỉnh kích thước biểu tượng theo mức lưu lượng (`LOW`/`MEDIUM`/`HIGH`) và xếp nối đuôi liên tục từ đầu đoàn về cuối, kết hợp nội suy 60 FPS mà không thay đổi tọa độ vật lý trong engine.

### 39. Đề tài thuộc nhóm nào trong ITS và gắn với bài giảng nào?
Thuộc nhóm **ATMS** (*Advanced Traffic Management Systems*, Bài giảng 01.78), dịch vụ **I.6 – Điều khiển giao thông** (Bài giảng 01.24). Trọng tâm lý thuyết nằm ở **Bài giảng 04** (*Tín hiệu đèn thông minh – AATC*: chiến lược `Pretimed` vs `Time-based Coordinated Control – TBC`, làn sóng xanh, `Offset = L/V`, `BW/BE/BC`, và *Mô phỏng giao thông vi mô*), kết hợp hệ thống biến dòng giao thông từ **Bài giảng 02** (`q`, `h`, `u_s`, `k`, `T_ave`, `Spacing`).

### 40. `BW`, `BE`, `BC` tính theo công thức nào?
Theo Bài giảng 04.28: `BW` là khoảng xanh có hiệu xuyên suốt A→D (`40 s` cho Green Wave, `0 s` cho Baseline đồng pha); `BE = (BW / C) × 100%` (`33.33%` vs `0%`); `BC = (3600 · BW · N) / (C · h)` với `N = 1` làn và `h = 3600 / q_in` (`20 s / 6 s / 2 s` cho `LOW / MEDIUM / HIGH` → `BC = 60 / 200 / 600 xe/h`).

### 41. `u_s` (SMS) và `k` (mật độ) tính thế nào? Khác gì vận tốc thiết kế `V`?
Theo Bài giảng 02.74, `u_s` (*Space Mean Speed*) = `n · L_tổng / Σt_i` (`m/s` và `km/h`) phản ánh tốc độ trung bình thực tế toàn tuyến (Green Wave đạt `33.3–36.0 km/h`, Baseline chỉ `~15 km/h` dù cùng vận tốc thiết kế `V = 36 km/h`). Mật độ `k = N_trên_tuyến / 1.5 km` (`xe/km`) đo mức độ dồn ứ xe trên tuyến tại thời điểm khảo sát.

### 42. Xuất ra 3 file CSV (`_summary`, `_vehicles`, `_events`) để làm gì?
Phục vụ kiểm chứng 3 tầng từ vĩ mô đến vi mô: **`_summary`** tổng hợp toàn bộ đại lượng ITS toàn tuyến để đưa vào bảng/biểu đồ tiểu luận; **`_vehicles`** ghi hồ sơ từng chiếc xe để kiểm chứng số trung bình bằng Excel và lọc nhóm xe đi trọn tuyến không dừng (`khong_dung_A_D`); **`_events`** ghi thời điểm & màu đèn tại từng giao lộ A/B/C/D để chứng minh `Offset = L/V`, xác nhận 100% xe chỉ qua khi đèn `XANH` và làm dữ liệu quỹ đạo nếu vẽ Time–Space Diagram.
