import sys
import anyio
from mcp import Client
from mcp.types import TextContent

from chuong_8.cua_hang_mcp import mcp


def in_ket_qua(nhan, ket_qua):
    van_ban = " | ".join(b.text for b in ket_qua.content if isinstance(b, TextContent))
    print(f"{nhan}: is_error={ket_qua.is_error} -> {van_ban}")


async def main():
    nguon = (
        "http://localhost:8000/mcp"
        if len(sys.argv) > 1 and sys.argv[1] == "http"
        else mcp
    )
    async with Client(nguon) as client:
        ds = await client.list_tools()
        for t in ds.tools:
            print("CÔNG CỤ:", t.name, "|", t.description)
            print("   schema:", t.input_schema)

        print("******************")
        in_ket_qua(
            "tồn kho",
            await client.call_tool("tra_ton_kho", {"ten_san_pham": "tivi 55 inch"}),
        )
        print("******************")
        in_ket_qua(
            "sản phẩm không có",
            await client.call_tool("tra_ton_kho", {"ten_san_pham": "điện thoại X"}),
        )
        print("******************")
        in_ket_qua(
            "đơn của người khác",
            await client.call_tool("tra_don_hang", {"ma_don": "DH003"}),
        )
        print("******************")
        in_ket_qua(
            "đơn của mình", await client.call_tool("tra_don_hang", {"ma_don": "DH0045"})
        )
        print("******************")
        in_ket_qua("công cụ không tồn tại", await client.call_tool("xoa_tat_ca", {}))
        print("******************")
        try:
            in_ket_qua(
                "sai kiểu tham số",
                await client.call_tool("tra_ton_kho", {"ten_san_pham": "123"}),
            )
        except Exception as loi:
            print("sai kiểu tham số: ném ngoại lệ ->", type(loi).__name__, loi)


anyio.run(main)
