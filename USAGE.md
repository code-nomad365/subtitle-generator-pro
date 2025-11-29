# 使用說明

## 🚀 快速開始

### 基本用法

```bash
# 進入專案目錄
cd /Users/weicheng/subtitle-generator-pro

# 執行程式
python main.py video.mp4
```
程式將會引導您選擇**語音轉錄引擎**、影片的**原始語言**，以及是否需要**翻譯**成其他語言。

## ⚙️ 設定 Gemini API Key

只有在需要**翻譯**功能，或選擇使用 **Gemini API 進行語音轉錄**時，才需要設定 Gemini API Key。

1.  **建立設定檔**：
    在 `config` 資料夾中建立一個名為 `api.json` 的檔案。

2.  **填入 API Key**：
    將您的 API Key 填入 `api.json`，格式如下：
    ```json
    {
      "gemini_api_key": "your-google-api-key-here"
    }
    ```

3.  **取得 API Key**：
    您可以從 [Google AI Studio](https://aistudio.google.com/app/apikey) 取得免費的 API Key。

**隱私提示**：`config/api.json` 已被加入 `.gitignore`，所以您的 API Key 不會被上傳到 Git。

## 💡 使用範例

### 範例 1：處理日文影片，使用 Whisper 生成日文字幕

1.  執行程式：
    ```bash
    python main.py "my_video_in_japanese.mp4"
    ```
2.  在語音轉錄引擎選單中，選擇 `[1] Whisper`。
3.  在原始語言選單中，選擇 `[3] 日文 (ja)`。
4.  當詢問是否需要翻譯時，選擇 `[0] 不需要`。

**輸出**：
```
my_video_in_japanese/
├── my_video_in_japanese.mp4
└── my_video_in_japanese.srt  (日文字幕，帶有時間戳)
```

### 範例 2：處理英文影片，使用 Gemini API 生成英文原始字幕，並翻譯成中文

1.  確認 `config/api.json` 已設定好您的 API Key。
2.  執行程式：
    ```bash
    python main.py "my_english_podcast.mp4"
    ```
3.  在語音轉錄引擎選單中，選擇 `[2] Gemini API`。
4.  在原始語言選單中，選擇 `[2] 英文 (en)`。
5.  當詢問是否需要翻譯時，選擇 `[1] 需要`。
6.  接著，選擇 `[1] 中文 (zh)` 作為目標語言。

**輸出**：
```
my_english_podcast/
├── my_english_podcast.mp4
├── my_english_podcast.srt      (英文字幕，**無時間戳，單一段落**)
└── my_english_podcast_zh.srt   (中文字幕，**無時間戳，單一段落**)
```
**注意**：目前使用 Gemini API 進行語音轉錄時，由於 Gemini API 不直接提供帶有時間戳的逐字稿，生成的原始字幕和翻譯字幕將會是**單一段落且不包含時間戳**。這表示字幕將會是整段音訊的文字內容，而非分段顯示。

## ⚠️ 常見問題

### Q1: 程式執行失敗或找不到檔案

**錯誤**：`FileNotFoundError` 或 `python: can't open file 'main.py'`

**解決**：
請確認您在正確的專案根目錄下執行指令。
```bash
# 應位於 /Users/weicheng/subtitle-generator-pro
pwd
python main.py video.mp4
```

### Q2: API 相關錯誤

**錯誤**：`FileNotFoundError: 找不到 API 設定檔`

**解決**：
請確認 `config/api.json` 檔案存在且路徑正確。只有在選擇翻譯功能或 Gemini API 轉錄時才需要此檔案。

**錯誤**：`ValueError: API Key 未設定或無效`

**解決**：
請檢查 `config/api.json` 裡的 `gemini_api_key` 是否已正確填寫。

### Q3: 處理速度太慢

**說明**：
- Whisper 字幕生成（轉錄）過程完全使用您電腦的 CPU，因此需要較長時間。
- Gemini API 轉錄和翻譯過程使用雲端 API，速度較快，但會產生費用。
- 影片長度與處理時間成正比。

**建議**：
- 處理較短的影片以節省時間。
- 確保沒有其他耗費大量 CPU 資源的程式在背景執行。

