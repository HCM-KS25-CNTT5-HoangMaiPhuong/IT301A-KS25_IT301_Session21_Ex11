# Phân tích và thiết kế kỳ nghỉ k đêm rẻ nhất

## 1. Đầu vào và đầu ra

`nightly` là `list[int]` gồm giá theo từng đêm, tính bằng nghìn đồng. Ngày nhận phòng dùng chỉ số từ 0. `k` là số đêm và `budget` là ngân sách, đều là `int`.

| Hàm | Đầu vào | Đầu ra khi có kỳ nghỉ | Trường hợp biên |
|---|---|---|---|
| `window_totals` | `nightly`, `k` | `list[int]` với tổng tại chỉ số `d` ứng với các đêm từ `d` đến `d+k-1` | Tổng bằng nhau xuất hiện riêng ở từng ngày. `k=1` trả danh sách có cùng giá trị với `nightly`. `k=n` trả `[tổng cả bảng]`. `k>n` trả `[]`. |
| `cheapest_stay` | `nightly`, `k` | `tuple[int, int]` gồm ngày nhận phòng và tổng giá | Bằng giá thì lấy ngày sớm hơn. `k=1` chọn đêm rẻ nhất. `k=n` chọn ngày 0 và tổng cả bảng. `k>n` trả `None`. |
| `stays_within` | `nightly`, `k`, `budget` | `list[int]` gồm toàn bộ ngày có tổng `<= budget` theo thứ tự tăng dần | Nếu nhiều ngày cùng giá và vừa ngân sách thì lấy tất cả. `k=1` xét giá từng đêm. `k=n` trả `[0]` nếu vừa ngân sách, nếu vượt trả `[]`. `k>n` trả `[]`. |
| `stay_report` | `nightly`, `k`, `budget` | `list[str]` gồm dòng kỳ nghỉ rẻ nhất và dòng các ngày vừa ngân sách | Cùng quy tắc chọn ngày sớm nhất. Nếu không ngày nào vừa ngân sách, dòng thứ hai ghi `nhận ngày không có ngày nào`. `k=n` chỉ xét ngày 0. `k>n` trả một dòng `{k} đêm: bảng giá chỉ có {n} đêm`. |

Mọi hàm báo `ValueError("số đêm phải lớn hơn 0")` khi `k <= 0`. Với bảng rỗng và `k > 0`, áp dụng quy tắc `k > n`. Với bảng 365.000 đêm và `k=90.000`, các hàm có cùng quy tắc trả kết quả như trường hợp thường, và `cheapest_stay` phải chạy trong 2 giây.

## 2. Quy trình tối ưu bốn bước

1. **Làm bản tính trực tiếp.** Với mỗi ngày nhận phòng `d` từ 0 đến `n-k`, cộng giá của `nightly[d:d+k]` để lấy tổng. Tìm tổng nhỏ nhất theo thứ tự ngày và thu thập các ngày có tổng bằng hoặc thấp hơn ngân sách.
2. **Tìm phần việc lặp.** Hai kỳ nghỉ liền nhau có chung `k-1` đêm. Tính lại cả tổng cho mỗi ngày khiến các giá chung bị cộng nhiều lần.
3. **Dùng cửa sổ trượt.** Tính tổng `k` đêm đầu một lần. Khi đêm `i` vào cửa sổ, đêm `i-k` rời cửa sổ. Tổng mới là `total + nightly[i] - nightly[i-k]`. Khi tìm giá thấp nhất, chỉ cập nhật nếu tổng mới nhỏ hơn tổng tốt nhất.
4. **Đối chiếu.** Trên dữ liệu nhỏ, dùng `[sum(a[d:d+k]) for d in range(len(a)-k+1)]` làm kết quả tham chiếu. So toàn bộ danh sách tổng, cặp ngày và giá thấp nhất, cùng các ngày vừa ngân sách. Bộ test gốc có 300 ca sinh bằng `random.Random(21)` để tái hiện được.

## 3. Giải thuật `window_totals` và lưu đồ

- **B1.** Kiểm tra `k`. Nếu `k <= 0`, báo `ValueError`. Nếu `k > n`, trả danh sách rỗng.
- **B2.** Cộng các giá ở vị trí `0` đến `k-1` vào `total`. Khởi tạo `totals = [total]` cho ngày nhận phòng 0.
- **B3.** Duyệt `i` từ `k` đến `n-1`. Cộng giá ở `i` và trừ giá ở `i-k`, rồi thêm tổng vào `totals`. Sau lần cập nhật này, `total` là tổng của `k` đêm từ `i-k+1` đến `i`.
- **B4.** Trả `totals` có `n-k+1` phần tử.

```mermaid
flowchart TD
    Start([Bắt đầu]) --> CheckK{"k <= 0?"}
    CheckK -->|Có| Error([Báo ValueError])
    CheckK -->|Không| CheckN{"k > n?"}
    CheckN -->|Có| Empty([Trả danh sách rỗng])
    CheckN -->|Không| Init["Tính tổng k đêm đầu, ghi tổng đầu và đặt i = k"]
    Init --> More{"i < n?"}
    More -->|Có| Step["total = total + nightly[i] - nightly[i-k]"]
    Step --> Save["Ghi total, tăng i lên 1"]
    Save --> More
    More -->|Không| Done([Trả danh sách tổng])
```

