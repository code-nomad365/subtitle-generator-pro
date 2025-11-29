#!/usr/bin/env python3
"""
語法測試腳本 - 不需要實際執行，只檢查語法
"""

import sys
from pathlib import Path

# 測試導入（模擬）
print("✓ Python 基本語法正常")
print(f"✓ Python 版本: {sys.version}")
print(f"✓ 專案路徑: {Path(__file__).parent}")

# 測試檔案結構
project_root = Path(__file__).parent
required_files = [
    'main.py',
    'src/__init__.py',
    'src/config.py',
    'src/transcriber.py',
    'src/translator.py',
    'src/file_manager.py',
    'README.md',
    'requirements.txt'
]

print("\n檢查專案檔案:")
all_exist = True
for file in required_files:
    file_path = project_root / file
    exists = file_path.exists()
    status = "✓" if exists else "✗"
    print(f"  {status} {file}")
    if not exists:
        all_exist = False

if all_exist:
    print("\n✅ 所有必要檔案都存在!")
else:
    print("\n⚠️ 有檔案缺失")

# 測試 main.py 語法
print("\n檢查 main.py 語法:")
main_py = project_root / 'main.py'
try:
    with open(main_py, 'r') as f:
        code = f.read()
        compile(code, 'main.py', 'exec')
    print("  ✓ main.py 語法正確")
except SyntaxError as e:
    print(f"  ✗ main.py 語法錯誤: {e}")

print("\n專案結構驗證完成!")
