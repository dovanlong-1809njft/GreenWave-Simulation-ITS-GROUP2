# Đề xuất chỉnh báo cáo, không chỉnh Word
Đã đọc phần văn bản/bảng của `C:\Users\MSI\Downloads\Tieu_luan_nhom_2_minh_chung_video.docx`. Bảng FR tại3.4.1, REQ tại3.14 và SC tại3.13.2 đã ghép đúng mã trong docs04. Chú thích hình đã được đọc; chưa kiểm tra trực quan nội dung ảnh nhúng. Chỉ đề xuất, không sửa Word. Bảng khái quát bên dưới được giữ để tham khảo; bảng mục thực tế sau đó là chỉ dẫn nghiệm thu mới.

| Chương / mục cần rà | Hình / bảng cần sửa hoặc bổ sung (xem bảng mục thực tế phía dưới) | Đề xuất cụ thể | Căn cứ |
|---|---|---|---|
| 1 – mục tiêu, đối tượng, phạm vi | Sơ đồ phạm vi | Ghi chính: một xe A→D chứng minh offset; mở rộng: MULTI, queue, khảo sát lưu lượng. Bỏ khẳng định mô phỏng đầy đủ giao thông thật | SimulationEngine; docs/00 |
| 1 – đóng góp | Bảng chức năng | Phân biệt chức năng có test với ý tưởng tương lai; ghi Python/Pygame, không engine/web khác | requirements.txt, tests |
| 2 – tham số tuyến | Bảng 500m/10m/s/120s | Tổng tuyến1500m; 10m/s=36km/h; phân biệt vận tốc thiết kế và speed thực tế trung bình bước | Settings, Vehicle.speed |
| 2 – công thức offset | Hình lệch pha A/B/C/D | Viết [0,50,100,30], giải thích 150 mod120=30; pha liên tục nên C xanh tại t=0 | calculate_offsets; test_all_nodes_times |
| 2 – pha và ranh giới | Biểu đồ pha | [0,40) xanh, [40,43) vàng, [43,120) đỏ; chỉ qua xanh; không có vùng xử lý vàng theo quãng đường phanh | TrafficSignal.state; test_boundaries |
| 2 – băng thông | Hình không gian–thời gian | Phân biệt suy luận lý thuyết cửa sổ40s ở vận tốc chuẩn với việc chưa triển khai công cụ đo/đồ thị băng thông | docs/04 PARTIAL |
| 2 – mô hình xe | Hình đầu xe/vạch dừng | x là đầu xe; dừng/khởi hành tức thời; gap2,5m + dài4,5m; không gia tốc thực | step; test_all_flow_levels_both_scenarios |
| 3 – FR01–FR13 | Bảng FR gốc | Giữ nguyên ID và mô tả gốc; đã ghép từng dòng trong docs04 sau khi đọc Word, không thay nghĩa bằng tên hàm | docs/04 giữ từng mã, đã đối chiếu văn bản/bảng |
| 3 – REQ01–REQ15 | Bảng truy vết yêu cầu | Tương tự FR; kiểm tra riêng cấu hình, lưu/tải JSON, dữ liệu đo và giới hạn | test_configuration_validation/test_save_load_custom/test_load_invalid |
| 3 – SC01/SC02 | Bảng kịch bản gốc | SC01 là điều khiển độc lập làm đối chứng; SC02 là GW cùng đầu vào. Hiện chỉ triển khai Baseline đồng pha, cần công bố phạm vi này | docs/04 |
| 3 – SC03–SC05 | Bảng lưu lượng | Theo yêu cầu bổ sung: LOW180, MEDIUM600, HIGH1800 xe/h; mỗi mức cả Baseline và GW, 600s; giả định, không thực địa | FLOW_RATES; comparison.csv |
| 3 – cấu hình/lưu tải | Sơ đồ thao tác, ảnh UI | Đã có Settings/JSON version1 và S/L reset; chưa có form sửa số; không gọi đây là lưu toàn bộ trạng thái đang chạy | scenario_manager; test_save_load_custom |
| 4 – kiến trúc | Sơ đồ module, lưu đồ | Thay sơ đồ cũ bằng cây thực tế; dt cố định0,05s, tách Renderer khỏi engine; gộp module mỏng | docs/01–03 |
| 4 – giao diện | Ảnh màn hình | Chụp SINGLE hai phương án, MULTI hàng chờ, CSV và thao tác; dùng ảnh PNG mới trong results làm tham chiếu, không dùng hình của demo cũ | gui_start.png, gui_BASELINE.png, gui_GREEN_WAVE.png |
| 5 – thử nghiệm | Bảng PASS/FAIL | Dùng log thực tế và số test trong docs/06, không đánh pass kiểm chứng Word hoặc nghiên cứu hiện trường | results/tests.txt |
| 5 – kết quả một xe | Bảng đến/qua từng nút | Tách expected, arrival, passed; GW150s/0chờ/0dừng; Baseline360s/210chờ/3dừng theo điều kiện departure0 | *_events.csv và *_vehicles.csv |
| 5 – nhiều xe | Bảng so sánh | Lấy comparison.csv; nêu completed, active, source_backlog và source_delay, không chỉ so trung bình xe đã hoàn thành | summarize; test_means_completed_only |
| 6 – kết luận | Biểu đồ/tổng kết hiệu quả | Chỉ kết luận trong tám lượt đã chạy; không nói GW luôn tốt hơn. Không đánh đồng Baseline với mọi đèn độc lập | comparison.csv; điều kiện mô hình |
| 6 – hạn chế/hướng phát triển | Danh sách mở rộng | Gia tốc, rẽ, hai chiều, dữ liệu hiện trường, tối ưu offset, đồ thị băng thông, form cấu hình và lưu trạng thái phiên đều chưa có | docs/04, Settings, UI |
| Phụ lục – mã và hướng dẫn | Cây file, bảng hàm, video | Thay main.py cũ bằng module mới, chèn VD01–VD14 và bảng hàm thực tế; video bấm ENTER, 1/2, B/G, F, R, E, S/L | docs/03, README |
| Phụ lục – dữ liệu và tái lập | CSV, JSON, môi trường | Đính comparison và sự kiện, scenario.json, tests.txt; ghi Python3.12.10/Pygame2.6.1, phiên bản báo cáo và ngày chạy | results/, requirements.txt |

