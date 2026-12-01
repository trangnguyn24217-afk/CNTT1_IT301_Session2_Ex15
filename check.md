# Duyệt mã AI: khách hàng thân thiết

**Kết luận:** không dùng được mã gốc, vì có 3 lỗi sai kết quả, chạy chậm và lời giải thích độ phức tạp sai.

## 1. Dữ liệu thử

| Bộ | Dữ liệu, `min_orders` | Kết quả đúng | Mã AI trả về | Mã AI | Sau khi sửa (cả hai hàm) |
|---|---|---|---|---|---|
| D1 | `["KH01","KH01","KH02"]`, 2 | `['KH01']` | `[]` | Sai | Đúng |
| D2 | `["KH01"]`, 1 | `['KH01']` | `[]` | Sai | Đúng |
| D3 | `["kh05","kh05","kh05"]`, 2 | `['KH05']` | `['kh05']` | Sai | Đúng |
| D4 | `["KH01","KH01","KH01","kh01 ","kh01 ","kh01 "]`, 2 | `['KH01']` | `['KH01','kh01 ']` | Sai | Đúng |
| D5 | `["KH09","KH09","KH09","KH02","KH02","KH02"]`, 2 | `['KH02','KH09']` | `['KH09','KH02']` | Sai | Đúng |
| D6 | `["KH03","KH01","kh03 ","KH02"," kh01","KH03"]`, 2 | `['KH01','KH03']` | `[]` | Sai | Đúng |
| D7 | `[]`, 2 | `[]` | `[]` | Đúng | Đúng |
| D8 | `["KH01","KH02","KH01","KH03","KH01"]`, 2 | `['KH01']` | `['KH01']` | Đúng | Đúng |
| D9 | 50.000 đơn, 25.000 khách (mỗi khách 2 đơn, xáo trộn với seed 1), 2 | 25.000 khách | 0 khách, 28,32 giây | Sai | Đúng |

## 2. Các lỗi

### Lỗi 1: sai ngưỡng (D1, D2)

Dòng `if buyers.count(b) > min_orders and b not in result:`. Đề yêu cầu "**từ** `min_orders` trở lên", tức là `>=`.

Chạy tay `["KH01"]`, ngưỡng 1:

| b | count | count > 1 | result |
|---|---|---|---|
| KH01 | 1 | Sai | `[]` (đúng ra là `['KH01']`) |

### Lỗi 2: không chuẩn hóa mã (D3, D4)

`buyers.count(b)`, `b not in result` và `result.append(b)` đều dùng mã thô. Các cách viết khác nhau bị coi là khác khách, và kết quả giữ nguyên chữ thường, khoảng trắng.

Chạy tay `["kh01","kh01"]`, ngưỡng 1:

| b | count | count > 1 | b chưa có trong result | result |
|---|---|---|---|---|
| kh01 | 2 | Đúng | Đúng | `['kh01']` |
| kh01 | 2 | Đúng | Sai | `['kh01']` (đúng ra là `['KH01']`) |

### Lỗi 3: không sắp xếp (D5)

Dòng `return result` trả về theo thứ tự khách được thêm vào, không theo mã.

Chạy tay `["KH02","KH02","KH01","KH01"]`, ngưỡng 1 (ít đơn nhất để lộ lỗi khi ngưỡng từ 1 trở lên):

| b | count > 1 | b chưa có trong result | result |
|---|---|---|---|
| KH02 | Đúng | Đúng | `['KH02']` |
| KH02 | Đúng | Sai | `['KH02']` |
| KH01 | Đúng | Đúng | `['KH02','KH01']` |
| KH01 | Đúng | Sai | `['KH02','KH01']` (đúng ra là `['KH01','KH02']`) |

### Lỗi 4: chậm, lời giải thích sai (D9)

Mỗi lần gọi, `count()` duyệt **toàn bộ list**, và nó được gọi cho **từng đơn**. `b not in result` cũng duyệt `result` cho đến khi tìm thấy, hoặc đến hết list.

Chạy tay `["KH01","KH02","KH03"]` với ngưỡng 0 (chỉ để mọi khách đều đạt):

