import json
from typing import TypedDict, Optional
from pydantic import BaseModel, ValidationError
from groq import BadRequestError
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from common import ask
from chuong_6.du_lieu_hoan_tien import DON_HANG_HOAN, NGUONG_QUAN_LY, NHAT_KY


class HoanTienState(TypedDict, total=False):
    khach_id: str  # lấy từ phiên đăng nhập, KHÔNG lấy từ LLM
    tin_nhan: str
    ma_don: Optional[str]
    so_tien: Optional[int]
    ly_do: Optional[str]
    loi: list  # lý do nội bộ khiến yêu cầu bị chặn
    duyet_nhan_vien: Optional[bool]
    duyet_quan_ly: Optional[bool]
    ket_qua: str


# ---------- Bước 1: LLM chỉ làm đúng một việc là trích xuất ----------
class YeuCauHoan(BaseModel):
    ma_don: Optional[str] = None
    so_tien_vnd: Optional[int] = None
    ly_do: Optional[str] = None


SYSTEM_TRICH_XUAT = """Trích xuất yêu cầu hoàn tiền từ tin nhắn của khách.
- ma_don: mã đơn hàng dạng DHxxx, nếu không có thì null.
- so_tien_vnd: số tiền khách muốn hoàn, đổi sang đồng (ví dụ 5,5 triệu = 5500000), nếu không có thì null.
- ly_do: lý do ngắn gọn, nếu không có thì null.
Chỉ lấy thông tin có trong tin nhắn, không đoán."""


def phan_tich(state):
    for lan in range(3):
        try:
            resp = ask(
                [
                    {"role": "system", "content": SYSTEM_TRICH_XUAT},
                    {"role": "user", "content": state["tin_nhan"]},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "yeu_cau_hoan",
                        "schema": YeuCauHoan.model_json_schema(),
                    },
                },
                max_completion_tokens=1500,
            )
            kq = YeuCauHoan.model_validate(json.loads(resp.choices[0].message.content))
            return {"ma_don": kq.ma_don, "so_tien": kq.so_tien_vnd, "ly_do": kq.ly_do}
        except (ValidationError, json.JSONDecodeError, BadRequestError) as loi:
            print(f"  [phan_tich] lần {lan + 1} thất bại: {loi}")
    return {"ma_don": None, "so_tien": None, "ly_do": None}


# ---------- Bước 2: code kiểm tra, không dùng LLM ----------
def kiem_tra(state):
    loi = []
    ma_don = (state.get("ma_don") or "").strip().upper()
    so_tien = state.get("so_tien")
    don = DON_HANG_HOAN.get(ma_don)
    if not ma_don or so_tien is None:
        loi.append("thiếu mã đơn hoặc số tiền")
    elif don is None:
        loi.append("không tìm thấy đơn hàng")
    else:
        if don["khach_id"] != state["khach_id"]:
            loi.append("đơn không thuộc khách này")
        if don["da_hoan_tien"]:
            loi.append("đơn đã được hoàn tiền trước đó")
        if so_tien <= 0 or so_tien > don["gia_tri"]:
            loi.append("số tiền không hợp lệ hoặc vượt giá trị đơn")
        if don["trang_thai"] == "đã giao":
            loi.append("đơn đã giao, cần nhân viên xử lý")
    return {"ma_don": ma_don, "loi": loi}

def xac_nhan_tien(state):
    ma_don = (state.get("ma_don") or "").strip().upper()
    so_tien = state.get("so_tien")
    don = DON_HANG_HOAN.get(ma_don)
    if so_tien != don["gia_tri"]:
        print(don["gia_tri"])
        quyet_dinh = interrupt(
            {
                "cau_hoi": "so tien hoan: " + str(don["gia_tri"]) + "dung không?",
                "ma_don": state["ma_don"],
                "so_tien": state["so_tien"],
                "ly_do": "so tien khac",
            }
        )

    return {
        "duyet_nhan_vien": quyet_dinh is True
    }  # chỉ đúng True mới là duyệt, còn lại là từ chối


# ---------- Bước 3: hai điểm dừng chờ người ----------
def nhan_vien_duyet(state):
    quyet_dinh = interrupt(
        {
            "cau_hoi": "Nhân viên có duyệt hoàn tiền không?",
            "ma_don": state["ma_don"],
            "so_tien": state["so_tien"],
            "ly_do": state.get("ly_do"),
        }
    )

    return {
        "xac_nhan_tien": quyet_dinh is True
    }  # chỉ đúng True mới là duyệt, còn lại là từ chối


