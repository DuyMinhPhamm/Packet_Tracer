# Thực hành và kiểm chứng trên Cisco Packet Tracer

## 1. Lắp mạng

1. Dùng Cisco Packet Tracer 8.2 trở lên từ [Cisco Networking Academy](https://www.netacad.com/resources/lab-downloads). Mở Logical Workspace. Đặt R1, R2, R3 theo hàng ngang. Dùng đúng 2811.
2. Trên mỗi router vào Physical, tắt nguồn, kéo NM-1FE-TX vào khe NM và bật lại. Đợi khởi động xong. Nếu có câu hỏi cấu hình ban đầu, chọn `no` rồi Enter. Kiểm tra Fa1/0 bằng `show ip interface brief`.
3. Đặt năm 2960 theo thứ tự SW1, SW2, SW5, SW3, SW4. Đặt sáu PC-PT và hai Server-PT, đổi Display Name đúng [bảng đấu dây](setup/links.csv). Chọn đúng cổng thay vì tự chọn cáp. Dùng Copper Cross-Over cho hai dây router với router, Copper Straight-Through cho 13 dây còn lại.
4. Dùng phím N thêm nhãn network/prefix và IP mỗi cổng theo trang 4 của PDF. Sau DHCP phải sửa nhãn của sáu PC. Lưu bản làm việc trong `build` trước các thử nghiệm thay đổi cấu hình.

## 2. Định tuyến trước DHCP

- Trên từng router, switch, dán nội dung tệp .ios cùng tên trong `setup` từ dấu nhắc >. Nếu ở dấu nhắc # có thể bỏ dòng enable. Chờ các đèn chuyển xanh. Kiểm tra ba cổng up/up và bảy mạng trên từng router. Bỏ qua route L nếu có.
- Gán IP tĩnh trên tám máy theo [static.csv](setup/static.csv). Kiểm tra máy chủ đã có gateway 192.168.7.241. Trên mỗi PC vào Desktop, Command Prompt và chạy từng lệnh trong PC-…-static.txt tương ứng. Điền đủ 15 ô đề yêu cầu ngoài các ô gạch ngang. Nếu chưa phản hồi, thử lại sau khi có ARP, rồi kiểm tra gateway, mask và đường về.
- Với câu 1, trên bản sao có thể tạm bỏ tuyến bằng `no ip route 192.168.7.252 255.255.255.252 192.168.7.250` ở R1. So sánh ping từ PC-S1 đến 192.168.7.254 và 192.168.7.138. Khôi phục tuyến bằng chính lệnh đó bỏ chữ no.
- Với câu 2, trên bản sao thay hai route Sales và IT bằng /24 qua 192.168.7.249 ở R2. Dùng `show ip route 192.168.7.130` và `show ip route 192.168.7.226` hoặc đọc toàn bộ bảng định tuyến nếu phiên bản không nhận tham số. Hai prefix cụ thể vẫn phải trỏ tới R3.
- Với câu 3, trên bản sao của R1, tại Fa1/0 thử `ip address 192.168.7.20 255.255.255.128`. Chụp thông báo lỗi và kiểm tra lại IP đúng là 192.168.7.193/27. Quay lại bản làm việc có đủ 12 tuyến, không có /24 tổng hợp hay default route.

## 3. DHCP, DNS và Web

1. Trên DHCP-DNS, mở Services, DHCP. Thêm bốn pool theo [dhcp.csv](setup/dhcp.csv). Bật DHCP. Kiểm tra không có pool mặc định nào cấp trùng dải. Bật DNS, thêm A record www.nhom7.lab trả về 192.168.7.243. Tắt HTTP, HTTPS và các dịch vụ không dùng.
2. Trên WEB chỉ bật HTTP. Sửa index.html với nội dung [trang thành viên](setup/index.html), Save. Nếu trình duyệt của phiên bản đang dùng hiển thị sai dấu tiếng Việt, kiểm tra lại trang HTML trước khi chụp.
3. Trong Simulation, chỉ lọc DHCP. Chuyển PC-S1 từ Static sang DHCP. Dùng Capture/Forward để xem cùng một Discover ở đầu vào và đầu ra R1. So khớp Transaction ID, đánh dấu IP nguồn, IP đích và Gateway IP Address (giaddr). Trở về Realtime sau khi hoàn tất.
4. Lần lượt chuyển PC-S2, PC-IT1, PC-M1, PC-M2 và PC-HR1 sang DHCP. Ghi riêng từng lease bằng `ipconfig /all`. Cập nhật sơ đồ. Thử lại ping giữa các PC theo địa chỉ mới và tới cả hai server.
5. Trên PC-S1, PC-IT1, PC-M1 và PC-HR1 chạy `nslookup www.nhom7.lab`, rồi truy cập `http://www.nhom7.lab` trong Web Browser. Đảm bảo kết quả có ba tên và đúng 33,34%, 33,33%, 33,33%.
6. Trên mỗi router chạy `copy running-config startup-config`, Enter để xác nhận. Trong Config → GLOBAL → Settings → Running Config → Export, lưu R1.txt đến R3.txt dưới `25120382_25120375_25120370/Config`. Nếu không có Export, dùng `terminal length 0` nếu được hỗ trợ rồi `show running-config`, sao chép toàn bộ không kèm --More--. Lưu Lab.pkt cùng thư mục, mở lại, kiểm tra trạng thái DHCP và các nhãn.

## 4. Phân tích frame

Trước mỗi lượt, ghi MAC vào bảng riêng bằng `ipconfig /all` trên PC và `show interfaces fa0/0`, `show interfaces fa0/1`, `show interfaces fa1/0` trên router. Xóa ARP trên sáu PC bằng `arp -d`, trên router bằng `clear arp-cache`. Xóa MAC động bằng `clear mac address-table dynamic` trên năm switch. Nếu cần mở lại Lab.pkt, kiểm tra lease trước khi tiếp tục.

Trong Simulation chỉ chọn ARP và ICMP. Từ PC-S1 ping lần lượt IP thực nhận của PC-S2, PC-IT1 rồi PC-M1 trong ba lượt riêng biệt. Dùng Capture/Forward. Chọn phong bì, mở Inbound hoặc Outbound PDU Details. Theo dõi Echo Request type 8 cùng sequence. Nếu gói đầu bị mất trong lúc phân giải ARP, ghi rõ chặng mất gói và dùng một gói đi hết hành trình để so sánh thêm. Không trộn các gói.

| Ảnh | Trường cần khoanh |
| --- | --- |
| Toàn mạng sau DHCP | 7 network/prefix, 9 cổng, IP PC và server |
| R1, R2, R3 | Fa1/0, ba dòng up/up, ba C và bốn S của từng router |
| Kiểm tra định tuyến | Ping tĩnh, /30 ở xa, /26 và /28 ưu tiên, thông báo overlap |
| Dịch vụ | 4 pool, helper trên 4 cổng, bản ghi A, HTTP |
| Mỗi LAN người dùng | Địa chỉ, gateway, DNS, kết quả nslookup và URL kèm bảng thành viên |
| DHCP tại R1 | Hai bộ IP và giaddr trước, sau relay |
| A | Target IP trong ARP, MAC đích ICMP, hai phía SW1 |
| B1, B2 | Hai MAC, hai IP và TTL trước, sau R1 |
| C1 đến C4 | Hai MAC, hai IP và TTL ở mỗi đoạn, số giao dịch ARP |
| Sau C | Dòng Reply trong Realtime, tracert, MAC động SW1 và ARP R2 |

Ngay sau lượt C, chạy `show mac address-table` trên SW1 và `show arp` trên R2 trước khi các thao tác khác sinh thêm bản ghi. Chuyển Realtime và chạy ping, tracert đến PC-M1. Đối chiếu địa chỉ từng hop với bảng cổng. Khoanh trực tiếp trường minh chứng, tránh che giá trị.

## 5. Đối chiếu với báo cáo

Mở Lab.pkt và đợi các cổng hoạt động. Tại PC-S1, chạy lần lượt `ipconfig /all`, `ping 192.168.7.130` và `tracert 192.168.7.130`. Đối chiếu IP thực trên PC-M1 trước khi ping nếu vừa cấp lại DHCP. Bốn hop đã đo là .1, .250, .254 và .130. Ở lần thử làm trống cache, bốn probe ban đầu đều hết hạn. Ping lại sau khi đã phân giải ARP cho 4/4 phản hồi. Chỉ thử thay đổi cấu hình trong bản sao.

## Ôn vấn đáp

- Vì sao IT không thể dùng /28? Chỉ có 14 host dùng được, ít hơn 25. /27 cấp 30 địa chỉ khả dụng, từ 192.168.7.193 đến 192.168.7.222.
- Vì sao ping server thành công nhưng không lấy được DHCP? Kiểm tra bốn helper, trạng thái dịch vụ, pool và giaddr. Ping unicast thành công chưa kiểm tra được chuyển tiếp Discover.
- Vì sao mở được bằng IP nhưng không mở được bằng tên? Kiểm tra DNS client, bản ghi A và kết quả nslookup.
- Vì sao R2 không có MAC PC-S1? R2 nhận frame do cổng Fa0/1 của R1 gửi. ARP chỉ phân giải địa chỉ trong mạng nối trực tiếp.
- Vì sao TTL ở Reply có thể là 125? Máy trả lời dùng TTL đầu 128 và gói đi qua ba router. Đọc TTL từ gói trả lời thật để xác nhận.
