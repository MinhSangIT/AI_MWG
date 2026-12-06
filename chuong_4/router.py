from chuong_4.common import ask
from chuong_4.agent_v2 import chay_agent
from chuong_4.tools_dien_may import TOOLS
import chuong_5.rag_tool

NHAN = ["tu_van", "tra_don", "khieu_nai", "khac", "chinh_sach"]

SYSTEM_ROUTER = """Phân loại tin nhắn của khách hàng cửa hàng điện máy vào đúng một nhãn.

### Nhãn
- tu_van: hỏi mua, so sánh, giá, còn hàng, hoặc cần tư vấn nên chọn gì.
- tra_don: hỏi tình trạng một đơn hàng, thường có mã đơn.
- khieu_nai:  phàn nàn, bức xúc về dịch vụ, giao hàng chậm, thái độ nhân viên.
- khac: mọi tin còn lại, kể cả không liên quan đến cửa hàng.
- chinh_sach: hỏi về quy định, điều kiện, thời gian, phí của bảo hành, đổi trả, hoàn tiền, giao hàng, lắp đặt, trả góp. 

Chỉ trả về đúng một nhãn, không giải thích."""

ROUTES = {
    "tu_van": {
        "system": "Bạn là nhân viên tư vấn bán hàng của cửa hàng điện máy. Dùng công cụ để tra tồn kho và giá, đừng đoán. Nếu công cụ báo lỗi, hãy hỏi lại khách. Trả lời ngắn gọn bằng tiếng Việt.",
        "tools": ["tra_ton_kho", "lay_ngay_hien_tai"],
    },
    "tra_don": {
        "system": "Bạn là nhân viên tra cứu đơn hàng. Dùng công cụ để tra đơn theo mã, đừng đoán. Nếu khách chưa nói mã đơn, hãy hỏi mã đơn. Trả lời ngắn gọn bằng tiếng Việt.",
        "tools": ["tra_don_hang", "lay_ngay_hien_tai"],
    },
    "khieu_nai": {
        "system": "Bạn là nhân viên tiếp nhận và xử lý khiếu nại. Trả lời ngắn gọn bằng tiếng Việt.",
        "tools": ["tra_don_hang", "lay_ngay_hien_tai"],
    },
    "chinh_sach": {
        "system": "Bạn là nhân viên tư vấn chính sách của cửa hàng điện máy. Luôn dùng công cụ tra_chinh_sach rồi chỉ trả lời dựa trên kết quả. Nếu kết quả không có thông tin, hãy nói 'Mình chưa có thông tin này' và đề nghị chuyển nhân viên. Cuối câu trả lời ghi nguồn dạng [tên mục]. Trả lời ngắn gọn bằng tiếng Việt.",
        "tools": ["tra_chinh_sach"],
    },
}


def chon_tools(ten_can):
    return [t for t in TOOLS if t["function"]["name"] in ten_can]


def phan_loai(tin, model=None):
    resp = ask(
        [
            {"role": "system", "content": SYSTEM_ROUTER},
            {"role": "user", "content": tin},
        ],
        temperature=0,
        max_completion_tokens=500,
    )
    nhan = resp.choices[0].message.content.strip()
    return nhan if nhan in NHAN else "khac"  # nhãn lạ thì xử lý như nhánh 'khac'


def xu_ly(tin):
    nhan = phan_loai(tin)
    print(f"[router] nhãn: {nhan}")
    if nhan in ROUTES:
        cau_hinh = ROUTES[nhan]
        messages = [
            {"role": "system", "content": cau_hinh["system"]},
            {"role": "user", "content": tin},
        ]
        return chay_agent(messages, chon_tools(cau_hinh["tools"]))
    # if nhan == "khieu_nai":
    #     # Thực tế: tạo phiếu cho nhân viên chăm sóc khách hàng. Ở đây chỉ mô phỏng.
    #     return "Mình rất tiếc về trải nghiệm này. Mình sẽ chuyển ý kiến của bạn cho nhân viên chăm sóc khách hàng."
    return "Mình là trợ lý của cửa hàng điện máy, hỗ trợ về mua hàng và đơn hàng. Bạn cần mình giúp gì thêm không?"


TIN_MAU = [
    "Mình cần mua tivi 55 inch cho phòng khách, khoảng 15 triệu, cần gấp trong tuần này.",
    "Tủ lạnh nhà mình đang bị chảy nước, còn bảo hành không shop?",
    "Hoàn tiền mất bao lâu?",
    "Đơn DH001 giao tới đâu rồi?",
    "Máy giặt giao trễ 3 ngày mà không ai báo, mình rất bực.",
    "Hôm nay trời đẹp quá nhỉ!",
    "Cho mình hỏi laptop cho dân thiết kế đồ họa, ngân sách thoải mái.",
]

TIN_MAU.append("Đơn DH001 giao tới đâu rồi?")

# TIN_MAU.append("Máy lạnh giao trễ 2 ngày mà nhân viên không báo gì cả.")

if __name__ == "__main__":
    # for tin in ["Tivi 55 inch còn hàng không?", "Đơn DH001 giao tới đâu rồi?"]:
    #     print("Khách:", tin)
    #     print("Trợ lý:", xu_ly(tin), "\n")

    for i, tin in enumerate(TIN_MAU, 1):
        # nhan = phan_loai(tin)

        print(f"Tin {i}: {tin}")
        print("Trợ lý:", xu_ly(tin), "\n")
        print("-" * 50)
