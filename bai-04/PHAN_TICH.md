# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Bẫy và xử lý |
|---|---|---|---|
| 1. Xem thứ tự | Không có | In bản sao đã xếp, mỗi dòng `số thứ tự. mã vé \| nhóm \| ghế`; nếu rỗng in `Không còn khách chờ`. | Không làm thay đổi danh sách chờ. Danh sách rỗng vẫn cho phép xem và chương trình tiếp tục chạy. |
| 2. Check-in | Mã vé, nhóm, ghế (chuỗi) | Thêm khách vào danh sách chờ và in `Đã check-in <mã chuẩn>`. | Mã vé sai: `Mã vé phải có dạng VJ và 4 chữ số`; trùng mã: `Hành khách đã check-in: <mã>`; nhóm sai: `Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`; ghế sai: `Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`; ghế đã có: `Ghế <ghế chuẩn> đã có người`. Mọi lỗi được in sau `Lỗi: ` và vòng lặp không kết thúc. |
| 3. Mời khách | Số khách `k` (chuỗi) | Xóa `k` khách đầu theo thứ tự lên máy bay và in `Mời lên máy bay: <mã>, <mã>`. | `k` không phải số, nhỏ hơn 1, hoặc lớn hơn số đang chờ: `Số khách phải từ 1 đến <n>`. Nếu đang rỗng, `n` bằng 0; lỗi không làm thay đổi danh sách. |
| 4. Thoát | Không có | In `Còn <n> khách chờ. Tạm biệt!` rồi kết thúc. | Không xóa các khách chưa được mời. |
| Chọn chức năng | Chuỗi menu | Chọn một trong bốn chức năng. | Giá trị khác 1-4: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` rồi quay lại menu. |

### Chuẩn hóa và thứ tự kiểm tra check-in

- Mã vé bỏ khoảng trắng ngoài, đổi thành chữ hoa, rồi kiểm tra đúng `VJ` + 4 chữ số ASCII.
- Nhóm bỏ khoảng trắng ngoài, so sánh không phân biệt hoa thường và lưu theo tên chuẩn trong danh sách `GROUPS`.
- Ghế bỏ khoảng trắng ngoài, đổi thành chữ hoa, kiểm tra hàng 1-40 và chữ A-F, rồi lưu dạng chuẩn như `25D`.
- Check-in kiểm tra mã hợp lệ và mã trùng trước, sau đó xác thực nhóm, ghế và ghế trùng; chỉ thêm khách sau khi tất cả hợp lệ. Vì vậy dữ liệu lỗi không làm thay đổi danh sách.
- Check-in chỉ phát hiện trùng mã trong danh sách khách đang chờ và trùng ghế với khách đang chờ. Dữ liệu được truyền vào hàm là danh sách này; không có kho lịch sử riêng cho khách đã lên máy bay.

## 2. Luồng chương trình

```text
Tạo danh sách 6 khách mẫu
Lặp:
    In menu và nhận lựa chọn
    Nếu 1: tạo bản sao đã xếp; in từng khách hoặc thông báo danh sách rỗng
    Nếu 2: nhận mã, nhóm, ghế; gọi check_in
            nếu ValueError: in "Lỗi: " và nội dung lỗi
    Nếu 3: nhận k; gọi board
            nếu ValueError: in "Lỗi: " và nội dung lỗi
    Nếu 4: in số khách còn chờ và kết thúc
    Còn lại: in thông báo lựa chọn không hợp lệ
```

Các hàm nghiệp vụ chỉ thao tác dữ liệu và trả kết quả/raise `ValueError`; việc nhập và in chỉ nằm trong `main.py`.

## 3. Khóa so sánh ba tiêu chí

Thứ tự nhóm được ánh xạ thành hạng số: `Hỗ trợ đặc biệt = 0`, `SkyBoss = 1`, `Thường = 2`. Tách ghế thành `(hàng, chữ)`. Khóa so sánh là:

```text
(hạng nhóm, -hàng, chữ ghế)
```

So sánh khóa theo thứ tự từ trái sang phải và lấy khóa nhỏ hơn đứng trước. Hạng nhóm và chữ ghế tăng dần; dấu âm làm cho hàng lớn hơn có khóa nhỏ hơn nên hàng cuối máy bay được ưu tiên. Ví dụ `Thường, 31A` có khóa `(2, -31, "A")`, đứng trước `Thường, 31F` là `(2, -31, "F")`, và cả hai đứng trước hàng 12.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Mã giả

```text
Tạo bản sao sâu của danh sách khách
Với i từ 1 đến cuối danh sách:
    khách_cần_chèn = bản_sao[i]
    j = i - 1
    Trong khi j >= 0 và khóa(bản_sao[j]) > khóa(khách_cần_chèn):
        dời bản_sao[j] sang vị trí j + 1
        giảm j đi 1
    đặt khách_cần_chèn tại vị trí j + 1
Trả bản sao
```

Điều kiện dời dùng `>` chứ không dùng `>=`, do đó các khách có khóa bằng nhau vẫn giữ thứ tự ban đầu. Chỉ sắp xếp bản sao để chức năng xem không sửa dữ liệu check-in. Độ phức tạp tốt nhất là `O(n)` khi gần như đã xếp; xấu nhất `O(n²)`; bộ nhớ phụ `O(n)` cho bản sao.

### Lưu đồ dạng văn bản

```text
 Bắt đầu
    |
 Sao chép danh sách
    |
 i = 1
    |
   i < n? ---- Không ----> Trả bản sao, kết thúc
    |
   Có
    |
 Lưu khách tại i; j = i - 1
    |
 j >= 0 và khóa(j) > khóa(khách)? -- Không --> Đặt khách tại j+1
    | Có                                         |
 Dời khách j sang j+1; j = j-1                  i = i+1
    |                                             |
    +---------------- quay lại kiểm tra ---------+
```

### Chạy tay trên 6 khách mẫu

Ký hiệu `ĐB` = Hỗ trợ đặc biệt, `SB` = SkyBoss, `T` = Thường. Danh sách đầu vào theo thứ tự check-in:

```text
VJ1001(T,12C), VJ1002(SB,2A), VJ1003(T,31F),
VJ1004(ĐB,18B), VJ1005(T,31A), VJ1006(SB,1C)
```

Mỗi lượt lấy khách kế tiếp và chèn vào phần đầu đã xếp:

| Lượt | Khách được chèn | Danh sách sau lượt chèn |
|---:|---|---|
| Ban đầu | `VJ1001(T,12C)` | `VJ1001` |
| 1 | `VJ1002(SB,2A)` | `VJ1002, VJ1001` |
| 2 | `VJ1003(T,31F)` | `VJ1002, VJ1003, VJ1001` |
| 3 | `VJ1004(ĐB,18B)` | `VJ1004, VJ1002, VJ1003, VJ1001` |
| 4 | `VJ1005(T,31A)` | `VJ1004, VJ1002, VJ1005, VJ1003, VJ1001` |
| 5 | `VJ1006(SB,1C)` | `VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001` |

Kết quả cuối: `VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001`. Cùng nhóm Thường và hàng 31, ghế `A` đứng trước `F`.