Đã lập đối chiếu theo nguồn Word nêu trên. Bản Word(1).docx hoặc bản thay đổi khác phải được đọc/so SHA riêng trước khi áp dụng; không mặc định là cùng tài liệu.


## Các mục và hình thực tế cần cập nhật sau nghiệm thu
| Mục/hình xác nhận trong Word gốc | Nội dung hiện có / điểm chưa khớp | Chỉ dẫn sửa, căn cứ mới |
|---|---|---|
| 1.1,1.2,1.3 | Đối chứng bằng tính tay, chỉ một xe, kết quả mong đợi là bảng/ảnh | Giữ một xe là chính; bổ sung MULTI mở rộng và đối chứng mô phỏng thật; dẫn CSV nghiệm thu600s |
| 2.2.4;3.5.2 | Công thức modulo và ví dụ C90 riêng | Giữ công thức, phân biệt ví dụ C90 với default120; ghi offset chuẩn0/50/100/30 và150 là thời gian tích lũy |
| 2.2.5,2.2.6, Hình5.1–5.2 | Băng thông/đường đi lý thuyết | Giữ nhãn lý thuyết, không gọi là biểu đồ do ứng dụng mới xuất; công cụ quét/Time-Space chưa có |
| 2.2.8;3.5.4 | draw_car, IDM/chuyển làn mở rộng | Thay phần triển khai bằng step một làn giữ7m, không gia tốc; IDM và chuyển làn vẫn là thiết kế |
| 2.3;4.3 | Tọa độ180/390/600/810px | Thay bằng tọa độ vật lý0/500/1000/1500m, renderer scale=1000/1500 với gốc95px; pixel mới không phải thông số vật lý |
| 3.4.1;3.14;5.5 | FR/REQ và ma trận theo ảnh cũ | Giữ ID/mô tả, dùng đối chiếu docs04; FR02/10/12/13 và REQ09 đạt một phần; đừng đánh tất cả hoàn thành |
| 3.4.2 NFR04 | Ma trận xung đột đa hướng | Ngoài phạm vi một hướng; kiểm tra tổng pha không phải kiểm chứng xung đột |
| 3.5.5 | Mẫu số TB chưa tách đủ, tốc độ trung bình | Nêu completed làm mẫu số, tách backlog/source_delay và active; chưa có chuỗi vận tốc hoặc chỉ số tốc độ toàn tuyến chuyên biệt |
| 3.6–3.8, Hình3.3–3.8 | Use Case/lưu đồ/trình tự/trạng thái cũ | Ánh xạ vào Application.handle_key, advance, step, summarize/export; R reset-tạm dừng, ENTER chạy; E/S lỗi giữ engine |
| 3.9,Hình3.9;3.10,Hình3.10;3.11,Hình3.11 | Class Diagram, ERD, ba tầng/DB | Thay bằng cấu trúc thực tế docs01; không mô tả Repository/DB là đã có. Giữ hình thiết kế với nhãn nếu không thay |
| 3.12.1–3.12.4 | Nhiều màn, form và Time-Space | Một cửa sổ có phím; Settings/JSON đã có, form và đồ thị chưa có; ảnh mới trong results/acceptance |
| 3.13.1–3.13.2 | Phân quyền, cấu hình/kịch bản | Phân quyền ngoài phạm vi; JSON version1 lưu cấu hình, offset tái tính, không lưu phiên; SC03–05 gốc làGW, bổ sung lượt Baseline theo yêu cầu người dùng |
| 4.1–4.6 | main.py đơn tệp, draw_car, chưa xác nhận dừng/hàng chờ | Viết lại theo module thật, dt0,05s; sự kiện đầu xe, khoảng cách7m, chờ/dừng; nêu sửa advance bước cuối và xử lý lỗi E/S |
| 5.2 TC01–TC08 | Có trường hợp còn chờ chạy/thao tác chỉ mô tả | Giữ TC gốc, dẫn sang30test và GUI Windows thực chạy. Không đổi test chưa đo thành PASS chỉ từ lời mô tả |
| 5.3.1,5.3.2 | Đo ảnh thủ công, chưa có baseline thực | Thêm batch compare600s, CSV sự kiện, expected/arrival/passed riêng, cùng lịch yêu cầu; avg theo completed |
| 5.4.1–5.4.3, Hình5.1–5.2 | 2/4 và4/4 là màu tại mốc cố định; chưa đo chờ | Giữ như phân tích lý thuyết riêng; bảng mới: Baseline thực qua0/120/240/360, chờ210,3dừng; GW0/50/100/150, chờ0,0dừng. Cả hai chỉ cho qua xanh nên không dùng2/4 làm số qua xanh thực tế |
| 5.5;5.6 | Truy vết cũ và nhấnR để bắt đầu | Thay bằng docs04; ENTER bắt đầu, R reset và tạm dừng; hướng dẫn E CSV/S-L JSON và đường dẫn GreenWave |
| 6.1;6.2;6.4;6.5 | Chưa có đối chứng, chỉ một xe; cấu hình/lưu kịch bản là hướng tương lai | Cập nhật bằng kết quả thật; cấu hình/JSON và MULTI đã có, form/đồ thị/gia tốc vẫn thiếu; không kết luậnGW luôn tốt hơn |
| Phụ lụcA | FR/NFR theo5.5 | Đồng bộ bảng đối chiếu docs04, giữ ID và phân biệt xác minh/triển khai |
| Phụ lụcB | Biến toàn cục DISTANCE/VELOCITY/... | Chuyển sang Settings/Vehicle/Engine/TrafficSignal; đơn vịm/s/s, speed là TB bước |
| Phụ lụcC,D | Mã giả tính lịch tự do; hình5.2 | Ghi rõ lý thuyết, thêm đường dẫn calculate_offsets/step/advance thực; không dùng expected thay passed |
| Phụ lụcE, HìnhE.1–E.4 | Ảnh video cũ:5,3/50,0/100,1/150,1 | Giữ lịch sử và phiên bản, đừng sửa số đọc thành CSV mới. Thêm phụ lục minh chứng mới riêng cho đầu xe/vạch, test và batch |
| Phụ lụcG | Hướng dẫn vận hành bản cũ | Dùng README đường dẫn mới, tạo.venv, cài requirements, ENTER/1/2/B/G/F/E/S/L; lưu log và JSON nghiệm thu |

