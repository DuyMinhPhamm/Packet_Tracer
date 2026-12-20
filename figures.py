"""Position the highlights in LaTeX; the source screenshots stay intact."""
from PIL import Image
from pathlib import Path
lines=[]
def section(title):
    lines.append(r'\page{PHỤ LỤC \quad MINH CHỨNG TRÊN PACKET TRACER}{'+title+'}')
def picture(name, caption, boxes, crop=None, max_h=96, width=171):
    p=Path("evidence",name+".jpg")
    w,h=Image.open(p).size
    x,y,r,b=crop or (0,0,w,h)
    scale=min(width/(r-x),max_h/(b-y))
    lines.extend([r'\par{\centering',r'\begin{tikzpicture}[x='+f'{scale:.6f}mm,y=-{scale:.6f}mm]',r'\clip ('+f'{x},{y}) rectangle ({r},{b});',r'\node[inner sep=0pt,anchor=north west] at (0,0) {\includegraphics[width='+f'{scale*w:.4f}mm'+r']{evidence/'+name+'.jpg}};'])
    for a,c,d,e in boxes:
        lines.append(r'\draw[rounded corners=1pt,line width=.9pt,draw=red!85!black,fill=yellow,fill opacity=.12] ('+f'{a},{c}) rectangle ({d},{e});')
    lines.extend([r'\end{tikzpicture}\par}',r'{\small\textbf{\color{sea}'+name+r'}\quad '+caption+r'\par}\medskip'])
def finish():
    Path("figures.tex").write_text('\n'.join(lines),encoding='utf8')


section("Sơ đồ sau DHCP và địa chỉ các cổng")
picture("Topology","Hai đường /30 ở trên, năm LAN ở giữa và tám IP đầu cuối ở dưới. Nhãn IP của máy trạm là lease thực nhận.",[(296,141,421,164),(655,141,782,164),(257,211,369,234),(421,212,531,234),(607,211,717,234),(766,211,877,234),(4,247,120,279),(338,287,448,320),(581,234,712,267),(636,314,783,348),(1005,258,1121,294)]+[(x,580,x+74,606) for x in [4,111,290,470,578,701,809,988]],(0,126,1130,619))
picture("Ports","Đối chiếu IP và MAC ở sáu PC, hai server và chín cổng router. Ba cổng của mỗi router được liệt kê theo thứ tự Fa0/0, Fa0/1 và Fa1/0.",[(7,255,230,351),(7,352,258,461)],(3,243,282,464),94)
lines.append(r"\boxinfo{\textbf{Cách đọc ảnh.} Khung đỏ đánh dấu trường cần kiểm tra. Ảnh CLI và Web Browser được chụp trên thiết bị. Các ảnh nền trắng chữ nhỏ trích từ cửa sổ Debug của Packet Tracer. Nhóm thu đầu ra lệnh từ sự kiện \cmd{outputWritten} và đọc trường PDU trong Simulation bằng \cmd{getInFrame()} và \cmd{getOutFrame()}.}")
def router(n):
    picture(n, r"Ba cổng FastEthernet đều up/up. Không đặt gateway mặc định. Bảy dòng định tuyến gồm ba C và bốn S.",[(20,326,510,365),(20,481,243,499),(20,506,438,606)],(14,300,563,629),88)
