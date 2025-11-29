"""
Gemini 語音轉錄模組
使用 Google Gemini API 進行語音轉錄
"""

from pathlib import Path
from google import genai
from google.genai import types
import shutil
import tempfile


class GeminiTranscriber:
    """Gemini AI 語音轉錄器"""

    def __init__(self, config):
        """
        初始化 Gemini 轉錄器

        Args:
            config: 設定物件
        """
        self.config = config
        self.client = None
        self._setup_client()

    def _setup_client(self):
        """設定 Gemini API 客戶端"""
        api_key = self.config.get_gemini_api_key()
        self.client = genai.Client(api_key=api_key)
        print("   ✓ Gemini API 已連接")

    def transcribe(self, audio_path, video_name, language='ja'):
        """
        使用 Gemini API 進行語音轉錄

        Args:
            audio_path: 音訊檔案路徑
            video_name: 影片名稱
            language: 語言代碼

        Returns:
            Path: 生成的 SRT 字幕檔案路徑
        """
        audio_path = Path(audio_path)

        if not audio_path.exists():
            raise FileNotFoundError(f"音訊檔案不存在: {audio_path}")

        # 複製到臨時檔案（解決中文路徑問題）
        print(f"   📋 準備音訊檔案...")
        temp_dir = Path(tempfile.gettempdir())
        temp_audio_path = temp_dir / f"temp_audio_{language}.mp3"
        shutil.copy2(audio_path, temp_audio_path)

        try:
            # 上傳音訊檔案到 Gemini
            print(f"   📤 上傳音訊檔案到 Gemini...")
            audio_file = self.client.files.upload(file=temp_audio_path)

            print(f"   🎙️  進行語音轉錄...")

            # 建立轉錄提示詞
            lang_names = {
                'zh': '中文',
                'en': '英文',
                'ja': '日文',
                'ko': '韓文',
                'es': '西班牙文',
                'fr': '法文'
            }
            target_lang = lang_names.get(language, language)

            prompt = f"""請將以下音訊轉錄為{target_lang}文字，並輸出為 SRT 格式字幕。

要求：
1. 準確轉錄音訊內容
2. 輸出格式必須是標準 SRT 字幕格式
3. 每個字幕段落應包含：序號、時間戳（HH:MM:SS,mmm --> HH:MM:SS,mmm）、文字內容
4. 字幕應分段合理，避免過長或過短
5. 保持原音訊的語言

請只輸出 SRT 格式，不要包含其他說明文字。"""

            # 呼叫 Gemini API 進行轉錄
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[
                    prompt,
                    types.Part.from_uri(
                        file_uri=audio_file.uri,
                        mime_type=audio_file.mime_type
                    )
                ]
            )

            # 提取轉錄結果
            transcription_text = response.text.strip()

            # 如果是中文，進行校正以確保高品質
            if language == 'zh':
                print(f"   🔍 進行中文品質校正...")
                transcription_text = self._refine_chinese_transcription(transcription_text)

            # 生成 SRT 檔案
            output_path = audio_path.parent / f'{video_name}_{language}.srt'
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(transcription_text)

            print(f"   ✓ 轉錄完成")

            # 清理上傳的檔案
            try:
                self.client.files.delete(name=audio_file.name)
            except Exception:
                pass

            return output_path

        finally:
            # 清理臨時檔案
            try:
                temp_audio_path.unlink()
            except Exception:
                pass

    def _refine_chinese_transcription(self, srt_content):
        """
        校正中文轉錄結果以提升品質

        Args:
            srt_content: 原始 SRT 內容

        Returns:
            str: 校正後的 SRT 內容
        """
        prompt = """請校正以下中文 SRT 字幕的品質，要求：

1. 檢查標點符號是否正確（句號、逗號、問號等）
2. 修正可能的繁體/簡體不一致問題（統一為繁體中文）
3. 修正可能的語法錯誤或不自然的表述
4. 確保時間戳記格式正確（HH:MM:SS,mmm --> HH:MM:SS,mmm）
5. 保持原有的 SRT 格式不變

請只輸出校正後的完整 SRT 內容，不要包含其他說明。

原始 SRT：
""" + srt_content

        response = self.client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )

        return response.text.strip()