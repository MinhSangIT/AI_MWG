import re
import numpy as np
from rank_bm25 import BM25Okapi
from fastembed import TextEmbedding
from chuong_5.rag_data import CHUNKS

MODEL_EMBED = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def tach_tu(van_ban):
    return re.findall(r"\w+", van_ban.lower())


class TimTuKhoa:
    def __init__(self, chunks):
        self.chunks = chunks
        self.bm25 = BM25Okapi([tach_tu(c["noi_dung"]) for c in chunks])

    def tim(self, cau_hoi, k=3):
        diem = self.bm25.get_scores(tach_tu(cau_hoi))
        thu_tu = np.argsort(diem)[::-1][:k]
        return [(self.chunks[i]["id"], float(diem[i])) for i in thu_tu]


class TimNguNghia:
    def __init__(self, chunks):
        self.chunks = chunks
        self.model = TextEmbedding(model_name=MODEL_EMBED)
        vec = np.array(list(self.model.embed([c["noi_dung"] for c in chunks])))
        self.vec = vec / np.linalg.norm(vec, axis=1, keepdims=True)

    def tim(self, cau_hoi, k=3):
        q = np.array(list(self.model.embed([cau_hoi])))[0]
        q = q / np.linalg.norm(q)
        diem = self.vec @ q
        thu_tu = np.argsort(diem)[::-1][:k]
        return [(self.chunks[i]["id"], float(diem[i])) for i in thu_tu]


def rrf(cac_xep_hang, k=60):
    diem = {}
    for xep_hang in cac_xep_hang:
        for hang, (id_chunk, _) in enumerate(xep_hang, start=1):
            diem[id_chunk] = diem.get(id_chunk, 0) + 1 / (k + hang)
    return sorted(diem.items(), key=lambda x: x[1], reverse=True)


class TimKetHop:
    def __init__(self, tu_khoa, ngu_nghia):
        self.tu_khoa = tu_khoa
        self.ngu_nghia = ngu_nghia
        self.n = len(tu_khoa.chunks)

    def tim(self, cau_hoi, k=3):
        a = self.tu_khoa.tim(cau_hoi, k=self.n)  # lấy xếp hạng đầy đủ của từng cách
        b = self.ngu_nghia.tim(cau_hoi, k=self.n)
        return rrf([a, b])[:k]


if __name__ == "__main__":
    tk = TimTuKhoa(CHUNKS)
    nn = TimNguNghia(CHUNKS)
    kh = TimKetHop(tk, nn)
    for cau_hoi in [
        "Mua trả góp không lãi suất được không?",
        "Tủ lạnh nhà mình bị chảy nước, còn bảo hành không?",
    ]:
        print("\nCâu hỏi:", cau_hoi)
        print("  Từ khóa  :", tk.tim(cau_hoi))
        print("  Ngữ nghĩa:", nn.tim(cau_hoi))
        print("  Kết hợp  :", kh.tim(cau_hoi))