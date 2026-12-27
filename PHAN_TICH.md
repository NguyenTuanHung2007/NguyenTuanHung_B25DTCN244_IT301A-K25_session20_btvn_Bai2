# Phân tích và thiết kế: hàng chờ hoàn hàng Lazada

## 1. Input / Output

Dữ liệu 1 yêu cầu: tuple `(mã, vip, số_ngày_chờ, giá_trị_nghìn_đồng)`.
Thứ tự ưu tiên: **VIP trước → chờ lâu hơn trước → giá trị lớn hơn trước → mã nhỏ trước** (3 tiêu chí giảm dần, mã tăng dần).

| Chức năng          | Dữ liệu nhập (kiểu)                     | Kết quả khi hợp lệ                                                                                        | Thông báo trong từng bẫy                                                                                                                                                                                                                                            |
| ------------------ | --------------------------------------- | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. Xem hàng chờ    | không cần nhập                          | in từng dòng `1. RT1006 \| VIP \| chờ 4 ngày \| 300k` theo ưu tiên, bằng giải pháp đang dùng              | hàng trống: không in dòng nào                                                                                                                                                                                                                                       |
| 2. Thêm yêu cầu    | mã (chuỗi), VIP `c/k`, số ngày, giá trị | `Đã thêm RT1007`, thêm vào **cuối** hàng chờ                                                              | sai dạng mã → `Mã yêu cầu phải có dạng RT và 4 chữ số`; trùng → `Mã yêu cầu đã có: <mã>`; VIP khác c/k → `Khách VIP phải nhập c hoặc k`; ngày ngoài 0–60 → `Số ngày chờ phải từ 0 đến 60`; giá trị ngoài 1–100000 → `Giá trị đơn phải từ 1 đến 100000 (nghìn đồng)` |
| 3. Xử lý k yêu cầu | k (chuỗi số)                            | in `Đã xử lý:` + k dòng ưu tiên đầu, xóa khỏi hàng chờ, in `Còn <n> yêu cầu`; phần còn lại giữ thứ tự gửi | hàng trống → `Không còn yêu cầu nào`; k ngoài 1..n hoặc không phải số → `Số yêu cầu phải từ 1 đến <n>`                                                                                                                                                              |
| 4. Chọn giải pháp  | 1 hoặc 2                                | `Đang dùng giải pháp <n>`                                                                                 | khác 1/2 → `Giải pháp phải là 1 hoặc 2`                                                                                                                                                                                                                             |
| 5. Đo              | không cần nhập                          | bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` với n = 5000, 10000, 20000                               | —                                                                                                                                                                                                                                                                   |
| 6. Thoát           | —                                       | in `Tạm biệt!`, dừng                                                                                      | —                                                                                                                                                                                                                                                                   |
| (menu sai)         | khác 1–6, hoặc Enter trống              | —                                                                                                         | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`                                                                                                                                                                                                               |

Xử lý bẫy đặc biệt:

- **Bẫy 1 (bằng nhau 3 tiêu chí)**: RT1002 và RT1004 cùng VIP, 2 ngày, 1200k → mã nhỏ trước ở cả hai giải pháp (`x[0] <= y[0]` trong comes_first; mã là phần tử cuối của khóa tuple, sorted vốn ổn định).
- **Bẫy 2 (200 hàng ngẫu nhiên nhiều giá trị bằng nhau)**: Merge sort ổn định (bên trái ưu tiên khi ngang) + sorted cũng ổn định → hai giải pháp luôn cùng kết quả, đã kiểm chứng bằng `kiem_tra.py`.
- **Bẫy 3 (3 tiêu chí giảm, 1 tăng)**: không dùng tham số đảo chiều của sorted vì sẽ đảo cả mã; thay vào đó **đảo dấu từng tiêu chí** trong khóa `(not vip, -ngày, -giá trị, mã)`. Trong comes_first, tiêu chí cuối dùng `<=` để giữ tính ổn định của Merge sort.
- **Bẫy 4 (xử lý)**: xếp bằng `rank()` trên bản sao (không sửa hàng chờ), lấy k mã đầu rồi lọc xóa khỏi queue theo mã → phần còn lại giữ nguyên thứ tự gửi.
- **Bẫy 5 (dữ liệu lớn)**: Merge sort tự viết xếp 20.000 yêu cầu trong ~54 ms (giới hạn đề bài 3 giây).

## 2. Luồng chương trình

```
queue = make_queue(); current = "1"
lặp:
    in menu
    đọc lựa chọn
    1 → show_rows(choose(current)(queue))
    2 → đọc 4 trường theo thứ tự; add_request(...)  → "Đã thêm <mã>"
        ValueError → "Lỗi: <thông báo>" (không dừng chương trình)
    3 → nếu hàng trống → Lỗi "Không còn yêu cầu nào"
        đọc k; done = process(queue, k, choose(current))
        in "Đã xử lý:", done, "Còn <n> yêu cầu"
    4 → choose(which) hợp lệ thì current = which, in "Đang dùng giải pháp <n>"
    5 → benchmark() → in bảng đo
    6 → "Tạm biệt!" → thoát
    khác → "Lựa chọn không hợp lệ..."
```

Hàm nghiệp vụ trong `hoan_hang.py` chỉ nâng `ValueError` với thông báo đúng đề, không gọi `input()`/`print()`; mọi nhập/xuất nằm ở `main.py`.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

### Giải pháp 1 — Merge sort tự viết với `comes_first`

