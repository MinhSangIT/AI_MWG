VAN_BAN = """# Chính sách cửa hàng (dữ liệu giả lập)

## Bảo hành tủ lạnh
Tủ lạnh được bảo hành 24 tháng cho lỗi do nhà sản xuất. Máy nén được bảo hành 60 tháng. Hiện tượng chảy nước do tắc ống xả nước đá hoặc lắp đặt sai không thuộc lỗi nhà sản xuất, nhưng cửa hàng hỗ trợ kiểm tra miễn phí trong 12 tháng đầu.

## Bảo hành máy giặt
Máy giặt được bảo hành 24 tháng, riêng động cơ được bảo hành 60 tháng. Máy rung lắc mạnh do đặt không cân bằng không thuộc diện bảo hành, nhân viên sẽ hướng dẫn cân chỉnh miễn phí.

## Bảo hành tivi
Tivi được bảo hành 24 tháng. Lỗi sọc màn hình, mất hình, mất tiếng do nhà sản xuất được sửa hoặc đổi miễn phí. Màn hình bị vỡ do va đập không được bảo hành.

## Đổi trả trong 7 ngày
Sản phẩm lỗi do nhà sản xuất được đổi mới trong 7 ngày đầu kể từ ngày nhận hàng, với điều kiện còn đủ hộp, phụ kiện và hóa đơn. Sản phẩm đã sử dụng nhiều hoặc hư hỏng do người dùng không được đổi.

## Hoàn tiền
Hoàn tiền áp dụng khi hủy đơn trước lúc giao, hoặc khi cửa hàng hết hàng tương đương để đổi. Thời gian hoàn tiền là 5 đến 7 ngày làm việc sau khi yêu cầu được duyệt. Nhân viên duyệt hoàn tiền, số tiền trên 10 triệu đồng cần quản lý duyệt.

## Giao hàng
Giao hàng nội thành TP.HCM trong 1 đến 2 ngày, các tỉnh khác trong 3 đến 5 ngày. Miễn phí giao hàng cho đơn từ 5 triệu đồng. Nếu giao trễ so với ngày hẹn, cửa hàng sẽ thông báo cho khách.

## Lắp đặt máy lạnh
Cửa hàng lắp đặt máy lạnh miễn phí với ống đồng đến 3 mét, phần vượt quá tính phí theo mét. Việc lắp đặt được thực hiện trong vòng 48 giờ sau khi giao hàng.

## Trả góp
Trả góp lãi suất 0% kỳ hạn 6 hoặc 12 tháng cho đơn từ 3 triệu đồng khi dùng thẻ tín dụng liên kết. Hồ sơ được duyệt trong ngày.

## Bảo hành mở rộng
Khách có thể mua gói bảo hành mở rộng thêm 12 tháng với giá bằng 5% giá sản phẩm. Gói này phải đăng ký trong 30 ngày kể từ ngày mua.

## Khiếu nại
Khiếu nại được gửi qua tổng đài hoặc qua trợ lý. Nhân viên chăm sóc khách hàng phản hồi trong vòng 24 giờ làm việc.
"""


def tach_chunk(van_ban):
    chunks = []
    for phan in van_ban.split("\n## ")[1:]:
        tieu_de, _, noi_dung = phan.partition("\n")
        tieu_de = tieu_de.strip()
        chunks.append({"id": tieu_de, "noi_dung": f"{tieu_de}. {noi_dung.strip()}"})
    return chunks


CHUNKS = tach_chunk(VAN_BAN)

if __name__ == "__main__":
    print(len(CHUNKS), "chunk")
    print(CHUNKS[0])
