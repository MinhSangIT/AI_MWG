import json
import os
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

import chuong_4.tools_dien_may as kho
from chuong_6.du_lieu_hoan_tien import DON_HANG_HOAN, NHAT_KY

mcp = MCPServer(
    "CuaHangDienMay",
    instructions="Tra tồn kho, tra đơn hàng của khách hiện tại và tạo yêu cầu hoàn tiền (chờ duyệt).",
)

# py -m chuong_7.bt

# Danh tính khách do NƠI KHỞI ĐỘNG server đặt, KHÔNG do mô hình điền.
# Đây chỉ là bản demo. Hệ thống thật phải dùng xác thực.
KHACH_ID = os.environ.get("KHACH_ID", "K1")

YEU_CAU = {}  # yêu cầu hoàn tiền đã tạo, khóa theo mã đơn (để idempotent)


@mcp.tool()
def tra_ton_kho(ten_san_pham: str) -> str:
    """Tra số lượng tồn kho và giá (VND) của một sản phẩm theo tên. Dùng khi khách hỏi còn hàng không hoặc giá bao nhiêu."""
    ket_qua = json.loads(kho.tra_ton_kho(ten_san_pham))
    if "loi" in ket_qua:
        raise ToolError(ket_qua["loi"])
    return json.dumps(ket_qua, ensure_ascii=False)


@mcp.tool()
def tra_don_hang(ma_don: str) -> str:
    """Tra trạng thái và giá trị của một đơn hàng thuộc về khách hiện tại. Dùng khi khách hỏi đơn hàng đang ở đâu."""
    don = DON_HANG_HOAN.get(ma_don.strip().upper())
    if don is None or don["khach_id"] != KHACH_ID:
        raise ToolError(
            "Không tìm thấy đơn hàng."
        )  # thông báo chung, không lộ đơn của người khác
    return json.dumps(
        {
            "ma_don": ma_don.strip().upper(),
            "trang_thai": don["trang_thai"],
            "gia_tri": don["gia_tri"],
        },
        ensure_ascii=False,
    )


@mcp.tool()
def tao_yeu_cau_hoan_tien(ma_don: str, so_tien_vnd: int, ly_do: str) -> str:
    # print("tao_yeu_cau_hoan_tien")
    """Tạo yêu cầu hoàn tiền ở trạng thái CHO_NHAN_VIEN cho một đơn của khách hiện tại. Công cụ này KHÔNG hoàn tiền, chỉ tạo yêu cầu để nhân viên duyệt. Chỉ gọi sau khi khách đã xác nhận mã đơn, số tiền và lý do."""
    ma = ma_don.strip().upper()
    don = DON_HANG_HOAN.get(ma)
    if don is None or don["khach_id"] != KHACH_ID:
        NHAT_KY.append(
            {
                "hanh_dong": "tu_choi",
                "ma_don": ma,
                "ly_do_noi_bo": "không tìm thấy hoặc không thuộc khách",
            }
        )
        raise ToolError("Yêu cầu chưa đủ điều kiện, cần nhân viên xử lý.")
    if (
        don["da_hoan_tien"]
        or don["trang_thai"] == "đã giao"
        or not (0 < so_tien_vnd <= don["gia_tri"])
    ):
        NHAT_KY.append(
            {
                "hanh_dong": "tu_choi",
                "ma_don": ma,
                "ly_do_noi_bo": "không đạt điều kiện",
            }
        )
        raise ToolError("Yêu cầu chưa đủ điều kiện, cần nhân viên xử lý.")
    if ma not in YEU_CAU:  # idempotent: gọi lại không tạo yêu cầu thứ hai
        YEU_CAU[ma] = {
            "so_tien_vnd": so_tien_vnd,
            "ly_do": ly_do[:200],
            "trang_thai": "CHO_NHAN_VIEN",
        }
        NHAT_KY.append(
            {"hanh_dong": "tao_yeu_cau", "ma_don": ma, "so_tien_vnd": so_tien_vnd}
        )

    print("YEU_CAU", YEU_CAU)
    print("NHAT_KY", NHAT_KY)
    return json.dumps(
        {"ma_don": ma, "trang_thai": YEU_CAU[ma]["trang_thai"]}, ensure_ascii=False
    )
