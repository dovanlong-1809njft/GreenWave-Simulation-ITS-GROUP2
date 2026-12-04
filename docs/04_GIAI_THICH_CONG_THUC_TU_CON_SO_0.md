# CẨM NANG GIẢI THÍCH TOÀN BỘ CÔNG THỨC ITS TỪ CON SỐ 0

> **Dành cho người mới bắt đầu (kiến thức nền = 0):** Tài liệu này giải thích từng công thức xuất hiện trong **Chương 5 tiểu luận** và trong **chương trình demo `green_wave_demo`** theo ngôn ngữ đời thường: *tại sao có công thức đó, ý nghĩa là gì, ngoài đời thực nó tương đương cái gì, và thay số thật từ demo ra sao*.

---

## 0. Bức tranh lớn trong 60 giây (đọc trước khi xem công thức)

Hãy tưởng tượng bạn đang đi xe máy trên một con đường thẳng 1 chiều dài **1,5 km (1.500 m)**, có **4 ngã tư đèn đỏ** cách đều nhau 500 m:

```text
  [Nút A: 0 m] ---- 500 m ----> [Nút B: 500 m] ---- 500 m ----> [Nút C: 1000 m] ---- 500 m ----> [Nút D: 1500 m]
   (Vào tuyến)                                                                                    (Thoát tuyến)
```

- Xe chạy đều với vận tốc thiết kế **V = 10 m/s = 36 km/h**.
- Cả 4 ngã tư đều dùng chung một nhịp đèn **120 giây (2 phút)**: **40 s Xanh → 3 s Vàng → 77 s Đỏ**.
- Chương trình so sánh đúng **2 cách cài đèn**:
  1. **Baseline (Đồng pha – Pretimed):** Cả 4 đèn bật xanh **cùng 1 lúc**. Nghe tưởng hợp lý, nhưng xe đi từ A sang B mất **50 giây**, trong khi đèn xanh chỉ sáng **40 giây** → xe vừa tới B thì đèn B đã chuyển sang Đỏ được 10 giây, buộc phải đứng chờ 70 giây! Tới C và D bị y chang!
  2. **Green Wave (Làn sóng xanh – TBC):** Cài cho đèn B bật xanh **trễ hơn A đúng 50 giây**, đèn C trễ hơn B 50 giây, đèn D trễ hơn C 50 giây. Kết quả là xe cứ đi 36 km/h thì **tới ngã tư nào cũng vừa đúng lúc đèn bật Xanh**, đi một mạch từ A tới D không phải dừng lần nào!

### Bảng tra nhanh 12 đại lượng (1 dòng = hiểu ngay)

| Nhóm | Ký hiệu | Tên gọi | Hiểu nôm na ngoài đời | Cao hay thấp là tốt? | Nằm ở đâu trong Demo / CSV |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Đèn** | $C, G, Y, R$ | Chu kỳ & pha đèn | 1 vòng đèn dài 120 s (Xanh 40 / Vàng 3 / Đỏ 77) | Tham số đầu vào | `C_chu_ky_s`, `G_xanh_s` |
| **1. Đèn** | $O_i$ | Độ lệch pha (*Offset*) | Đèn sau bật xanh trễ hơn đèn A bao nhiêu giây | Tính đúng theo $L, V, C$ | `Offset_ABCD_s` (`0/50/100/30`) |
| **1. Đèn** | $p_i(t)$ | Pha đèn tức thời | Đèn nút $i$ đang ở giây thứ mấy trong vòng 120 s | Dùng để biết màu đèn | Bộ đếm dưới 4 đèn trên UI |
| **2. Sóng xanh** | $BW$ | Băng thông xanh (*Bandwidth*) | "Cửa sổ thời gian" để cả đoàn xe đi lọt 4 đèn | **Càng cao càng tốt** | `BW_bang_thong_s` (`40 s`) |
| **2. Sóng xanh** | $BE$ | Hiệu suất băng thông | Bao nhiêu % của 1 chu kỳ là làn sóng xanh | **Càng cao càng tốt** | `BE_hieu_suat_pct` (`33,3%`) |
| **2. Sóng xanh** | $h$ và $BC$ | Giãn cách xe & Năng lực sóng xanh | Bao nhiêu giây có 1 xe tới; tối đa lọt bao nhiêu xe/h | $BC$ **càng cao càng tốt** | `h_headway_s`, `BC_nang_luc_xe_h` |
| **3. Tài xế** | $T_{\text{ave}}$ | Thời gian hành trình TB | Trung bình mất bao nhiêu giây đi từ A qua D | **Càng thấp càng tốt** | Thẻ `T_ave`, `T_ave_hanh_trinh_s` |
| **3. Tài xế** | $d_{\text{tuyến}}, d_{\text{nguồn}}$ | Độ trễ chờ đèn | Thời gian đứng chờ oan (dọc tuyến vs trước vạch A) | **Càng thấp càng tốt** | Thẻ `d`, `d_cho_tuyen_s`, `d_cho_vao_lan_s` |
| **3. Tài xế** | $Stops$ | Số lần dừng TB | Trung bình 1 xe phải bóp phanh dừng đèn đỏ mấy lần | **Càng gần 0 càng tốt** | Thẻ `Stops`, `Stops_tb_lan_dung` |
| **4. Toàn tuyến** | $u_s$ (SMS) | Tốc độ TB không gian | Tốc độ thật sự của cả chuyến đi (tính cả lúc dừng đèn) | **Càng gần 36 km/h càng tốt** | Thẻ `u_s`, `u_s_SMS_kmh` |
| **4. Toàn tuyến** | $q$ | Thông lượng thực đo | Trong 1 giờ thoát được bao nhiêu xe qua nút cuối D | **Càng cao càng tốt** | Thẻ `q`, `q_thong_luong_xe_h` |
| **4. Toàn tuyến** | $k$ | Mật độ giao thông | Chụp ảnh từ trên cao: trung bình có mấy xe trên 1 km | **Thấp (đỡ ùn tắc)** | Thẻ `k`, `k_mat_do_xe_km` |

