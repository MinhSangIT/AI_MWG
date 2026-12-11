import sys
from chuong_7.bo_nho import TroLyCoNho, quen_khach
from common import THONG_KE

KICH_BAN = [
    "Chào shop, mình đang tìm tủ lạnh cho nhà nhỏ, ngân sách tối đa 12 triệu.",
    "Nhà mình có 3 người, bếp hơi chật.",
    "Tủ lạnh ngăn đá trên hay ngăn đá dưới thì tiện hơn?",
    "Mình hay nấu ăn nhiều, cần ngăn mát rộng.",
    "Loại inverter có tiết kiệm điện thật không?",
    "Bảo hành thường bao lâu vậy shop?",
    "Giao hàng ở quận 7 có nhanh không?",
    "Còn việc lắp đặt thì sao, có cần ra ống nước không?",
    "Mình sợ ồn vì phòng bếp liền phòng ngủ.",
    "Thế loại 300 lít thì có vừa bếp nhỏ không?",
    "Mình đổi ý chút, có nên mua máy lọc nước kèm không?",
    "Nhắc lại giúp mình: ngân sách tối đa mình đã nói là bao nhiêu và mình đang tìm sản phẩm gì?",
]


def chay(chien_luoc):
    khach_id = "khach-thu-" + chien_luoc
    quen_khach(khach_id)  # bắt đầu từ hồ sơ trống
    tro_ly = TroLyCoNho(khach_id, chien_luoc)
    tra_loi = ""
    for tin in KICH_BAN:
        tra_loi = tro_ly.noi(tin)
    return tro_ly.token_vao, tra_loi


if __name__ == "__main__":
    chien_luoc = sys.argv[1] if len(sys.argv) > 1 else "day_du"
    token_vao, cau_cuoi = chay(chien_luoc)
    print("Chiến lược:", chien_luoc)
    print("Token vào mỗi lượt:", token_vao)
    print("Tổng token vào:", sum(token_vao))
    print("Số lần gọi LLM (gồm tóm tắt và trích xuất):", THONG_KE["so_lan_goi"])
    print("Câu trả lời cuối:", cau_cuoi)
    print(
        "Có nhắc 12 và tủ lạnh (kiểm tra thô):",
        "12" in cau_cuoi and "tủ lạnh" in cau_cuoi.lower(),
    )

# flow đây đủ:tin moi, ls.append tin moi, xay_mess (system + ls), ask , ls.append tl,