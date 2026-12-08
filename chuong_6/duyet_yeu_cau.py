from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from chuong_6.hoan_tien_graph import xay_graph
from chuong_6.du_lieu_hoan_tien import NHAT_KY

THREAD_ID = "hoan-tien-001"

with SqliteSaver.from_conn_string("hoan_tien.db") as checkpointer:
    graph = xay_graph().compile(checkpointer=checkpointer)
    config = {"configurable": {"thread_id": THREAD_ID}}
    snapshot = graph.get_state(config)
    print("Node đang chờ:", snapshot.next)
    print("State hiện tại:", snapshot.values)
    ket_qua = graph.invoke(Command(resume=True), config)
    print("Kết quả:", ket_qua["ket_qua"])
    print("Nhật ký:", NHAT_KY)