---

## NHÓM 1: CÔNG THỨC ĐIỀU KHIỂN ĐÈN TÍN HIỆU

### Công thức 1: Chu kỳ đèn ($C$)
$$C = G + Y + R$$

- **Ký hiệu:**
  - $C$ (*Cycle*): Tổng thời gian 1 vòng lặp của đèn (đơn vị: giây).
  - $G$ (*Green*): Thời gian đèn Xanh (40 s).
  - $Y$ (*Yellow*): Thời gian đèn Vàng (3 s).
  - $R$ (*Red*): Thời gian đèn Đỏ (77 s).
- **Tại sao có công thức này?** Đơn giản là cộng 3 pha lại thành 1 vòng khép kín: `40 + 3 + 77 = 120 s`.
- **Tại sao cả 4 đèn bắt buộc phải có cùng chu kỳ $C = 120\text{ s}$?**
  - Nếu đèn A quay 1 vòng 120 s mà đèn B quay 1 vòng 100 s thì chúng sẽ bị **lệch nhịp liên tục** (giống 2 cái đồng hồ chạy nhanh chậm khác nhau), không thể giữ làn sóng xanh lâu dài được.
- **Trong Demo:** Khai báo trong `config/settings.py` (`green_time=40`, `yellow_time=3`, `red_time=77`, `cycle_time=120`) và kiểm tra hợp lệ ở `Settings.validate()`.

---

### Công thức 2: Độ lệch pha điều phối (*Offset* — $O_i$)
$$O_i = \left(\sum_{j=1}^{i} \frac{L_j}{V}\right) \bmod C$$

Đây là **công thức quan trọng nhất của cả đề tài**. Nhìn ký hiệu $\sum$ và $\bmod$ hơi sợ, nhưng bản chất chỉ là **toán lớp 5 + cách xem đồng hồ**!

- **Tại sao có $\dfrac{\sum L_j}{V}$?**
  - Toán lớp 5: $\text{Thời gian} = \dfrac{\text{Quãng đường}}{\text{Vận tốc}}$.
  - $\sum L_j$ chỉ là **tổng quãng đường từ nút A đến nút $i$**:
    - Đến A: `0 m` → mất `0 / 10 = 0 s`.
    - Đến B: `500 m` → mất `500 / 10 = 50 s`.
    - Đến C: `500 + 500 = 1.000 m` → mất `1000 / 10 = 100 s`.
    - Đến D: `500 + 500 + 500 = 1.500 m` → mất `1500 / 10 = 150 s`.