| b | So sánh trong `count` | So sánh trong `in result` | result sau bước |
|---|---|---|---|
| KH01 | 3 | 0 | 1 phần tử |
| KH02 | 3 | 1 | 2 phần tử |
| KH03 | 3 | 2 | 3 phần tử |
| **Tổng** | **9** | **3** | |

Với n đơn của n khách khác nhau:

| Phép toán | Số lần so sánh | n = 50.000 |
|---|---|---|
| `count()` | n² | 2.500.000.000 |
| `in result`, mọi khách đạt | n(n−1)/2 | 1.249.975.000 |
| `in result`, không khách nào đạt | 0, vì `and` dừng sớm | 0 |

Trong mã AI, mỗi khách chỉ có 1 đơn nên "mọi khách đạt" chỉ xảy ra khi ngưỡng là 0. Trong mã đã sửa, trường hợp này xảy ra khi ngưỡng là 1. Công thức đã được đối chiếu bằng cách đếm với n = 3, 100, 1.000. Số so sánh tính theo từng phần tử được xét; khi so một đối tượng với chính nó, CPython bỏ qua bước so giá trị.

- **Thời gian thật: O(n²)**, không phải O(n).
- **Bộ nhớ phụ thật: O(n)** trong trường hợp xấu nhất, không phải O(1), vì `result` có thể chứa tới n mã.
- **Đo mã AI với D9:** 28,32 giây (ngưỡng 2); 37,93 giây (ngưỡng 1, trả về 25.000 khách).

## 3. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã AI | Quyết định | Lý do |
|---|---|---|
| Tên hàm, tham số, trả về list | Giữ | Đúng yêu cầu |
| Duyệt từng đơn, đếm bằng `count()` | Giữ trong `loyal_customers` | Đề yêu cầu; đúng sau khi chuẩn hóa nhưng vẫn chậm |
| `not in result` | Giữ | Tránh trùng khách |
| `> min_orders` | Sửa thành `>=` | Lỗi 1 |
| Dùng mã thô | Sửa: chuẩn hóa toàn bộ trước khi đếm | Lỗi 2 |
| `return result` | Sửa: sắp xếp `result` trước khi trả về | Lỗi 3 |
| Docstring | Giữ | Mô tả đúng yêu cầu |
| Chú thích "O(n), bộ nhớ phụ O(1)" và lời giải thích của AI | Bỏ | Sai |
| Kết luận "đã kiểm tra với ba trường hợp" | Bỏ | Không đủ để phát hiện các lỗi trên |

## 4. Giải pháp thứ hai: `loyal_customers_fast`

Chuẩn hóa và sắp xếp một bản sao, khi đó các đơn của cùng một khách nằm liền nhau. Duyệt một lượt, đếm độ dài từng nhóm, nhóm đủ ngưỡng thì thêm vào kết quả. Kết quả tự có thứ tự. Không dùng `set`, `dict`, `collections`; list đầu vào không bị sửa.

| Tiêu chí | `loyal_customers` | `loyal_customers_fast` |
|---|---|---|
| Thời gian | O(n²) | O(n log n) |
| Bộ nhớ phụ | O(n) | O(n) |
| 50.000 đơn (D9) | 32,92 giây | khoảng 0,02–0,03 giây |
| Dễ đọc | Dễ hơn | Khó hơn một chút vì phải xử lý ranh giới nhóm |
| 100 đơn | Phù hợp, khoảng 0,11 ms | Phù hợp, khoảng 0,02 ms |
| 50.000 đơn | Không phù hợp cho báo cáo chạy thường xuyên hoặc nhiều gian hàng | Phù hợp |

**Chọn `loyal_customers_fast` cho báo cáo quý:** đáp ứng được gian hàng lớn, và với gian hàng nhỏ cũng đủ nhanh.

Thời gian đo trên Python 3.13, máy chạy thử của phiên này; máy khác sẽ cho số khác. Big-O coi độ dài mỗi mã khách có giới hạn.

**Giả định:** mã khách có cùng độ rộng (`KH01`, `KH09`, `KH10`). Mã được xếp theo chuỗi, nên nếu độ dài khác nhau thì `KH10` đứng trước `KH9`.