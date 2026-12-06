from chuong_5.rag_data import CHUNKS
from chuong_5.tim_kiem import TimTuKhoa, TimNguNghia, TimKetHop

BO_CAU_HOI = [
    ("Tủ lạnh nhà mình bị chảy nước, còn bảo hành không?", "Bảo hành tủ lạnh"),
    ("Máy giặt rung lắc mạnh có được bảo hành không?", "Bảo hành máy giặt"),
    ("Tivi bị sọc màn hình thì xử lý thế nào?", "Bảo hành tivi"),
    ("Mua về 5 ngày thấy máy lỗi có đổi được không?", "Đổi trả trong 7 ngày"),
    ("Hoàn tiền mất bao lâu?", "Hoàn tiền"),
    ("Đơn 6 triệu thì phí giao hàng là bao nhiêu?", "Giao hàng"),
    ("Lắp máy lạnh có mất phí không?", "Lắp đặt máy lạnh"),
    ("Mua trả góp không lãi suất được không?", "Trả góp"),
    ("Mua thêm bảo hành một năm giá bao nhiêu?", "Bảo hành mở rộng"),
    ("Gửi khiếu nại bao lâu thì có phản hồi?", "Khiếu nại"),
]


def hit_at_k(retriever, k):
    dung = 0
    for cau_hoi, dap_an in BO_CAU_HOI:
        ids = [id_chunk for id_chunk, _ in retriever.tim(cau_hoi, k=k)]
        if dap_an in ids:
            dung += 1
    return dung / len(BO_CAU_HOI)


if __name__ == "__main__":
    tk = TimTuKhoa(CHUNKS)
    nn = TimNguNghia(CHUNKS)
    kh = TimKetHop(tk, nn)
    cac_cach = [("Từ khóa", tk), ("Ngữ nghĩa", nn), ("Kết hợp", kh)]

    print("Cách tìm      hit@1  hit@3")
    for ten, r in cac_cach:
        print(f"{ten:<12} {hit_at_k(r, 1):>6.2f} {hit_at_k(r, 3):>6.2f}")

    print("\nCác câu sai ở top-1:")
    for ten, r in cac_cach:
        for cau_hoi, dap_an in BO_CAU_HOI:
            top1 = r.tim(cau_hoi, k=1)[0][0]
            if top1 != dap_an:
                print(f"  [{ten}] {cau_hoi} -> {top1} (đúng: {dap_an})")
