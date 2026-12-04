# Green Wave · Mô phỏng làn sóng xanh trên tuyến 4 giao lộ

Đồ án cuối kỳ môn **Hệ thống giao thông thông minh (ATMS / AATC)** — Nhóm 2. Ứng dụng Python/Pygame mô phỏng tuyến một chiều **A → B → C → D** để trả lời câu hỏi: với cùng chu kỳ đèn và cùng lịch xe vào tuyến, việc phối hợp độ lệch pha (*Time-Based Coordination – TBC / Green Wave*) so với đồng pha cố định (*Pretimed / Baseline*) cải thiện như thế nào tới thời gian hành trình (`T_ave`), độ trễ (`d`), số lần dừng (`Stops`), tốc độ trung bình không gian (`u_s`), thông lượng (`q`) và mật độ (`k`)?

## Thành viên và phân công của Nhóm 2

| STT | Họ và tên | MSSV | Vai trò và nội dung phụ trách | Đóng góp |
|---:|---|---|---|---:|
| 1 | Đậu Văn Hoàng | `074207006871` | Trưởng nhóm. Phụ trách Chương 1 và Chương 6, hỗ trợ phát triển demo và biên soạn tiểu luận. | 100% |
| 2 | Lê Minh Như | `077306006704` | Phụ trách Chương 2 và phát triển chính ứng dụng mô phỏng. | 100% |
| 3 | Hoàng Công Minh Tâm | `045206008142` | Phụ trách Chương 3 về phân tích và thiết kế hệ thống mô phỏng. | 100% |
| 4 | Đỗ Văn Long | `054205002454` | Phụ trách Chương 5 về kiểm thử và đánh giá kết quả mô phỏng, kiểm thử và cải tiến demo. | 100% |
| 5 | Huỳnh Nguyễn Bảo Long | `077205002692` | Phụ trách Chương 4 về cài đặt hệ thống. | 100% |

## 1. Cài đặt và chạy trên Windows

Dự án yêu cầu **Python 3.10 trở lên** (nhóm kiểm thử trên Python 3.12.10 và Pygame 2.6.1). Mở PowerShell tại thư mục dự án chứa `main.py` (trong File Explorer có thể gõ `powershell` vào thanh địa chỉ rồi nhấn Enter) và chạy lần đầu:

```powershell
Get-Item .\main.py, .\config\settings.py, .\requirements.txt
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
.\.venv\Scripts\python.exe .\main.py
```

*(Nếu máy cài nhiều bản Python dùng trình khởi chạy `py`, có thể thay dòng tạo môi trường bằng `py -3.12 -m venv .venv`.)*

**Những lần chạy sau**, mở PowerShell tại thư mục chứa `main.py` và chạy:

```powershell
.\.venv\Scripts\python.exe .\main.py
```

| Thông báo trên Windows | Cách xử lý |
|---|---|
| Không tìm thấy `main.py` hoặc `requirements.txt` | Kiểm tra lại thư mục làm việc hiện tại (`cd` vào đúng thư mục `green_wave_demo` chứa cả hai tệp). |
| `ModuleNotFoundError: No module named 'config'` | Kiểm tra thư mục `config\settings.py` nằm cùng cấp với `main.py`; nếu thiếu thì `git clone` hoặc giải nén lại toàn bộ dự án. |
| `No Python at ...` khi kích hoạt `.venv` | Thư mục `.venv` được sao chép từ máy khác. Xóa `.venv` cũ rồi tạo mới bằng `python -m venv .venv` và cài lại `requirements.txt`. |

## 2. Hai lượt chạy để trình bày demo

1. **Kiểm chứng một xe (`SINGLE`).** Nhấn **`1` → `G` → `Enter`**. Quan sát thanh hành trình khi xe qua B và hoàn thành tại D. Với cấu hình mặc định, xe qua A lúc `0 s`, B lúc `50 s`, C lúc `100 s`, D lúc `150 s` — đi hết `1.500 m` trong `150 s`, dừng `0` lần, `u_s = 36,0 km/h`.
2. **Đánh giá nhiều xe (`MULTI`).** Chọn **Nhiều xe → So sánh 2 tuyến → MEDIUM** (hoặc **HIGH**) **→ Chạy / Tiếp tục**. Tuyến trên chạy **Baseline**, tuyến dưới chạy **Green Wave** trên cùng đồng hồ và lưu lượng đầu vào, kèm bảng đối chiếu `% cải thiện` 6 chỉ số ITS. Nhấn **`Space`** để tạm dừng đọc hàng chờ ở cùng thời điểm; chạy đến `600 s` rồi nhấn **`E`** để xuất số liệu cuối lượt.