- **Tại sao phải lấy phần dư `mod C` (chia cho 120 lấy số dư)?**
  - Hãy nghĩ tới **đồng hồ treo tường 12 giờ**: 15 giờ chiều thực ra kim đồng hồ chỉ số **3**, vì `15 chia 12 dư 3` (`15 mod 12 = 3`).
  - Đèn tín hiệu cũng quay vòng mỗi **120 giây**. Nút D cần bật xanh lúc **150 giây**, nhưng `150` đã vượt quá 1 vòng `120`:
    $$150 \bmod 120 = 30\text{ s}$$
  - Nghĩa là ta cài đèn D bật xanh ở giây **30** của mỗi vòng → thì nó sẽ bật xanh vào các giây `30, 150, 270, 390...`. Vậy đúng giây **150** khi xe tới D, đèn D **vừa khít bật xanh**!
- **Ý nghĩa:** Cho biết mỗi ngã tư phải bật xanh trễ hơn ngã tư gốc A bao nhiêu giây để đón đúng nhịp xe tới.
- **Ngoài đời thực:** Giống cách kỹ sư giao thông lập trình tủ điều khiển đèn dọc đại lộ (như Võ Văn Kiệt, Phạm Văn Đồng ở TP.HCM hay các trục chính ở Hà Nội) để chạy đúng tốc độ khuyến nghị sẽ gặp toàn đèn xanh.
- **Trong Demo:**
  - Hàm `calculate_offsets()` trong [core/offset_calculator.py](file:///c:/Users/MSI/Downloads/GreenWave/green_wave_demo/core/offset_calculator.py).
  - Kết quả thật: **Baseline** = `0/0/0/0 s`, **Green Wave** = `0/50/100/30 s` (hiển thị ngay trên thanh tiêu đề tuyến và cột `Offset_ABCD_s` trong CSV).

---

### Công thức 3: Pha đèn tức thời tại thời điểm $t$ ($p_i(t)$)
$$p_i(t) = (t - O_i) \bmod C$$

- **Tại sao có công thức này?**
  - Giả sử đồng hồ mô phỏng đang chạy tới giây $t$, máy tính cần trả lời câu hỏi: *"Ngay giây này, đèn ở nút $i$ đang màu gì và còn mấy giây nữa thì đổi màu?"*
  - Vì đèn $i$ bắt đầu vòng quay trễ hơn mốc 0 một đoạn $O_i$, ta lấy `t - O_i` rồi chia lấy dư cho `120` để quy về một số nằm trong khoảng `[0, 120)`.
- **Quy đổi $p_i(t)$ ra màu đèn & bộ đếm giây:**
  - Nếu $0 \le p_i < 40$: **Đèn XANH** (còn lại $40 - p_i$ giây).
  - Nếu $40 \le p_i < 43$: **Đèn VÀNG** (còn lại $43 - p_i$ giây).
  - Nếu $43 \le p_i < 120$: **Đèn ĐỎ** (còn lại $120 - p_i$ giây).
- **Thay số thật (khi xe tham chiếu đi 500 m tới nút B đúng lúc `t = 50 s`):**
  - **Baseline** ($O_B = 0$): $p_B(50) = (50 - 0) \bmod 120 = 50$. Vì `43 ≤ 50 < 120` → **ĐÈN ĐỎ!** Còn phải đợi `120 - 50 = 70 s` mới xanh!
  - **Green Wave** ($O_B = 50$): $p_B(50) = (50 - 50) \bmod 120 = 0$. Vì `0 ≤ 0 < 40` → **Vừa đúng bật ĐÈN XANH**, còn nguyên `40 s`!
- **Trong Demo:** Hàm `TrafficSignal.get_state_at(t)` và `remaining_time(t)` trong [models/traffic_signal.py](file:///c:/Users/MSI/Downloads/GreenWave/green_wave_demo/models/traffic_signal.py). Số giây còn lại hiện ngay trên nhãn `Xanh • 40 s` dưới mỗi giao lộ.

---

## NHÓM 2: ĐO "ĐỘ RỘNG" CỦA LÀN SÓNG XANH ($BW$, $BE$, $BC$)

### Công thức 4: Băng thông xanh ($BW$ — *Bandwidth*)
- **Định nghĩa dễ hiểu:** Là khoảng thời gian liên tục (tính bằng giây) trong 1 chu kỳ mà **nếu xe xuất phát từ nút A trong khoảng thời gian đó**, xe sẽ chạy thẳng một lèo qua hết A, B, C, D mà **không gặp đèn đỏ nào**.
- **Ngoài đời thực:** Hãy tưởng tượng làn sóng xanh giống như một **đoàn tàu chạy qua 4 cổng chắn**:
  - Xe đi đầu xuất phát lúc `t = 0 s` (vừa bật xanh A) → qua B lúc `50 s`, C lúc `100 s`, D lúc `150 s`.
  - Xe đi cuối cùng của đoàn xuất phát lúc `t = 40 s` (vừa sát cuối xanh A) → qua B lúc `90 s` (vừa sát cuối xanh B!), C lúc `140 s`, D lúc `190 s`.
  - Khoảng cách thời gian giữa xe đầu và xe cuối đó chính là **băng thông $BW = 40 - 0 = 40\text{ s}$** (chính là dải màu xanh nhạt chạy chéo trên **Hình 5.3** trong Chương 5!).
- **Tại sao Baseline có $BW = 0\text{ s}$?**
  - Vì ở Baseline, xe xuất phát bất kỳ lúc nào trong khoảng xanh của A (`0 → 40 s`), sau `50 s` tới B sẽ rơi vào giây `50 → 90 s` — lúc đó đèn B đang **Đỏ từ giây 43 đến 120**! Không có lấy 1 giây nào thông suốt được cả 4 đèn → $BW = 0\text{ s}$.
- **Trong Demo:** Hàm `_circular_bandwidth()` trong [analytics/traffic_analyzer.py](file:///c:/Users/MSI/Downloads/GreenWave/green_wave_demo/analytics/traffic_analyzer.py) quy đổi khoảng xanh của cả 4 đèn về cùng hệ quy chiếu nút A rồi tính độ dài phần giao chung trên vòng tròn 120 s.

---

### Công thức 5: Hiệu suất băng thông ($BE$ — *Band Efficiency*)
$$BE = \frac{BW}{C} \times 100\%$$

- **Tại sao có công thức này?**
  - Nếu chỉ nói "$BW = 40\text{ s}$", người nghe chưa biết 40 giây là **nhiều hay ít** (40 s trong chu kỳ 60 s là rất lớn, nhưng 40 s trong chu kỳ 200 s lại là nhỏ). Chia cho chu kỳ $C$ rồi nhân 100% giúp chuẩn hóa thành tỷ lệ phần trăm dễ so sánh.
- **Ý nghĩa:** Trong toàn bộ thời gian 1 chu kỳ đèn, có bao nhiêu % thời gian được dùng làm làn sóng xanh thông suốt.
- **Thay số thật từ Demo:**
  - **Baseline:** $BE = \dfrac{0}{120} \times 100\% = \mathbf{0\%}$.
  - **Green Wave:** $BE = \dfrac{40}{120} \times 100\% = \mathbf{33{,}33\%}$ (đạt tối đa lý thuyết vì đèn xanh ở mỗi nút vốn chỉ chiếm $40/120 = 33{,}33\%$!).
- **Trong Demo:** Hiển thị ở thanh tiêu đề tuyến (`BW=40s (BE=33.3%)`) và cột `BE_hieu_suat_pct` trong CSV.

---

### Công thức 6: Giãn cách sinh xe ($h$ — *Headway*) và Năng lực băng thông ($BC$ — *Band Capacity*)
$$h = \frac{3600}{q_{\text{in}}} \quad (\text{giây/xe}) \qquad ; \qquad BC = \frac{BW}{C} \times q_{\text{in}} = \frac{BW}{h} \times \frac{3600}{C} \quad (\text{xe/giờ})$$

- **Tại sao có số `3600`?** Vì **1 giờ = 60 phút × 60 giây = 3.600 giây**.
  - Nếu lưu lượng đầu vào là $q_{\text{in}} = 600\text{ xe/giờ}$ (`MEDIUM`), thì trung bình cứ `3600 / 600 = 6 giây` sẽ có 1 xe tới đầu đường A → $h = 6{,}0\text{ s/xe}$.
  - Tương tự: `LOW` (`180 xe/h`) → $h = 20{,}0\text{ s/xe}$; `HIGH` (`1800 xe/h`) → $h = 2{,}0\text{ s/xe}$.
- **Tại sao có công thức $BC$?** Hiểu từng bước cực dễ:
  - Mỗi chu kỳ 120 s, làn sóng xanh mở cửa được $BW = 40\text{ s}$.
  - Cứ $h = 6\text{ s}$ có 1 xe tới, nên trong 1 chu kỳ có $\dfrac{BW}{h} = \dfrac{40}{6} \approx 6{,}67$ xe rơi đúng vào làn sóng xanh.
  - Một giờ có $\dfrac{3600}{120} = 30$ chu kỳ đèn.
  - Nhân lên: $6{,}67 \times 30 = \mathbf{200\text{ xe/giờ}}$! (Cũng chính là $\dfrac{40}{120} \times 600 = 200\text{ xe/giờ}$).
- **Ý nghĩa:** Cho biết tối đa có bao nhiêu xe/giờ đi lọt qua hành lang làn sóng xanh không dừng khi dòng xe tới đều.
- **Thay số thật từ Demo (`Green Wave`):**
  - `LOW` (`180 xe/h`): $BC = 60\text{ xe/h}$.
  - `MEDIUM` (`600 xe/h`): $BC = 200\text{ xe/h}$.
  - `HIGH` (`1800 xe/h`): $BC = 600\text{ xe/h}$.
  - (Còn `Baseline` vì $BW = 0$ nên $BC = 0\text{ xe/h}$ ở mọi mức!).

---

## NHÓM 3: CÁC CHỈ SỐ TRẢI NGHIỆM CỦA TÀI XẾ ($T_{\text{ave}}$, $d$, $Stops$)

### Công thức 7: Thời gian hành trình lý thuyết ($T_{\text{lý thuyết}}$) và trung bình ($T_{\text{ave}}$)
$$T_{\text{lý thuyết}} = \frac{L_{\text{tuyến}}}{V} = \frac{1500}{10} = 150\text{ s}$$
$$T_{\text{ave}} = \frac{1}{N_{\text{done}}} \sum_{m=1}^{N_{\text{done}}} \left(t_{\text{rời D},\, m} - t_{\text{vào A},\, m}\right)$$

- **Tại sao có công thức này?**
  - $T_{\text{lý thuyết}} = 150\text{ s}$ (2 phút rưỡi) là **mốc hoàn hảo không thể nhanh hơn nữa** nếu xe đi hết 1.500 m với vận tốc 10 m/s mà không gặp bất kỳ đèn đỏ hay cản trở nào.
  - $T_{\text{ave}}$ là trung bình cộng thời gian đi thực tế của toàn bộ $N_{\text{done}}$ xe đã hoàn thành chặng A → D.
- **Ngoài đời thực:** Giống thời gian thực tế app Google Maps / Grab báo bạn đi từ đầu đường đến cuối đường (ví dụ: không kẹt mất 2,5 phút, gặp 3 đèn đỏ mất 6 phút!).
- **Thay số thật từ Demo (`MULTI – MEDIUM`, `T = 600 s`):**
  - **Baseline:** $T_{\text{ave}} = \mathbf{356{,}57\text{ s}}$ (~6 phút).
  - **Green Wave:** $T_{\text{ave}} = \mathbf{153{,}49\text{ s}}$ (~2,55 phút — giảm **57,0%**, gần sát mốc lý thuyết 150 s!).
- **Trong Demo:** Thẻ `T_ave • Hành trình (s)` trên giao diện và cột `T_ave_hanh_trinh_s` trong CSV (`TrafficAnalyzer.summarize`).

---

### Công thức 8: Độ trễ chờ trên tuyến ($d_{\text{tuyến}}$) và Độ trễ chờ vào làn ($d_{\text{nguồn}}$)
$$d_{\text{tuyến}} = T_{\text{ave}} - T_{\text{lý thuyết}} \qquad ; \qquad d_{\text{nguồn}} = \frac{1}{N_{\text{done}}} \sum_{m=1}^{N_{\text{done}}} \left(t_{\text{vào A},\, m} - t_{\text{yêu cầu},\, m}\right)$$

- **Tại sao có công thức này?**
  - Thời gian bạn **mất oan** trên tuyến A → D chính là: `Thời gian đi thực tế − Thời gian lý thuyết nếu không phải dừng`.
  - Ví dụ ở chế độ `SINGLE`: Baseline đi mất `360 s`, đáng ra chỉ mất `150 s` → mất oan `360 - 150 = 210 s` (đúng bằng 3 lần dừng đèn đỏ × 70 s tại B, C, D!).
- **Tại sao Demo tách riêng $d_{\text{tuyến}}$ và $d_{\text{nguồn}}$? (Cực hay để ghi điểm khi vấn đáp!)**
  - $d_{\text{nguồn}}$ là thời gian xe phải đứng chờ **ngoài vạch A** trước khi vào tuyến (vì đèn A đang đỏ 77 s/chu kỳ hoặc xe trước chưa đi đủ 7 m).
  - $d_{\text{tuyến}}$ là thời gian xe bị đứng chờ **sau khi đã qua vạch A** (tại các nút B, C, D).
  - **Chứng minh rõ bản chất khoa học:** Ở `MEDIUM`, Green Wave giảm $d_{\text{tuyến}}$ từ **206,57 s → 3,49 s** (gần như xóa sạch 98,3% độ trễ dọc tuyến!), trong khi $d_{\text{nguồn}}$ vẫn khoảng **23,98 s** vì bản thân đèn A chỉ mở xanh 1/3 chu kỳ (nút cổ chai đầu tuyến). Tách ra giúp ta **không đổ oan** độ trễ ở cửa vào A cho thuật toán phối hợp dọc tuyến!
- **Trong Demo:** Thẻ `d • Chờ tuyến (s)` trên giao diện; cột `d_cho_tuyen_s` và `d_cho_vao_lan_s` trong CSV.

---

### Công thức 9: Số lần dừng trung bình ($Stops$) và Tỷ lệ xe đi suốt không dừng
$$Stops = \frac{\sum_{m=1}^{N_{\text{done}}} \text{số lần dừng của xe } m}{N_{\text{done}}} \qquad ; \qquad \text{Tỷ lệ không dừng} = \frac{\text{Số xe có } Stops = 0}{N_{\text{done}}} \times 100\%$$

- **Tại sao có công thức này?** Hai tuyến đường có thể có cùng thời gian chờ, nhưng tuyến phải dừng – khởi hành 3 lần tốn xăng, mòn phanh, thải khí CO₂ và gây ức chế hơn nhiều so với đi thẳng 1 mạch.
- **Thay số thật từ Demo (`MULTI – MEDIUM`):**
  - **Baseline:** $Stops = \mathbf{3{,}04\text{ lần/xe}}$ (mỗi xe trung bình dính cả 3 đèn đỏ B, C, D; **0,0%** xe đi suốt).
  - **Green Wave:** $Stops = \mathbf{0{,}04\text{ lần/xe}}$ (**95,5%** xe đi một mạch từ A tới D không phải dừng lần nào!).
- **Trong Demo:** Thẻ `Stops • Lần dừng TB` và dòng `Không dừng: ...%` trên giao diện; cột `Stops_tb_lan_dung`, `ty_le_khong_dung_pct` trong CSV.

---

## NHÓM 4: BA ĐẠI LƯỢNG VĨ MÔ KINH ĐIỂN CỦA MÔN ITS ($u_s$, $q$, $k$)

Trong môn Hệ thống Giao thông Thông minh (Bài giảng 02), **mọi dòng giao thông đều được mô tả bằng bộ 3 đại lượng vàng: Tốc độ ($u_s$) – Thông lượng ($q$) – Mật độ ($k$)**.

### Công thức 10: Tốc độ trung bình không gian ($u_s$ — *Space Mean Speed / SMS*)
$$u_s = \frac{L_{\text{tuyến}}}{T_{\text{ave}}} \quad (\text{m/s}) \qquad \Longrightarrow \qquad u_s\,(\text{km/h}) = \frac{L_{\text{tuyến}}}{T_{\text{ave}}} \times 3{,}6$$

- **Tại sao nhân `3,6` để đổi từ m/s sang km/h?**
  - `1 m/s` = đi 1 mét trong 1 giây → trong 1 giờ (3.600 giây) đi được `3.600 m = 3,6 km` → `1 m/s = 3,6 km/h`. Do đó `10 m/s = 36 km/h`.
- **Tại sao lại gọi là "tốc độ trung bình KHÔNG GIAN" (*Space Mean Speed*) mà không lấy tốc độ xe đang chạy?**
  - Ví dụ siêu dễ hiểu: Xe máy của bạn lúc chạy luôn đi **36 km/h**, nhưng bạn đứng chờ đèn đỏ quá lâu nên đi quãng đường **1,5 km** mất tận **6 phút** (0,1 giờ). Hỏi tốc độ thật sự của chuyến đi là bao nhiêu?
  - Lấy cả quãng đường chia cả thời gian: $1{,}5 / 0{,}1 = \mathbf{15\text{ km/h}}$! Đó chính là $u_s$ — nó phản ánh **trung thực nhất** hiệu quả đi lại trên cả đoạn đường (có tính cả thời gian kẹt đèn).
- **Thay số thật từ Demo (`MULTI – MEDIUM`):**
  - **Baseline:** $u_s = \dfrac{1500}{356{,}57} \times 3{,}6 = \mathbf{15{,}14\text{ km/h}}$ (chưa được một nửa vận tốc thiết kế!).
  - **Green Wave:** $u_s = \dfrac{1500}{153{,}49} \times 3{,}6 = \mathbf{35{,}18\text{ km/h}}$ (tiệm cận vận tốc thiết kế 36 km/h, tăng hơn **2,3 lần**!).
- **Trong Demo:** Thẻ `u_s • SMS (km/h)` trên giao diện; cột `u_s_SMS_ms` và `u_s_SMS_kmh` trong CSV.

---

### Công thức 11: Thông lượng thực đo ($q$ — *Flow Rate*)
$$q = \frac{N_{\text{done}}}{T} \times 3600 \quad (\text{xe/giờ})$$

- **Tại sao có công thức này?**
  - Giống như đo **lưu lượng nước chảy ra khỏi đầu ống**: bạn đứng ở cuối tuyến (nút D), bấm đồng hồ trong thời gian mô phỏng $T = 600\text{ s}$ (10 phút), đếm được $N_{\text{done}}$ xe thoát ra khỏi tuyến.
  - Vì 1 giờ dài gấp **6 lần** 10 phút (`3600 / 600 = 6`), ta nhân lên để quy về đơn vị chuẩn quốc tế **xe/giờ**.
- **Ý nghĩa:** Đo **năng lực thoát xe thật sự** của con đường. $q$ càng cao nghĩa là cùng một mặt đường đó nhưng giải phóng được nhiều xe hơn hẳn.
- **Thay số thật từ Demo (`T = 600 s`, nên $q = N_{\text{done}} \times 6$):**
  - `LOW`: Baseline thoát 8 xe → **48 xe/h** | Green Wave thoát 20 xe → **120 xe/h** (gấp **2,50 lần**).
  - `MEDIUM`: Baseline thoát 27 xe → **162 xe/h** | Green Wave thoát 67 xe → **402 xe/h** (gấp **2,48 lần**).
  - `HIGH`: Baseline thoát 78 xe → **468 xe/h** | Green Wave thoát 194 xe → **1.164 xe/h** (gấp **2,49 lần**).
- **Trong Demo:** Thẻ `q • Thông lượng (xe/h)` trên giao diện; cột `q_thong_luong_xe_h` trong CSV.

---

### Công thức 12: Mật độ giao thông ($k$ — *Density*)
$$k = \frac{N_{\text{active}}}{L_{\text{tuyến}} / 1000} \quad (\text{xe/km})$$

- **Tại sao chia cho $L_{\text{tuyến}} / 1000$?**
  - Chiều dài tuyến $L_{\text{tuyến}} = 1.500\text{ m} = \mathbf{1{,}5\text{ km}}$. Chia số xe đang tồn trên đường ($N_{\text{active}}$) cho `1,5 km` để biết trung bình trên **1 km đường** đang có bao nhiêu xe.
- **Ngoài đời thực:** Hãy tưởng tượng bạn cho flycam bay lên chụp 1 bức ảnh toàn tuyến vào cuối phút thứ 10 rồi đếm số chiếc xe đang nằm trên mặt đường:
  - Nếu đường tắc nghẽn → xe xếp hàng dồn cục trên đường → $N_{\text{active}}$ lớn → **mật độ $k$ rất cao**.
  - Nếu đường thông thoáng → xe vào là đi thoát ra D ngay → còn rất ít xe nằm trên đường → **mật độ $k$ thấp**.
- **Thay số thật từ Demo (`L = 1,5 km`):**
  - `MEDIUM` Baseline: cuối lượt còn **61 xe** kẹt trên đường (`Queue B/C/D = 20/20/20`) → $k = 61 / 1{,}5 = \mathbf{40{,}67\text{ xe/km}}$.
  - `MEDIUM` Green Wave: cuối lượt chỉ còn **21 xe** đang chạy đều (`Queue B/C/D = 0/0/0`) → $k = 21 / 1{,}5 = \mathbf{14{,}00\text{ xe/km}}$ (giảm **65,6%** độ đông đúc!).
  - `HIGH`: Baseline tới **116,67 xe/km** (ùn đặc 175 xe!) vs Green Wave chỉ còn **39,33 xe/km** (59 xe).
- **Ghi chú lý thuyết (Bài giảng 02):** Ở trạng thái dòng xe ổn định liên tục, 3 đại lượng này gắn với nhau qua phương trình cơ bản $q = k \cdot u_s$. Trong demo 600 s có giai đoạn khởi động (*warm-up*) từ đường trống nên $q$, $k$, $u_s$ đều được đo trực tiếp từ dữ liệu chạy thật của mô phỏng chứ không suy ngược.
- **Trong Demo:** Thẻ `k • Mật độ (xe/km)` trên giao diện; cột `k_mat_do_xe_km` trong CSV.

---

## PHẦN 5: MẸO HỌC THUỘC NHANH TRONG 3 PHÚT ĐỂ ĐI VẤN ĐÁP

Bạn chỉ cần nhớ đúng **một chuỗi nhân – quả 4 bước** như sau:

```text
  [1. Cài đèn]             [2. Mở sóng xanh]        [3. Tài xế sướng]         [4. Đường thông thoáng]
  Offset = L/V mod C  --->  BW = 40 s (BE = 33,3%) ---> T_ave giảm 57%       ---> u_s tăng > 2,3 lần (35 km/h)
  (0 / 50 / 100 / 30 s)     (Baseline: BW = 0 s)        d_tuyến giảm > 98%        q thoát xe tăng ~ 2,5 lần
                                                        Stops: 3 -> 0,04          k mật độ giảm ~ 65%
```

### 5 con số "vàng" nên nhớ thuộc lòng (kịch bản chuẩn `MEDIUM – 600 xe/h`, `T = 600 s`)

Nếu giảng viên hỏi *"Em nói nhanh kết quả demo chứng minh được gì?"*, bạn chỉ cần trả lời gọn đúng 30 giây bằng bảng này:

| Chỉ số | Baseline (Đồng pha) | Green Wave (Làn sóng xanh) | Cách nói cực ngắn gọn |
| :--- | :---: | :---: | :--- |
| **Offset** | `0 / 0 / 0 / 0 s` | `0 / 50 / 100 / 30 s` | Tính từ $L/V \bmod C$ (`500/10 = 50 s/đoạn`, `150 mod 120 = 30 s`) |
| **Thời gian $T_{\text{ave}}$** | `356,6 s` | `153,5 s` | Giảm **57%** (gần bằng lý thuyết `150 s`) |
| **Chờ tuyến $d$ & Dừng $Stops$** | `206,6 s` / `3,04 lần` | `3,5 s` / `0,04 lần` | Xóa **98,3%** độ trễ tuyến, **95,5%** xe đi suốt không dừng |
| **Tốc độ $u_s$ (SMS)** | `15,1 km/h` | `35,2 km/h` | Tăng **2,3 lần**, sát vận tốc thiết kế `36 km/h` |
| **Thông lượng $q$ & Mật độ $k$** | `162 xe/h` / `40,7 xe/km` | `402 xe/h` / `14,0 xe/km` | Thoát xe gấp **2,5 lần**, giảm **65,6%** mật độ tồn đọng trên tuyến |

### 3 câu hỏi "bẫy" thầy cô hay hỏi & cách trả lời thông minh

1. **Hỏi:** *"Tại sao `Offset` nút D là `30 s` chứ không phải `150 s`?"*
   - **Đáp:** Vì chu kỳ đèn chỉ dài `C = 120 s` và tự lặp lại liên tục. `150 mod 120 = 30 s`, nên đèn D bật xanh ở giây `30` thì sau đúng 1 chu kỳ (`30 + 120 = 150 s`) nó lại bật xanh đón vừa khít xe tới nút D.
2. **Hỏi:** *"Tại sao Green Wave đi mượt rồi mà vẫn còn `d_nguồn = 24 s` và `12 xe chờ vào làn` ở mức MEDIUM?"*
   - **Đáp:** Vì đó là **nút cổ chai ở đầu tuyến (nút A)**: đèn A chỉ mở xanh `40/120 s` (1/3 chu kỳ) và phải giữ giãn cách an toàn `7 m` giữa các xe. Làn sóng xanh tối ưu hóa di chuyển **dọc tuyến A → D** (hàng chờ B, C, D giảm từ `20/20/20` về `0/0/0`), còn muốn giảm hàng chờ trước nút A thì phải tăng thời lượng xanh $G$ hoặc mở thêm làn.
3. **Hỏi:** *"Vì sao $u_s$ của Baseline chỉ có `15 km/h` dù xe vẫn chạy `36 km/h`?"*
   - **Đáp:** Vì $u_s$ là **Tốc độ trung bình không gian (Space Mean Speed)** = `Quãng đường / Tổng thời gian hành trình` (tính cả thời gian đứng chờ đèn đỏ). Xe chạy 36 km/h nhưng phải đứng chờ 3 đèn đỏ hết 210 s nên đi 1,5 km mất tận 360 s → tốc độ thực tế cả chuyến chỉ còn `15 km/h`.