section("Cổng và bảng định tuyến của R1, R2")
router('R1')
router('R2')
section("R3 và kết quả ping của sáu PC")
router("R3")
picture("PingStatic","Giai đoạn IP tĩnh. Mỗi hàng liệt kê bảy đích theo octet cuối và số Echo Reply tích lũy qua các lần thử. Chẳng hạn, trên PC-S1, khóa 11 chỉ PC-S2 ở 192.168.7.11.",[(7,387,312,461)],(4,364,355,464),43)
picture("PingDHCP","Sau DHCP, cả 42 hướng đều có phản hồi. IP của PC-S2 đã chuyển từ .11 sang .4. Hai server giữ nguyên .242 và .243.",[(7,387,312,461)],(4,364,355,464),43)
section("Thử bỏ và khôi phục tuyến /30")
picture("Missing","Tạm bỏ tuyến tới 192.168.7.252/30 ở R1. Khi PC-S1 ping .254, gateway .1 báo không đến được đích. Tỉ lệ mất gói là 100\\%.",[(9,266,335,282),(9,324,238,344),(9,349,269,402),(20,422,289,439)],(5,243,371,461),88)
picture("Restored","Khi đã khôi phục /30, .254 trả lời đủ bốn lần. Phần trên ảnh ghi thao tác phục hồi hai tuyến riêng của R2 sau bài thử gộp mạng.",[(7,206,316,257),(7,278,129,296),(7,325,289,378),(18,399,282,416)],(4,182,350,462),97)
section("Kiểm tra prefix và địa chỉ chồng lấn")
picture("Aggregate","Khi thay hai tuyến bằng /24, bảng R2 vẫn giữ /26 và /28 qua .254. Hai prefix này dài hơn /24 qua .249.",[(8,149,343,190),(7,362,275,400)],(4,124,373,462),106)
picture("Overlap","R1 từ chối .20/25 vì trùng mạng Fa0/0. Sau lỗi, Fa1/0 vẫn giữ 192.168.7.193 và ở trạng thái up/up.",[(7,337,294,365),(7,399,354,437)],(5,313,365,462),77)
section("DHCP tập trung và chuyển tiếp Discover")
picture("Pools","Bốn pool phục vụ Sales, IT, Marketing và HR. Tất cả dùng DNS .242. Mỗi pool bắt đầu ngay sau gateway của LAN tương ứng. Dòng serverPool mặc định của phần mềm không dùng cho bốn LAN này.",[(150,381,247,497),(397,381,821,497),(908,381,1115,497)],(143,331,1171,527),50)
picture("DHCP-R1","Cùng Transaction ID tại R1, sự kiện 5. Dòng in có giaddr 0.0.0.0 và IP đích broadcast. Dòng out có giaddr 192.168.7.1, IP nguồn .1 và đích .242.",[(10,349,231,364),(186,363,328,376),(10,376,233,389),(186,389,330,402)],(5,351,378,403),32)
lines.append(r"\sub{Đối chiếu relay với cấu hình đã xuất}")
for routername in ['R1','R3']:
    config=Path("25120382_25120375_25120370","Config",routername+".txt").read_text(encoding="utf-8-sig")
    lines.extend([r"\textbf{"+routername+r".txt}",r"\begin{Verbatim}[fontsize=\small]"])
    for part in config.split("!"):
        if "ip helper-address" in part:
            lines.extend([row for row in part.splitlines() if row.startswith(("interface"," ip address"," ip helper-address"))])
    lines.append(r"\end{Verbatim}")
for lan,pc,host,gw in [('Sales','PC-S1',3,1),('IT','PC-IT1',194,193),('Marketing','PC-M1',130,129),('HR','PC-HR1',226,225)]:
    section("Kiểm tra dịch vụ tại "+lan)
    picture(lan,pc+" nhận 192.168.7."+str(host)+", gateway 192.168.7."+str(gw)+r" và DNS .242. Truy vấn \cmd{nslookup www.nhom7.lab} trả về địa chỉ máy chủ WEB là 192.168.7.243.",[(13,218,237,244),(13,244,231,281),(13,301,218,331),(6,337,176,354),(7,401,151,439)],(3,112,387,461),114)
    picture("Web"+lan,"Trình duyệt trên "+pc+" tải trang qua tên miền. Bảng kết quả ghi đủ ba MSSV, họ tên và tỉ lệ đóng góp.",[(104,96,226,119),(215,157,486,284)],(5,2,518,313),79)
