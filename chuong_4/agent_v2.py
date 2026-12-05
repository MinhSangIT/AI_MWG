import json
from chuong_4.common import ask
from chuong_4.agent import chay_tool  # dùng lại hàm của Chương 3

CHUYEN_NHAN_VIEN = "Xin lỗi, mình chưa xử lý xong yêu cầu này. Mình sẽ chuyển cho nhân viên hỗ trợ bạn."


def chay_agent(messages, tools, toi_da_buoc=6, toi_da_token=20000):
    tong_token = 0
    da_goi = set()
    for buoc in range(toi_da_buoc):
        resp = ask(
            messages,
            tools=tools,
            tool_choice="auto",
            temperature=0.3,
            max_completion_tokens=1500,
        )
        tong_token += resp.usage.total_tokens
        if tong_token > toi_da_token:
            print(f"  [dừng] vượt ngân sách token: {tong_token}")
            return CHUYEN_NHAN_VIEN
        tin = resp.choices[0].message
        if not tin.tool_calls:
            return tin.content  # câu trả lời cuối
        messages.append(tin)
        for tc in tin.tool_calls:
            dau_van_tay = (tc.function.name, tc.function.arguments)
            if dau_van_tay in da_goi:  # gọi lại đúng lời gọi cũ: dấu hiệu quẩn
                print(f"  [dừng] lặp lời gọi: {tc.function.name}")
                return CHUYEN_NHAN_VIEN
            da_goi.add(dau_van_tay)
            print(
                f"  [bước {buoc + 1}] gọi {tc.function.name}({tc.function.arguments})"
            )
            messages.append(chay_tool(tc))
    print("  [dừng] hết số bước")
    return CHUYEN_NHAN_VIEN
