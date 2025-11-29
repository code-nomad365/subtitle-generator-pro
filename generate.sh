#!/bin/bash
# 字幕生成腳本 - 專案主入口
#
# 這是一個包裝腳本，會直接呼叫 Python 的主程式。
# 所有參數都會直接傳遞給 main.py。

# 檢查是否提供了影片檔案
if [ -z "$1" ]; then
    echo "❌ 錯誤：請提供影片檔案路徑"
    echo ""
    echo "使用方法:"
    echo "  ./generate.sh <影片檔案路徑>"
    echo ""
    echo "範例:"
    echo "  ./generate.sh my_video.mp4"
    exit 1
fi

# 執行 Python 主程式，並傳遞所有參數
python3 main.py "$@"