section("A và B · Cùng LAN và qua một router")
picture("CaseA","A, sequence 73. ARP op 1 hỏi .4, op 2 trả lời. So sánh hai phía SW1, cặp MAC, cặp IP và TTL đều giữ nguyên. PC-S2 nhận Echo Request và phát Echo Reply.",[(8,315,244,341),(8,350,181,366),(8,398,181,412),(186,350,374,364),(186,398,374,412)],(4,314,391,462),77)
picture("CaseB","B, sequence 77. Hai hàng được đánh dấu lần lượt là frame phát từ PC-S1 và frame ra khỏi R1. IP giữ nguyên, MAC thay đổi và TTL giảm từ 128 xuống 127.",[(7,266,181,292),(7,315,181,342),(184,278,325,292),(184,326,325,342),(328,278,380,292),(328,326,380,342)],(4,217,393,364),77)
lines.append(r"\boxinfo{Trong mỗi cặp dòng, dòng đầu cho biết chỉ số sự kiện, thiết bị, hướng và sequence. Dòng kế tiếp ghi MAC nguồn và đích, IP nguồn và đích rồi đến TTL. Giá trị ICMP 8 là Echo Request, ICMP 0 là Echo Reply.}")
section("C · Phân giải bốn địa chỉ chặng kế")
picture("Cold","Lần chạy từ bảng ARP trống. Op 1 là yêu cầu, op 2 là trả lời. Bốn cặp hoàn tất lần lượt ứng với .1, .250, .254 và .130. Yêu cầu tìm .1 xuất hiện hai lần.",[(7,183,260,219),(7,219,260,243),(7,243,260,268),(7,268,260,294),(8,349,283,439)],(3,182,315,460),106)
picture("Progress","Khi cache chưa đủ, sequence 110 đi qua SW1, sequence 111 ra được khỏi R1, sequence 112 ra được khỏi R2. Các dòng này chỉ tính frame đi ra.",[(6,243,381,294),(6,340,381,366),(6,436,381,461)],(3,242,390,464),84)
section("C · Đường đi, ping và tracert")
picture("CaseC","Echo Request đầu tiên của lượt đã có ánh xạ, sequence 81. Bốn dòng đóng khung là C1 đến C4. SW1 và SW3 không giảm TTL.",[(8,y,182,y+14) for y in (230,278,302,326)]+[(185,y,328,y+14) for y in (230,278,302,326)]+[(329,y,381,y+14) for y in (230,278,302,326)],(4,215,391,365),60)
picture("Warm","Ping lại trong Realtime nhận đủ bốn phản hồi. Cả bốn dòng đều ghi TTL 125.",[(6,326,280,378),(17,399,280,415)],(3,280,318,442),57)
picture("Trace","PC-S1 dùng tracert tới PC-M1. Ba router trả lời trước khi probe có TTL 4 tới đích.",[(8,314,206,332),(155,361,233,416)],(4,306,302,445),58)
section("Bảng MAC của SW1 và ARP của R2")
picture("AfterC","Hai bản ghi động của SW1 nằm ở Fa0/24 và Fa0/1. Trên R2, hai dòng có tuổi bằng 0 chỉ R1 và R3. Ba dòng có dấu gạch ngang chỉ cổng của chính R2.",[(12,337,231,366),(9,399,373,412),(9,435,373,448)],(5,258,394,462),92)
lines.append(r"""\sub{Đối chiếu với bảng C1--C4}
\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llll@{}}
\toprule Thiết bị & Địa chỉ học được & Cổng & Vị trí trong frame\\\midrule
SW1 & 0090.2113.E49D & Fa0/1 & MAC nguồn C1\\
SW1 & 0060.47A8.9801 & Fa0/24 & MAC đích C1\\
R2 & .249 / 0060.47A8.9802 & Fa0/0 & MAC nguồn C2\\
R2 & .254 / 0002.4A22.AB02 & Fa0/1 & MAC đích C3\\\bottomrule
\end{tabular*}\par
\sub{Tại sao R2 vẫn chuyển được gói về PC-S1?}
R2 tra IP 192.168.7.3 trong bảng định tuyến và tìm thấy mạng Sales /25 qua 192.168.7.249. Bảng ARP đã có MAC của .249 nên R2 gửi được frame tới R1. R1 mới là router phát frame cuối cùng vào Sales.
\boxinfo{Cùng một gói IPv4 có thể nằm trong nhiều frame khác nhau. Để kiểm tra một chặng, hãy tìm cổng ra bằng prefix dài nhất, rồi tra MAC của chặng kế trên chính mạng của cổng đó.}""")
section("Kiểm tra sau khi mở lại Lab.pkt")
lines.append(r"Nhóm mở lại tệp đã lưu, đợi các cổng switch chuyển sang trạng thái chuyển tiếp và các PC nhận lại DHCP. Hai máy còn lại của Sales và Marketing cũng truy cập được cùng tên miền. Như vậy cả sáu PC đều đã hiển thị bảng thành viên.")
for suffix,pc in [('S2','PC-S2'),('M2','PC-M2')]:
    picture("Web"+suffix,pc+" hiển thị đủ ba hàng khi mở www.nhom7.lab sau khi nạp lại tệp.",[(104,96,226,119),(215,157,486,284)],(6,1,520,311),80)
lines.append(r"\boxinfo{Nếu vừa mở tệp và thấy đèn màu cam, hãy chờ switch ổn định hoặc dùng Fast Forward Time (Alt+D). Dùng \cmd{ipconfig /all} để kiểm tra gateway và DNS trước khi thử truy cập.}")
finish()
