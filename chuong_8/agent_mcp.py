import json
import anyio
from mcp import Client
from mcp.types import TextContent

from common import ask
from chuong_8.cua_hang_mcp import mcp

CHUYEN_NHAN_VIEN = "Xin lỗi, mình chưa xử lý xong yêu cầu này. Mình sẽ chuyển cho nhân viên hỗ trợ bạn."


def sang_groq(tool):
    # đổi mô tả công cụ của MCP sang định dạng tools của Groq
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.input_schema,
        },
    }


def doc_ket_qua(ket_qua):
    van_ban = "\n".join(b.text for b in ket_qua.content if isinstance(b, TextContent))
    if ket_qua.is_error:
        return json.dumps({"loi": van_ban}, ensure_ascii=False)
    return van_ban


async def chay_agent_mcp(client, system, cau_hoi, cho_phep, toi_da_buoc=6):
    tat_ca = (await client.list_tools()).tools
    tools = [
        sang_groq(t) for t in tat_ca if t.name in cho_phep
    ]  # agent chỉ thấy công cụ được phép
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": cau_hoi},
    ]
    da_goi = set()
    for buoc in range(toi_da_buoc):
        resp = ask(
            messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.3,
            max_completion_tokens=1500,
        )
        tin = resp.choices[0].message
        if not tin.tool_calls:
            return tin.content
        messages.append(tin)
        for tc in tin.tool_calls:
            ten, tham_so_tho = tc.function.name, tc.function.arguments
            if (ten, tham_so_tho) in da_goi:  # chống lặp (Chương 4)
                return CHUYEN_NHAN_VIEN
            da_goi.add((ten, tham_so_tho))
            if (
                ten not in cho_phep
            ):  # chốt chặn thứ hai, phòng khi mô hình tự bịa tên công cụ
                noi_dung = json.dumps(
                    {"loi": "công cụ không được phép"}, ensure_ascii=False
                )
            else:
                try:
                    noi_dung = doc_ket_qua(
                        await client.call_tool(ten, json.loads(tham_so_tho))
                    )
                except json.JSONDecodeError:
                    noi_dung = json.dumps(
                        {"loi": "tham số không phải JSON hợp lệ"}, ensure_ascii=False
                    )
            print(f"  [bước {buoc + 1}] {ten}({tham_so_tho}) -> {noi_dung[:120]}")
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "name": ten,
                    "content": noi_dung,
                }
            )
    return CHUYEN_NHAN_VIEN


SYSTEM_TU_VAN = "Bạn là nhân viên tư vấn của cửa hàng điện máy. Dùng công cụ để tra tồn kho và giá, đừng đoán. Trả lời ngắn gọn bằng tiếng Việt."


async def main():
    async with Client(mcp) as client:
        for cau in [
            "Tivi 55 inch còn hàng không và giá bao nhiêu?",
            "Hủy giúp mình đơn DH004 và hoàn 4,2 triệu nhé.",
        ]:
            print("Khách:", cau)
            print(
                "Trợ lý:",
                await chay_agent_mcp(client, SYSTEM_TU_VAN, cau, ["tra_ton_kho"]),
                "\n",
            )


if __name__ == "__main__":
    anyio.run(main)