def quan_ly_duyet(state):
    quyet_dinh = interrupt(
        {
            "cau_hoi": "Số tiền vượt ngưỡng. Quản lý có duyệt không?",
            "ma_don": state["ma_don"],
            "so_tien": state["so_tien"],
        }
    )
    return {"duyet_quan_ly": quyet_dinh is True}


# ---------- Bước 4: hành động có tác dụng phụ ----------
def thuc_hien(state):
    don = DON_HANG_HOAN[state["ma_don"]]

    if don["trang_thai"] == "đã giao":
        don["da_hoan_tien"] = False
        NHAT_KY.append(
            {
                "ma_don": state["ma_don"],
                "so_tien": state["so_tien"],
                "hanh_dong": "đổi trạng thái trong lúc chờ, cần nhân viên xử lý",
            }
        )
        return {
                "ket_qua": "Mình chưa thể xử lý yêu cầu hoàn tiền này và sẽ nhờ nhân viên hỗ trợ bạn."
            }


    if not don["da_hoan_tien"]:  # idempotent: chạy lại không hoàn lần hai
        don["da_hoan_tien"] = True
        NHAT_KY.append(
            {
                "ma_don": state["ma_don"],
                "so_tien": state["so_tien"],
                "hanh_dong": "hoan_tien",
            }
        )
    return {
        "ket_qua": "Đã tạo hoàn tiền "
        + format(state["so_tien"], ",")
        + " VND cho đơn "
        + state["ma_don"]
        + ". Tiền về trong 5 đến 7 ngày làm việc."
    }


def tu_choi(state):
    NHAT_KY.append(
        {
            "ma_don": state.get("ma_don"),
            "hanh_dong": "tu_choi",
            "ly_do_noi_bo": state.get("loi"),
            "duyet_nhan_vien": state.get("duyet_nhan_vien"),
            "duyet_quan_ly": state.get("duyet_quan_ly"),
        }
    )
    # Khách chỉ thấy thông báo chung, không lộ lý do nội bộ (ví dụ đơn của người khác).
    # Thực tế: tạo phiếu cho nhân viên. Ở đây chỉ mô phỏng.
    return {
        "ket_qua": "Mình chưa thể xử lý yêu cầu hoàn tiền này và sẽ nhờ nhân viên hỗ trợ bạn."
    }


# ---------- Các hàm chọn node kế tiếp (conditional edge) ----------
def sau_kiem_tra(state):
    return "tu_choi" if state.get("loi") else "xac_nhan_tien"

        
def sau_nhan_vien(state):
    if not state.get("duyet_nhan_vien"):
        return "tu_choi"
    return "quan_ly_duyet" if state["so_tien"] > NGUONG_QUAN_LY else "thuc_hien"

def sau_xac_nhan_tien(state):
    if not state.get("xac_nhan_tien"):
        return "tu_choi"
    return "nhan_vien_duyet"


def sau_quan_ly(state):
    return "thuc_hien" if state.get("duyet_quan_ly") else "tu_choi"


def xay_graph():
    b = StateGraph(HoanTienState)
    b.add_node("phan_tich", phan_tich)
    b.add_node("kiem_tra", kiem_tra)
    b.add_node("nhan_vien_duyet", nhan_vien_duyet)
    b.add_node("quan_ly_duyet", quan_ly_duyet)
    b.add_node("thuc_hien", thuc_hien)
    b.add_node("tu_choi", tu_choi)
    b.add_node("xac_nhan_tien", xac_nhan_tien)
    b.add_edge(START, "phan_tich")
    b.add_edge("phan_tich", "kiem_tra")
    b.add_conditional_edges("kiem_tra", sau_kiem_tra)
    b.add_conditional_edges("xac_nhan_tien", sau_xac_nhan_tien)    
    b.add_conditional_edges("nhan_vien_duyet", sau_nhan_vien)
    b.add_conditional_edges("quan_ly_duyet", sau_quan_ly)
    b.add_edge("thuc_hien", END)
    b.add_edge("tu_choi", END)
    return b  # chưa compile, để nơi gọi gắn checkpointer