- Ý tưởng: chia đôi, xếp đệ quy từng nửa, trộn 2 nửa đã xếp bằng hàm so sánh `comes_first(x, y)` (True nếu x đứng trước hoặc ngang y). Khi ngang nhau trả True cho bên trái → sắp xếp **ổn định**.
- Hình xếp 6 yêu cầu mẫu:

```
gốc : RT1001(T,5,450) RT1002(V,2,1200) RT1003(T,5,980) RT1004(V,2,1200) RT1005(T,7,150) RT1006(V,4,300)
chia: [RT1001 RT1002 RT1003]            [RT1004 RT1005 RT1006]
xếp : [RT1002 RT1003 RT1001]            [RT1006 RT1004 RT1005]
trộn: RT1002, RT1006 (cùng VIP, 4>2? RT1006 chờ 4 ngày trước) ...
kết quả: RT1006, RT1002, RT1004, RT1005, RT1003, RT1001
```

- Mã giả:

```
rank_v1(queue):
    nếu độ dài <= 1: trả bản sao
    trái  = rank_v1(nửa đầu)
    phải  = rank_v1(nửa sau)
    trộn: lấy left[i] nếu comes_first(left[i], right[j]) ngược lại lấy right[j]
    trả list trộn (list mới, queue gốc không đổi)

comes_first(x, y):
    nếu VIP khác nhau      → trả x.vip            (VIP trước)
    nếu ngày chờ khác nhau → trả x.days > y.days  (chờ lâu trước)
    nếu giá trị khác nhau  → trả x.value > y.value(giá trị lớn trước)
    trả x.code <= y.code                        (mã nhỏ trước, ổn định)
```

### Giải pháp 2 — một lần `sorted` với khóa tuple

- Ý tưởng: dựng khóa `(not vip, -days, -value, code)`.
  - `not r[1]`: VIP là `True` nhưng phải đứng **trước**, còn sorted tăng dần — `not True = False` (0) < `not False = True` (1) → VIP lên đầu. Đây là mẹo chuyển "True ưu tiên" thành "giá trị nhỏ hơn".
  - `-days`, `-value`: đảo dấu để giảm dần mà **không dùng reverse=True** (nếu dùng sẽ đảo cả mã).
  - `code`: tăng dần, tận dụng sorted ổn định cho các yêu cầu bằng nhau.
- Mã giả: `trả sorted(queue, key=lambda r: (not r[1], -r[2], -r[3], r[0]))`

## 4. So sánh 5 tiêu chí và số đo

| Tiêu chí                 | Giải pháp 1 (Merge sort tự viết)                                                                       | Giải pháp 2 (sorted + khóa tuple)                              |
| ------------------------ | ------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------- |
| Tốc độ                   | chậm (~5–6 lần): phần thân vòng lặp chạy bằng bytecode Python                                          | nhanh: phần lớn chạy trong mã C của CPython (Timsort)          |
| Bộ nhớ                   | list phụ ở từng mức đệ quy, mỗi lần trộn một list mới                                                  | sorted tạo đúng 1 list kết quả, khóa tuple nhỏ gọn             |
| Độ dễ đọc                | dài (~25 dòng), dễ sai ở phép trộn                                                                     | 1 dòng, rõ nghĩa từng tiêu chí                                 |
| Dễ bảo trì khi thêm luật | **tốt hơn**: thêm 1 if trong comes_first là xong, luật có thể phức tạp (so bảng tra cứu, nhiều trường) | phải dựng lại tuple khóa, luật phức tạp thì lambda dài khó đọc |
| Phù hợp bối cảnh         | khi dự đoán luật ưu tiên sẽ thay đổi phức tạp                                                          | hiện tại: hàng chờ lớn, luật ổn định, cần nhanh                |

Số đo chức năng 5 trên máy của tôi (Python 3.13, Windows x64):

```
n | giải pháp 1 (ms) | giải pháp 2 (ms)
5000 | 10.7 | 1.7
10000 | 24.0 | 3.9
20000 | 53.5 | 9.3
```

**Vì sao sorted nhanh hơn dù cùng O(n log n)?** Cả hai cùng số phép so sánh cấp bậc, nhưng mỗi phép so sánh của giải pháp 1 chạy qua lời gọi hàm Python + các nhánh if dưới dạng bytecode thông dịch; còn `sorted` là Timsort viết bằng C trong CPython: vòng lặp trộn, cấp phát bộ nhớ và cả việc so sánh khóa tuple đều chạy trong mã máy đã biên dịch, không qua vòng lặp thông dịch → hằng số nhân nhỏ hơn nhiều (thực tế ~5–6 lần ở bảng trên).

## 5. Lựa chọn

**Chọn giải pháp 2 (sorted với khóa tuple) làm mặc định.** Lý do:

1. Nhanh hơn 5–6 lần trên mọi kích thước đo được (9.3 ms so với 53.5 ms ở 20.000 yêu cầu) — quan trọng khi ca có hàng chục nghìn yêu cầu.
2. Code ngắn, đúng yêu cầu nghiệp vụ hiện tại, tận dụng sorted ổn định nên các yêu cầu bằng nhau giữ thứ tự gửi.
3. Giải pháp 1 vẫn giữ lại trong module (chọn được qua chức năng 4) để phòng khi sau này luật ưu tiên thêm tiêu chí phức tạp — lúc đó chỉ cần sửa `comes_first` mà không đụng khóa tuple.
