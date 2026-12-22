"""Phân loại phản hồi bằng OpenAI."""
import re

import pandas as pd
import requests

URL = "https://api.openai.com/v1/chat/completions"


def read_feedback(file) -> pd.DataFrame:
    try:
        data = pd.read_csv(file)
    except Exception as exc:
        raise ValueError("Không đọc được file CSV.") from exc
    if "Nội dung" not in data.columns:
        raise ValueError("File thiếu cột: Nội dung")
    return data


def _clean(text: str) -> str:
    text = re.sub(r"\S+@\S+", "[email]", str(text))
    return re.sub(r"\+?\d[\d .-]{7,}\d", "[số điện thoại]", text)


def classify(texts: list[str], api_key: str) -> list[str]:
    labels = []
    for text in texts:
        try:
            response = requests.post(URL, timeout=60, headers={"Authorization": f"Bearer {api_key}"}, json={
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": f"Phân loại: Khen, Chê hoặc Góp ý. Chỉ trả 1 từ.\n{_clean(text)}"}],
            })
            response.raise_for_status()
            labels.append(response.json()["choices"][0]["message"]["content"].strip())
        except Exception as exc:
            raise ValueError("Không gọi được OpenAI. Kiểm tra mạng và khoá truy cập rồi thử lại.") from exc
    return labels
