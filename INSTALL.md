# 安裝指南

## 系統需求

- Python 3.9 或以上
- FFmpeg
- 至少 4GB RAM
- 至少 5GB 硬碟空間

## 1. 安裝 FFmpeg

#### macOS (推薦)
```bash
brew install ffmpeg
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update && sudo apt install ffmpeg
```

#### Windows
從 [FFmpeg 官網](https://ffmpeg.org/download.html) 下載並將其執行檔路徑加入到系統的 `PATH` 環境變數中。

## 2. 設定專案與安裝依賴 (推薦方法)

我們強烈建議使用 Python 虛擬環境，以避免與系統套件產生衝突。

### 步驟 1: 建立虛擬環境

在專案根目錄下執行：
```bash
python3 -m venv venv
```
這會建立一個名為 `venv` 的資料夾。

### 步驟 2: 啟用虛擬環境

#### macOS / Linux
```bash
source venv/bin/activate
```
啟用後，你的終端機提示符號前會出現 `(venv)`。

#### Windows
```bash
venv\Scripts\activate
```

### 步驟 3: 安裝 Python 套件

在已啟用虛擬環境的狀態下，安裝所有必要的套件：
```bash
pip install -r requirements.txt
```
這會安裝 `openai-whisper` 和 `google-genai` 等所有依賴。

## 3. 設定 Gemini API Key (翻譯功能需要)

如果需要使用翻譯功能，請設定您的 API Key。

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

## 4. 驗證安裝

在虛擬環境啟用狀態下：

```bash
# 1. 檢查 FFmpeg
ffmpeg -version

# 2. 檢查 Whisper
python -c "import whisper; print('✅ Whisper OK')"

# 3. 檢查 Gemini
python -c "from google import genai; print('✅ Gemini OK')"
```
如果三個指令都成功執行，代表安裝已完成！

---

### 備用安裝方法 (不推薦)

如果您不想使用虛擬環境，可以直接安裝套件到系統。這可能會與其他專案的依賴產生衝突。

```bash
# macOS 可能需要此參數
pip install --break-system-packages -r requirements.txt

# 一般情況
pip install -r requirements.txt
```

---

安裝完成後，請參考 [USAGE.md](USAGE.md) 了解使用方法。
