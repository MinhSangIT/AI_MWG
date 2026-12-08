import time
from groq import Groq, RateLimitError

MODEL = "openai/gpt-oss-120b"
MODEL_NHO = "qwen/qwen3.8-27b "  # model nhỏ cho việc dễ; kiểm tra trang Models và Limits của bạn
client = Groq()

THONG_KE = {"so_lan_goi": 0, "tong_token": 0}


def ask(messages, model=None, **kwargs):
    for attempt in range(3):
        try:
            resp = client.chat.completions.create(
                model=model or MODEL, messages=messages, **kwargs
            )
            # THONG_KE["so_lan_goi"] += 1
            # THONG_KE["tong_token"] += resp.usage.total_tokens
            # print(THONG_KE)
            return resp
        except RateLimitError:
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("Vẫn bị giới hạn tốc độ sau 3 lần thử")
