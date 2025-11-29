# GEMINI.md

## 專案概覽

這是一個使用 Python 編寫的命令列工具，用於自動從影片檔案生成字幕。它利用 AI 模型進行高準確度的語音轉錄和翻譯。

主要工作流程如下：
1.  **音訊提取**：使用 `ffmpeg` 從給定的影片檔案中提取音訊，並轉換為 MP3 格式。
2.  **語音轉錄**：使用 `openai-whisper` 函式庫將音訊轉錄為中文文字，生成 SRT 字幕檔案。該工具會智慧選擇已下載的最佳 Whisper 模型以優化品質。
3.  **翻譯 (可選)**：如果使用者選擇，它會使用 Google Gemini API (`gemini-2.5-flash`) 將中文字幕翻譯成英文。
4.  **檔案整理**：所有生成的檔案（音訊、原始字幕、翻譯字幕）和原始影片都會被整齊地整理到一個以影片檔案命名的目錄中。

**核心技術**：
*   Python 3
*   `openai-whisper` 用於語音轉文字
*   `google-genai` 用於翻譯
*   `ffmpeg` 用於音訊處理

## 建置與執行

### 1. 安裝

**安裝系統依賴 (ffmpeg)**：
```bash
# 在 macOS 上使用 Homebrew
brew install ffmpeg

# 在 Debian/Ubuntu 上
sudo apt-get install ffmpeg
```

**安裝 Python 套件**：
```bash
pip install -r requirements.txt
```

### 2. API Key 設定

對於翻譯功能，您需要一個 Google Gemini API Key。

1.  在 `config` 目錄中建立一個名為 `api.json` 的檔案。
2.  將您的 API Key 以以下 JSON 格式加入此檔案：

    ```json
    {
      "gemini_api_key": "您的-api-key"
    }
    ```

您可以從 [Google AI Studio](https://aistudio.google.com/app/apikey) 取得 API Key。

`config/api.json` 檔案已包含在 `.gitignore` 中，因此您的 API Key 不會被提交到版本控制。

### 3. 執行應用程式

要為影片生成字幕：
```bash
python main.py /path/to/your/video.mp4
```
腳本隨後會提示您選擇是只生成中文字幕還是也將其翻譯成英文。

**範例**：
```bash
# 只生成中文字幕
python main.py my_awesome_video.mp4
# (選擇選項 1)

# 生成中文字幕並翻譯成英文
python main.py my_awesome_video.mp4
# (選擇選項 2)
```

### 4. 執行測試

此專案似乎沒有與 `pytest` 或 `unittest` 等框架整合的正式測試套件。然而，存在 `test_gemini.py` 和 `test_syntax.py` 檔案。僅從檔案名稱來看，它們的用途尚不明確，但它們似乎是用於獨立測試。

要執行語法檢查：
```bash
python test_syntax.py
```

## 開發慣例

*   **模組化**：程式碼被良好地組織成具有明確職責的模組：
    *   `main.py`：應用程式的入口點和協調器。
    *   `src/transcriber.py`：處理所有與 Whisper 相關的邏輯。
    *   `src/translator.py`：處理所有與 Gemini 相關的邏輯。
    *   `src/file_manager.py`：處理檔案操作（例如 `ffmpeg` 呼叫、移動檔案）。
    *   `src/config.py`：儲存靜態配置。
*   **錯誤處理**：`main.py` 中的主執行區塊包含 `try...except` 區塊，用於捕獲 `KeyboardInterrupt` 和其他異常，並提供友善的錯誤訊息。
*   **使用者互動**：應用程式透過命令列與使用者互動，以進行翻譯偏好等選擇。
*   **依賴項**：Python 依賴項透過 `requirements.txt` 進行管理。
*   **API Keys**：API Keys 透過環境變數安全處理，而不是硬編碼在原始碼中。