| Thao tác | Phím tắt |
|---|---|
| Chạy hoặc tiếp tục / bật tắt tạm dừng | `Enter` để chạy; `Space` để chạy hoặc tạm dừng |
| Đặt lại đồng hồ và thống kê | `R` |
| Một xe / Nhiều xe | `1` / `2` |
| Baseline / Green Wave / So sánh 2 tuyến | `B` / `G` / `C` |
| Đổi mức lưu lượng ở chế độ Nhiều xe | `F` hoặc nhấp `LOW`, `MEDIUM`, `HIGH` |
| Giảm / tăng tốc độ phát từ `1×` đến `20×` | `↓` / `↑` |
| Xuất CSV / Lưu cấu hình JSON / Tải cấu hình JSON | `E` / `S` / `L` |
| Thoát | `Esc` |

Tốc độ phát chỉ thay đổi tốc độ quan sát, không làm sai lệch vật lý (`dt = 0,05 s`). **Lưu JSON** ghi cấu hình chuẩn ITS vào `results/scenario.json` (tương thích ngược định dạng cũ); **Tải JSON** khởi tạo lượt mới ở trạng thái tạm dừng, đồng hồ về `0`.

## 3. Vì sao đèn D có độ lệch pha 30 s?

Ba đoạn AB, BC, CD đều dài `500 m` (tổng `L = 1.500 m`). Ở vận tốc thiết kế `V = 10 m/s` (`36 km/h`), xe cần `50 s` cho mỗi đoạn. Chu kỳ đèn là `C = 120 s`, gồm `G = 40 s` xanh, `Y = 3 s` vàng và `R = 77 s` đỏ. Xe đến nút D ở giây `150`, tức giây thứ `30` của chu kỳ kế tiếp (`150 mod 120 = 30`). Do đó, lấy A làm mốc, độ lệch pha tại từng giao lộ bằng:

$$O_i = \left(\frac{\sum L_j}{V}\right) \bmod C$$

| Phương án | Độ lệch pha A/B/C/D | Băng thông xanh (`BW`) & Hiệu suất (`BE`) |
|---|---|---|
| **Baseline (Pretimed)** — bốn đèn đồng pha | `0 / 0 / 0 / 0 s` | `BW = 0 s` (`BE = 0%`) |
| **Green Wave (TBC)** — phối hợp theo thời gian đi | `0 / 50 / 100 / 30 s` | `BW = 40 s` (`BE = 33,3%`) |

Ở chế độ nhiều xe, ba mức lưu lượng đầu vào giả định `LOW`, `MEDIUM`, `HIGH` tương ứng `q_in = 180`, `600` và `1.800 xe/h` (giãn cách sinh xe `h = 3600 / q_in` lần lượt `20`, `6` và `2 s/xe`). Mô hình dùng một làn, một chiều, xếp hàng FIFO (giãn cách an toàn `7 m`), dừng ở đèn vàng hoặc đỏ và khởi hành tức thời; kết quả đánh giá áp dụng trong phạm vi cấu hình mô phỏng này.

## 4. Lấy số liệu cho Chương 5

**Xuất tại thời điểm đang xem.** Nhấn **`E`** (hoặc nút **Xuất CSV**) để ghi 3 tệp CSV vào thư mục `Downloads` (khi **So sánh 2 tuyến** sẽ ghi 6 tệp, mỗi phương án một bộ). Nếu tệp cùng tên đang mở trong Excel/WPS, ứng dụng tự động thêm hậu tố `_2`, `_3`… để không bị gián đoạn. Ghi lại thời điểm đồng hồ nếu xuất giữa lượt.

**Tạo bảng đối chứng cuối lượt (`600 s`).** Chạy từ thư mục dự án:

```powershell
.\.venv\Scripts\python.exe .\main.py --compare
```