Nguồn số mới: results/acceptance/comparison.csv (8lượt), *_events.csv, *_vehicles.csv, validation.json, gui_checks.json và results/acceptance_tests.txt. Source SHA và nguyên văn bảng gốc nằm trong report_reference.json. Chỉ sửa kết luận sau khi đối chiếu đủ căn cứ; chưa có kiểm định thực địa, benchmark đa máy hoặc xem xét ảnh nhúng của báo cáo.


## Cập nhật đồng bộ cho phiên bản hiện tại (chuẩn ITS Bài giảng 02 & 04 — phục vụ viết lại Chương 4 & 5)
- **Giao diện (Chương 4):** 17 nút chuột + phím tắt qua `Application.handle_action`, gồm cả chế độ **`So sánh 2 tuyến`** (Baseline trên / Green Wave dưới + bảng đối chiếu trực tiếp). Hiển thị **100% xe đang hoạt động** nối đuôi theo tọa độ vật lý (đã bỏ hoàn toàn kiểu gộp `×N`), nội suy mượt 60 FPS và cho xe chạy thoát qua vạch D. Gắn trực tiếp các đại lượng ITS (`V`, `L`, `C`, `G/Y/R`, `Offset`, `BW`, `BE`, `BC`, `q_in`, `h`, `T_ave`, `d`, `Stops`, `u_s`, `q`, `k`, `Queue A/B/C/D`). Khi cập nhật Word, chụp lại ảnh mới của app hiện tại thay cho các ảnh cũ.
- **Đầu ra CSV & JSON (Chương 4 & 5):**
  - Nguồn số liệu chính thức cho Chương 5 nằm trực tiếp trong `results/comparison.csv` và 8 bộ `results/*_summary.csv`, `*_vehicles.csv`, `*_events.csv` (tiêu đề chuẩn ký hiệu ITS + tiếng Việt không dấu, UTF-8 BOM).
  - Nút `Xuất CSV` trên UI lưu thẳng vào thư mục `Downloads` của người dùng và tự động đổi hậu tố `_2`, `_3`… nếu file cũ đang mở trong Excel/WPS.
  - `results/scenario.json` dùng khóa chuẩn ITS (`L_khoang_cach_m`, `V_thiet_ke_ms`, `G_xanh_s`, `Y_vang_s`, `R_do_s`, `C_chu_ky_s`, `q_in_xe_h`, `Offset_ABCD_s`…), vẫn đọc được JSON cũ.
- **Kiểm thử tự động (Chương 5):** Tổng cộng **48 unit test** trong 6 file (`test_offset`: 4, `test_signals`: 4, `test_vehicle`: 7, `test_scenarios`: 8, `test_analytics`: 5, `test_ui`: 20), kiểm chứng bằng `python -m unittest discover -v`.
- **Giới hạn cần giữ trung thực (Chương 3 & Chương 6):** Đã tính giải tích được `BW`, `BE`, `BC` và xuất dữ liệu quỹ đạo trong `*_events.csv`, nhưng **vẫn chưa có** CSDL 3 tầng/phân quyền, form nhập số trực tiếp trong Pygame, đồ thị Time–Space vẽ tự động trong app, mô hình gia tốc IDM, chuyển làn, đường 2 chiều hay dữ liệu khảo sát hiện trường. Ghi rõ các mục này ở Chương 3 là *thiết kế tổng thể* và ở Chương 6 là *hướng phát triển*.
