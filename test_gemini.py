#!/usr/bin/env python3
"""
測試 Gemini API 連接
"""

import os
from google import genai

# 檢查 API Key
api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    print("❌ 找不到 GEMINI_API_KEY 環境變數")
    print("\n請先設定 API Key：")
    print("  export GEMINI_API_KEY='your-api-key-here'")
    print("\n取得 API Key：")
    print("  https://aistudio.google.com/app/apikey")
    exit(1)

print("✓ 找到 API Key")
print(f"✓ API Key 開頭: {api_key[:10]}...")

# 測試連接
try:
    print("\n🤖 測試 Gemini API 連接...")

    # The client gets the API key from the environment variable `GEMINI_API_KEY`.
    client = genai.Client()

    response = client.models.generate_content(
        model="gemini-2.0-flash-exp",
        contents="Explain how AI works in a few words"
    )

    print("✅ Gemini API 連接成功！\n")
    print("回應內容：")
    print(response.text)

except Exception as e:
    print(f"❌ Gemini API 連接失敗: {e}")
    exit(1)
