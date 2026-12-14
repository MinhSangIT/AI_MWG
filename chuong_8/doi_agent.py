import sys
import anyio
from mcp import Client

from common import ask, THONG_KE
from chuong_8.cua_hang_mcp import mcp
from chuong_8.agent_mcp import chay_agent_mcp

NHAN = ["tu_van", "don_hang", "hoan_tien", "khac"]

SYSTEM_ROUTER = """Phân loại tin nhắn của khách cửa hàng điện máy vào đúng một nhãn.
- tu_van: hỏi sản phẩm, giá, còn hàng, cần tư vấn chọn mua.
- don_hang: hỏi tình trạng một đơn hàng.
- hoan_tien: muốn hủy đơn hoặc hoàn tiền.
- khac: mọi tin còn lại.
Chỉ trả về đúng một nhãn, không giải thích."""

DOI = {
    "tu_van": {
        "system": "Bạn là nhân viên tư vấn. Dùng công cụ để tra tồn kho và giá, đừng đoán. Trả lời ngắn gọn bằng tiếng Việt.",
        "cho_phep": ["tra_ton_kho"],
    },
    "don_hang": {
        "system": "Bạn là nhân viên tra đơn hàng. Dùng công cụ để tra đơn, đừng đoán. Trả lời ngắn gọn bằng tiếng Việt.",
        "cho_phep": ["tra_don_hang"],
    },
    "hoan_tien": {
        "system": "Bạn là nhân viên tiếp nhận hoàn tiền. Tra đơn trước. Chỉ tạo yêu cầu khi khách đã nói rõ mã đơn, số tiền và lý do, và nói rõ đây chỉ là yêu cầu chờ nhân viên duyệt, chưa phải hoàn tiền. Trả lời ngắn gọn bằng tiếng Việt.",
        "cho_phep": ["tra_don_hang", "tao_yeu_cau_hoan_tien"],
    },
}

TAT_CA = ["tra_ton_kho", "tra_don_hang", "tao_yeu_cau_hoan_tien"]
SYSTEM_MOT_AGENT = "Bạn là nhân viên cửa hàng điện máy. Dùng công cụ để tra tồn kho, đơn hàng và tạo yêu cầu hoàn tiền (chỉ tạo yêu cầu chờ duyệt). Đừng đoán. Trả lời ngắn gọn bằng tiếng Việt."


def phan_loai(tin):
    resp = ask(
        [
            {"role": "system", "content": SYSTEM_ROUTER},
            {"role": "user", "content": tin},
        ],
        temperature=0,
        max_completion_tokens=500,
    )
    nhan = resp.choices[0].message.content.strip()
    return nhan if nhan in NHAN else "khac"


async def doi_agent(client, tin):
    nhan = phan_loai(tin)
    if nhan not in DOI:
        return "Mình hỗ trợ về sản phẩm, đơn hàng và hoàn tiền. Bạn cần mình giúp gì thêm không?"
    cau_hinh = DOI[nhan]
    return await chay_agent_mcp(client, cau_hinh["system"], tin, cau_hinh["cho_phep"])


async def mot_agent(client, tin):
    return await chay_agent_mcp(client, SYSTEM_MOT_AGENT, tin, TAT_CA)


CAU_HOI = [
    "Tivi 55 inch còn hàng không?",
    # "Đơn DH001 giao tới đâu rồi?",
    # "Mình muốn hủy đơn DH004 và hoàn 4,2 triệu, đổi ý không mua nữa.",
    # "Hoàn tiền đơn DH003 giúp mình.",
    # "Hôm nay trời đẹp quá nhỉ!",
    # "Máy giặt 9kg còn hàng không và giá bao nhiêu?",
]


async def main():
    cach = mot_agent if len(sys.argv) > 1 and sys.argv[1] == "mot" else doi_agent
    async with Client(mcp) as client:
        for cau in CAU_HOI:
            print("Khách:", cau)
            print("Trợ lý:", await cach(client, cau), "\n")
    print(
        "Cách chạy:",
        cach.__name__,
        "| số lần gọi LLM:",
        THONG_KE["so_lan_goi"],
        "| tổng token:",
        THONG_KE["tong_token"],
    )


if __name__ == "__main__":
    anyio.run(main)
