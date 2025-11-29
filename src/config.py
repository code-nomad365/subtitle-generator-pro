"""
設定檔案
"""
import json
from pathlib import Path


class Config:
    """專案設定"""

    # Whisper 設定
    WHISPER_MODEL = 'base'  # 預設模型（會自動偵測已下載的模型）
    WHISPER_LANGUAGE = 'zh'  # 中文

    # Gemini 設定
    GEMINI_MODEL = 'gemini-2.5-Flash'  # Gemini 2.5 Flash
    DEFAULT_TARGET_LANG = 'en'  # 預設翻譯目標語言

    # FFmpeg 設定
    AUDIO_SAMPLE_RATE = 16000  # 16kHz（Whisper 最佳化）
    AUDIO_CHANNELS = 1  # 單聲道

    def __init__(self):
        self.config_dir = Path(__file__).parent.parent / 'config'

    def get_gemini_api_key(self):
        """從 config/api.json 讀取 Gemini API Key"""
        api_file = self.config_dir / 'api.json'
        if not api_file.exists():
            raise FileNotFoundError(
                f"❌ 找不到 API 設定檔: {api_file}\n\n"
                "請建立 `config/api.json` 檔案，並填入您的 API Key：\n"
                '{\n  "gemini_api_key": "your-api-key-here"\n}'
            )

        with open(api_file, 'r', encoding='utf-8') as f:
            try:
                api_config = json.load(f)
                api_key = api_config.get('gemini_api_key')
                if not api_key or api_key == "your-api-key-here":
                    raise ValueError("API Key 未設定或無效")
                return api_key
            except json.JSONDecodeError:
                raise ValueError(f"❌ API 設定檔格式錯誤: {api_file}")
