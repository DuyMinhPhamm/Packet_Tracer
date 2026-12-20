# Packet_Tracer

Đồ án 3 môn Mạng máy tính, Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM.

| MSSV | Họ và tên | Đóng góp |
| --- | --- | ---: |
| 25120382 | Phạm Duy Minh | 33,34% |
| 25120375 | Lê Vũ Huy Long | 33,33% |
| 25120370 | Trần Tuấn Kiệt | 33,33% |

## Mở bài

- [Gói nộp đúng cấu trúc](25120382_25120375_25120370.zip)
- [Báo cáo PDF](25120382_25120375_25120370/Report.pdf) và [mã nguồn LaTeX](Report.tex)
- [Mô hình Packet Tracer](25120382_25120375_25120370/Config/Lab.pkt) và [ba cấu hình router](25120382_25120375_25120370/Config/)
- [Kịch bản demo và ôn vấn đáp](DEMO.md)

Mô hình được lưu và mở kiểm tra bằng Cisco Packet Tracer 9.2.0. Sau khi mở, đợi các cổng switch chuyển xanh hoặc dùng Fast Forward Time (Alt+D). Kiểm tra lease bằng `ipconfig /all`. Trang `http://www.nhom7.lab` chỉ hoạt động trong mô hình.

## Kết quả

Khối 192.168.7.0/24 chia thành bảy subnet. Mỗi router có ba mạng kết nối trực tiếp và bốn tuyến tĩnh. R1 và R3 chuyển tiếp DHCP đến 192.168.7.242. DNS trả về 192.168.7.243 cho máy chủ web.

- Cả 42 hướng ping có phản hồi ở giai đoạn địa chỉ tĩnh và sau khi cấp DHCP.
- Cả sáu máy trạm hiển thị bảng thành viên. PC-S2 và PC-M2 được kiểm tra sau khi mở lại mô hình.
- Trên đường từ PC-S1 đến PC-M1, TTL của Echo Request lần lượt là 128, 127, 126 và 125. Khi cache trống, một lệnh ping có thể hết thời gian chờ trước khi đủ bốn ánh xạ ARP.

## Biên dịch và đóng gói

Dùng Python 3, Pillow và Tectonic hoặc XeLaTeX. Trên PowerShell tại thư mục gốc, chạy lần lượt các lệnh sau.

```powershell
python figures.py
.\build.ps1
python package.py
```

Các khung đánh dấu được vẽ bằng TikZ từ tọa độ trong `figures.py`. Ảnh gốc nằm trong `evidence`. Tệp `network.py` kiểm tra cách chia mạng và sinh bảng, lệnh cấu hình trong `setup`. Tệp `package.py` đối chiếu ba bản xuất router, kiểm tra năm tệp và đọc lại nội dung ZIP sau khi nén.

Khi nộp, chỉ gửi gói ZIP mang ba MSSV. Không dùng chức năng Download ZIP của GitHub vì gói tải cả kho chứa thêm mã nguồn và ảnh.
