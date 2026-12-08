from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from chuong_6.hoan_tien_graph import xay_graph
from chuong_6.du_lieu_hoan_tien import NHAT_KY
from common import THONG_KE
from chuong_6.du_lieu_hoan_tien import DON_HANG_HOAN

graph = xay_graph().compile(checkpointer=InMemorySaver())


def xu_ly(thread_id, khach_id, tin_nhan):
    config = {"configurable": {"thread_id": thread_id}}
    ket_qua = graph.invoke(
        {"khach_id": khach_id, "tin_nhan": tin_nhan, "loi": []}, config
    )
    while "__interrupt__" in ket_qua:
        yeu_cau = ket_qua["__interrupt__"][0].value
        print("  [CHỜ DUYỆT]", yeu_cau)
        tra_loi = input("  Duyệt? (y/n): ").strip().lower() == "y"
        # DON_HANG_HOAN["DH004"]["trang_thai"] = "đã giao"
        ket_qua = graph.invoke(Command(resume=tra_loi), config)
    return ket_qua["ket_qua"]


if __name__ == "__main__":
    cac_ca = [
        (
            "ca-1",
            "K1",
            "Mình muốn hủy đơn DH001 và hoàn 14 triệu 990 nghìn, đổi ý không mua nữa.",
        ),
        ("ca-2", "K1", "Hủy giúp mình đơn DH004, hoàn 4,2 triệu nhé."),
        ("ca-3", "K1", "Đơn DH002 mình muốn hoàn 7 triệu 290 nghìn."),
        ("ca-4", "K1", "Hoàn tiền đơn DH003 giúp mình, 3 triệu 5."),
    ]
    for thread_id, khach_id, tin in cac_ca:
        print("\nKhách", khach_id + ":", tin)
        print("Trợ lý:", xu_ly(thread_id, khach_id, tin))
        # print("  (tổng số lần gọi LLM đến giờ:", THONG_KE["so_lan_goi"], ")")
    print("\nNhật ký:")
    for dong in NHAT_KY:
        print(" ", dong)