## 4. Chạy tay với `k=3`

Bảng giá mẫu là `[800, 800, 950, 1200, 1200, 800, 750, 750, 800, 950, 1300, 1300, 850, 700]`. Tổng đầu tiên là `800 + 800 + 950 = 2550`.

| `i` | Thêm `nightly[i]` | Bớt `nightly[i-3]` | Tổng mới | Ngày nhận phòng |
|---:|---:|---:|---:|---:|
| 3 | 1200 | 800 | 2950 | 1 |
| 4 | 1200 | 800 | 3350 | 2 |
| 5 | 800 | 950 | 3200 | 3 |
| 6 | 750 | 1200 | 2750 | 4 |
| 7 | 750 | 1200 | 2300 | 5 |
| 8 | 800 | 800 | 2300 | 6 |

Các ngày còn lại 7 đến 11 có tổng lần lượt là `2500`, `3050`, `3550`, `3450`, `2850`. Hai tổng thấp nhất bằng `2300` ở ngày 5 và 6 nên chọn 5. Ngân sách `2500` chấp nhận các ngày 5, 6 và 7.

## 5. Bộ dữ liệu thử

Mỗi bộ nhỏ ghi kết quả của `window_totals`, `cheapest_stay`, `stays_within` theo thứ tự. Cột chạy thật lấy từ lời gọi các hàm trong `ky_nghi_re_nhat.py`.

| `nightly`, `k`, `budget` | Bẫy | Kết quả tính tay | Kết quả chạy thật |
|---|---|---|---|
| `[500,300,300,500,300,300]`, `2`, `600` | Bằng giá và bằng ngân sách | `[800,600,800,800,600]`, `(1,600)`, `[1,4]` | `[800,600,800,800,600]`, `(1,600)`, `[1,4]` |
| `[700]`, `2`, `700` | `k > n` | `[]`, `None`, `[]` | `[]`, `None`, `[]` |
| `[]`, `2`, `700` | Bảng giá rỗng | `[]`, `None`, `[]` | `[]`, `None`, `[]` |
| `[700]`, `0`, `700` | `k = 0` | Cả bốn hàm báo `ValueError("số đêm phải lớn hơn 0")` | Cả bốn hàm báo `ValueError("số đêm phải lớn hơn 0")` |
| `[700]`, `-1`, `700` | `k < 0` | Cả bốn hàm báo `ValueError("số đêm phải lớn hơn 0")` | Cả bốn hàm báo `ValueError("số đêm phải lớn hơn 0")` |
| `[700,800,700]`, `1`, `700` | `k = 1` | `[700,800,700]`, `(0,700)`, `[0,2]` | `[700,800,700]`, `(0,700)`, `[0,2]` |
| `[800,900]`, `2`, `1699` | `k = n`, không vừa ngân sách | `[1700]`, `(0,1700)`, `[]` | `[1700]`, `(0,1700)`, `[]` |
| `[700] * 365000`, `90000`, không dùng ngân sách | Dữ liệu lớn | `cheapest_stay` trả `(0,63000000)` vì mọi tổng bằng `90000 × 700` | `(0,63000000)` trong 0,0342 giây ở lần nhanh nhất trong 5 lần trên CPython 3.13.7, với dữ liệu tạo sẵn |

Chạy `python ky_nghi_re_nhat.py` cho đủ tám dòng đúng kịch bản. `pytest -q` đạt 6 test, gồm trường hợp 365.000 đêm với bảng giá thay đổi và giới hạn 2 giây.

## 6. Độ phức tạp và số phép tính

Gọi `m = n-k+1` là số cửa sổ với `1 <= k <= n`.

| Cách làm | Thời gian tính tổng | Bộ nhớ để trả các tổng |
|---|---|---|
| Cộng lại từng cửa sổ | O(km), tối đa O(nk) | O(m) |
| Cửa sổ trượt cố định | O(k+m) = O(n) | O(m) |

Cả hai cách có thể dùng O(1) bộ nhớ khi tính từng cửa sổ ngoài danh sách kết quả, bằng cách cộng trực tiếp theo chỉ số. Trong bài này, `cheapest_stay` và `stays_within` dùng danh sách tổng O(m) từ `window_totals`, rồi duyệt thêm O(m) để chọn ngày hoặc lọc theo ngân sách. `stay_report` dùng chung một lần tính tổng cho hai dòng, với thêm chi phí tạo chuỗi theo số ký tự cần trả.

Với `n=365.000` và `k=90.000`, có `m=275.001` cửa sổ. Tính theo quy ước bắt đầu mỗi tổng từ 0, cộng lại cần `275.001 × 90.000 = 24.750.090.000` phép cộng. Cửa sổ trượt cần `90.000` phép cộng cho cửa sổ đầu, rồi `275.000` phép cộng và `275.000` phép trừ cho các lần dời. Tổng cộng là **365.000 phép cộng và 275.000 phép trừ**, tức **640.000 phép tính** cho việc tính tổng các cửa sổ.