Lệnh chạy đủ **8 kịch bản** (`SINGLE` 2 phương án + `MULTI` 3 mức `LOW`/`MEDIUM`/`HIGH` × 2 phương án), mỗi lượt `600 s`, xuất ra bảng chung `results/comparison.csv` cùng 24 tệp chi tiết (`UTF-8 BOM`, mở trực tiếp không lỗi font trong Excel/WPS):

| Tệp | Vai trò và đại lượng chính |
|---|---|
| `results/comparison.csv` | Bảng tổng hợp cả 8 kịch bản cuối lượt (`600 s`) — nguồn trực tiếp cho **Bảng 5.2** và **Hình 5.2** trong Chương 5. |
| `*_summary.csv` | Chỉ số tổng hợp toàn tuyến theo ký hiệu ITS: `BW`, `BE`, `BC`, `T_ave`, `d_cho_tuyen_s`, `d_cho_vao_lan_s`, `Stops`, `u_s` (SMS), `q`, `k`, tỷ lệ không dừng và hàng chờ `Queue_A..D`. |
| `*_vehicles.csv` | Nhật ký vi mô từng xe: thời điểm lên lịch, vào làn, hoàn thành, tốc độ riêng, độ trễ vào làn, độ trễ trên tuyến và trạng thái đi suốt không dừng. |
| `*_events.csv` | Nhật ký từng sự kiện qua 4 giao lộ A, B, C, D (`t_den_du_kien_s`, `t_den_thuc_te_s`, `t_qua_vach_s`, `d_tai_nut_s`, màu đèn) — dùng để dựng biểu đồ Thời gian – Không gian (*Time–Space Diagram*). |

**Lưu ý đọc bảng kết quả:** `T_ave`, `d_cho_tuyen_s`, `Stops` và `u_s` (SMS) được tính trên nhóm xe đã hoàn thành (`N_hoan_thanh`), không trộn xe đang chạy hoặc xe chờ vào làn (`N_cho_vao_lan`). Dấu `—` xuất hiện khi chưa có xe nào qua hết nút D.

## 5. Đối chiếu hình ảnh trong tiểu luận (Chương 5 & Phụ lục E)

- **Hình 5.1 – 5.4 (Chương 5):** Tổng hợp và đối chiếu định lượng từ `results/comparison.csv`, `SINGLE_*_events.csv` (biểu đồ Thời gian – Không gian) và ảnh chụp giao diện `So sánh 2 tuyến (MEDIUM)` / `SINGLE – GREEN_WAVE`.
- **Hình 5.5 – 5.12 (Chương 5):** Ảnh chụp trực tiếp quá trình mô phỏng minh họa hành trình xe tham chiếu (qua B, hoàn thành D), phân bố hàng chờ ở mức `LOW`/`HIGH` và đối chiếu giữa lượt (`Hình 5.11` tại giây `331,75` mức `HIGH`: `137` xe dừng ở Baseline vs `1` xe ở Green Wave; `Hình 5.12` tại `451,70 s` và `531,50 s` minh họa bảng chỉ số khi đã có xe về đích). Khi báo cáo mức cải thiện cuối lượt, đối chiếu chuẩn theo **Bảng 5.2** và `results/comparison.csv` ở `600 s`.
- **Phụ lục E (`Hình E.1` – `E.4`):** Ghi nhận trình tự hành trình xe tham chiếu qua 4 giao lộ `A (0 s) → B (50 s) → C (100 s) → D (150 s)`.

## 6. Kiểm thử tự động và tài liệu nhóm

Chạy toàn bộ **48 unit test** (phủ offset, tín hiệu, xe/hàng chờ, JSON, đại lượng ITS/CSV và giao diện):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

Tài liệu kỹ thuật trong thư mục `docs/`:
- [Cấu trúc dự án](docs/01_CAU_TRUC_DU_AN.md)
- [Luồng xử lý mô phỏng](docs/02_LUONG_XU_LY.md)
- [Các hàm cần đối chiếu với mã nguồn](docs/03_BANG_HAM_QUAN_TRONG.md)
- [Giải thích toàn bộ công thức ITS từ con số 0](docs/04_GIAI_THICH_CONG_THUC_TU_CON_SO_0.md)
- [Câu hỏi ôn vấn đáp](docs/05_HUONG_DAN_VAN_DAP.md)
- [Đối chiếu nội dung báo cáo](docs/08_DE_XUAT_SUA_BAO_CAO.md)
