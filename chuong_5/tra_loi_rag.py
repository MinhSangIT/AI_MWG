import re
from chuong_4.common import ask
from chuong_5.rag_data import CHUNKS
from chuong_5.tim_kiem import TimTuKhoa, TimNguNghia, TimKetHop

SYSTEM_RAG = """Bạn là nhân viên chăm sóc khách hàng của cửa hàng điện máy.

Chỉ trả lời dựa trên phần TÀI LIỆU được cung cấp trong tin nhắn của người dùng.

Nếu TÀI LIỆU không có thông tin để trả lời:
- Nói rõ "Mình chưa có thông tin này".
- Đề nghị chuyển nhân viên hỗ trợ.
- Không được đoán.
- Không cần trích dẫn nguồn.

Nếu TÀI LIỆU có thông tin để trả lời:
- Chỉ sử dụng thông tin trong TÀI LIỆU.
- Cuối câu trả lời ghi nguồn dạng [tên mục].
- Chỉ trích dẫn mục thực sự hỗ trợ câu trả lời.

Trả lời ngắn gọn bằng tiếng Việt."""

THEO_ID = {c["id"]: c for c in CHUNKS}


def tra_loi(cau_hoi, retriever, k=3):
    ket_qua = retriever.tim(cau_hoi, k=k)
    nguon_da_tim = [id_chunk for id_chunk, _ in ket_qua]
    phan = []
    for id_chunk in nguon_da_tim:
        phan.append("[" + id_chunk + "]\n" + THEO_ID[id_chunk]["noi_dung"])
    ngu_canh = "\n\n".join(phan)
    messages = [
        {"role": "system", "content": SYSTEM_RAG},
        {
            "role": "user",
            "content": "TÀI LIỆU:\n" + ngu_canh + "\n\nCÂU HỎI: " + cau_hoi,
        },
    ]
    resp = ask(messages, temperature=0.2, max_completion_tokens=1500)
    return resp.choices[0].message.content, nguon_da_tim


def nguon_hop_le(cau_tra_loi, nguon_da_tim):
    da_trich = re.findall(r"\[([^\]]+)\]", cau_tra_loi)
    
    if not da_trich:
        return False
    
    return all(t in nguon_da_tim for t in da_trich)


if __name__ == "__main__":
    tk = TimTuKhoa(CHUNKS)
    nn = TimNguNghia(CHUNKS)
    kh = TimKetHop(tk, nn)
    for cau_hoi in [
        "Máy lạnh mua trả góp có được lắp đặt miễn phí không?",
        "Cửa hàng có bán điện thoại không?",
    ]:
        cau_tra_loi, nguon = tra_loi(cau_hoi, nn)
        print("Khách:", cau_hoi)
        print("Nguồn đã tìm:", nguon)
        print("Trợ lý:", cau_tra_loi)
        print("Nguồn trích hợp lệ:", nguon_hop_le(cau_tra_loi, nguon), "\n")
