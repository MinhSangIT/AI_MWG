import json
from chuong_5.rag_data import CHUNKS
from chuong_5.tim_kiem import TimTuKhoa, TimNguNghia, TimKetHop
from chuong_4.tools_dien_may import TOOLS, HAM

_tk = TimTuKhoa(CHUNKS)
_nn = TimNguNghia(CHUNKS)
_kh = TimKetHop(_tk, _nn)
THEO_ID = {c["id"]: c for c in CHUNKS}


def tra_chinh_sach(cau_hoi):
    ket_qua = _kh.tim(cau_hoi, k=3)
    return json.dumps(
        [{"muc": i, "noi_dung": THEO_ID[i]["noi_dung"]} for i, _ in ket_qua],
        ensure_ascii=False,
    )


TOOL_CHINH_SACH = {
    "type": "function",
    "function": {
        "name": "tra_chinh_sach",
        "description": "Tìm các mục chính sách của cửa hàng (bảo hành, đổi trả, hoàn tiền, giao hàng, lắp đặt, trả góp, khiếu nại) liên quan đến câu hỏi. Dùng khi khách hỏi về quy định, điều kiện, thời gian hoặc phí. Trả về tối đa 3 mục kèm nội dung, chỉ được trả lời dựa trên nội dung này.",
        "parameters": {
            "type": "object",
            "properties": {
                "cau_hoi": {
                    "type": "string",
                    "description": "Câu hỏi của khách, giữ nguyên ý, ví dụ: Tủ lạnh chảy nước còn bảo hành không",
                },
            },
            "required": ["cau_hoi"],
        },
    },
}

HAM["tra_chinh_sach"] = tra_chinh_sach
TOOLS.append(TOOL_CHINH_SACH)
