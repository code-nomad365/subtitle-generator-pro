# 字幕生成器 Pro

自動從無字幕影片生成中文字幕，支援 AI 翻譯功能。

## ✨ 特色功能

- 🎬 **自動提取音訊** - 使用 FFmpeg 從影片提取高品質音訊
- 🎙️ **AI 語音辨識** - 使用 OpenAI Whisper 進行語音轉文字
- 🌐 **智能翻譯** - 可選使用 Gemini 2.5 Flash 翻譯成其他語言
- 🤖 **自動選擇模型** - 智能偵測並使用最佳的 Whisper 模型
- 📁 **自動整理檔案** - 將所有相關檔案整理到專屬資料夾
- 💯 **高準確度** - 結合業界最佳的 AI 模型

## 🚀 快速開始

### 1. 安裝

詳細的安裝步驟請參考 [INSTALL.md](INSTALL.md)。我們強烈建議使用虛擬環境。

```bash
# 1. 安裝 ffmpeg (macOS)
brew install ffmpeg

# 2. 建立虛擬環境並啟用
python3 -m venv venv
source venv/bin/activate

# 3. 安裝依賴
pip install -r requirements.txt
```

### 2. 設定 API Key (翻譯功能需要)

若要使用翻譯功能，請在 `config/api.json` 檔案中設定您的 Google Gemini API Key。

詳細說明請參考 [INSTALL.md](INSTALL.md) 的「設定 Gemini API Key」章節。

### 3. 執行程式

```bash
# 基本用法
python main.py video.mp4

# 程式將會引導您選擇是否需要翻譯
```

## 📖 使用說明

詳細使用方法與範例請參考 [USAGE.md](USAGE.md)。

### 基本流程

1.  **啟動程式**
    ```bash
    python main.py 你的影片.mp4
    ```

2.  **選擇模式**
    - 選項 1：只生成中文字幕 (免費)
    - 選項 2：生成中文 + 英文翻譯字幕 (需 API Key)

3.  **自動處理**
    程式會自動完成音訊提取、語音轉錄、(可選)翻譯，並將所有檔案整理到一個與影片同名的資料夾中。

## ⚙️ 專案結構

```
subtitle-generator-pro/
├── main.py                 # 主程式
├── src/
│   ├── config.py           # 設定檔
│   ├── transcriber.py      # Whisper 轉錄模組
│   ├── translator.py       # Gemini 翻譯模組
│   └── file_manager.py     # 檔案管理模組
├── INSTALL.md              # 安裝指南
├── USAGE.md                # 使用說明
└── requirements.txt        # 依賴套件
```

## 🐛 故障排除

常見問題請參考 [USAGE.md](USAGE.md) 的「常見問題」章節。
