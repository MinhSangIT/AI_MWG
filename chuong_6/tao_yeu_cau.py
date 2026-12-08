from langgraph.checkpoint.sqlite import SqliteSaver
from chuong_6.hoan_tien_graph import xay_graph

THREAD_ID = "hoan-tien-001"

with SqliteSaver.from_conn_string("hoan_tien.db") as checkpointer:
    graph = xay_graph().compile(checkpointer=checkpointer)
    config = {"configurable": {"thread_id": THREAD_ID}}
    ket_qua = graph.invoke(
        {
            "khach_id": "K1",
            "tin_nhan": "Hủy giúp mình đơn DH004, hoàn 4,2 triệu nhé.",
            "loi": [],
        },
        config,
    )
    print("Đang chờ:", ket_qua["__interrupt__"][0].value)
