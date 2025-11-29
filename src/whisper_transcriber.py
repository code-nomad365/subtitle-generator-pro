"""
Whisper 語音轉錄模組
使用 OpenAI Whisper 進行語音轉文字
"""

import whisper
from pathlib import Path
import datetime


class WhisperTranscriber:
    """Whisper 語音轉錄器"""

    def __init__(self, config):
        """
        初始化 Whisper 轉錄器

        Args:
            config: 設定物件
        """
        self.config = config
        self.model = None

    def _load_model(self):
        """載入 Whisper 模型（自動選擇最佳模型）"""
        if self.model is not None:
            return

        model_size = self._select_best_model()
        print(f"   📦 載入 Whisper {model_size} 模型...")

        # 檢查模型是否已下載
        cache_dir = Path.home() / '.cache' / 'whisper'
        model_file = cache_dir / f'{model_size}.pt'

        if model_file.exists():
            print(f"   ✓ 使用已下載的模型")
        else:
            print(f"   ⬇️  首次使用，正在下載模型（約 {self._get_model_size(model_size)}）...")
            print(f"   💡 下載後會儲存在: {cache_dir}")

        self.model = whisper.load_model(model_size)
        print(f"   ✓ 模型已載入\n")

    def _select_best_model(self):
        """
        自動選擇最佳模型

        策略：
        - 優先使用 base 模型（平衡速度和準確度）
        - 如果已經下載 medium 或 small，則使用已下載的
        """
        cache_dir = Path.home() / '.cache' / 'whisper'

        # 檢查已下載的模型
        available_models = []
        for model_name in ['medium', 'small', 'base', 'tiny']:
            model_file = cache_dir / f'{model_name}.pt'
            if model_file.exists():
                available_models.append(model_name)

        # 如果已經有更好的模型，使用它
        if 'medium' in available_models:
            print("   💡 偵測到已下載的 medium 模型，使用高品質模式")
            return 'medium'
        elif 'small' in available_models:
            print("   💡 偵測到已下載的 small 模型")
            return 'small'
        elif 'base' in available_models:
            return 'base'
        else:
            # 預設使用 base（平衡選擇）
            print("   💡 首次使用，選擇 base 模型（平衡速度和品質）")
            return 'base'

    def _get_model_size(self, model_name):
        """取得模型大小說明"""
        sizes = {
            'tiny': '75 MB',
            'base': '139 MB',
            'small': '500 MB',
            'medium': '1.5 GB'
        }
        return sizes.get(model_name, '未知')

    def transcribe(self, audio_path, output_name=None, language='zh'):
        """
        轉錄音訊檔案

        Args:
            audio_path: 音訊檔案路徑
            output_name: 輸出檔案名稱（不含副檔名）
            language: 來源語言代碼

        Returns:
            Path: SRT 字幕檔案路徑
        """
        audio_path = Path(audio_path)

        if not audio_path.exists():
            raise FileNotFoundError(f"找不到音訊檔案: {audio_path}")

        # 載入模型
        self._load_model()

        # 開始轉錄
        print(f"   🎤 正在轉錄音訊...")
        result = self.model.transcribe(
            str(audio_path),
            language=language,
            verbose=False
        )

        # 生成 SRT 檔案
        if output_name is None:
            output_name = audio_path.stem

        srt_path = audio_path.parent / f'{output_name}.srt'
        self._generate_srt(result['segments'], srt_path)

        # 顯示統計資訊
        word_count = len(result['text'].split())
        segment_count = len(result['segments'])
        duration = result['segments'][-1]['end'] if result['segments'] else 0

        print(f"   ✓ 轉錄完成")
        print(f"   📊 統計: {word_count} 字 | {segment_count} 段 | {int(duration//60)}:{int(duration%60):02d}")

        return srt_path

    def _generate_srt(self, segments, output_path):
        """
        生成 SRT 字幕檔案

        Args:
            segments: Whisper 轉錄的片段
            output_path: 輸出檔案路徑
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, segment in enumerate(segments, 1):
                start = self._format_timestamp(segment['start'])
                end = self._format_timestamp(segment['end'])
                text = segment['text'].strip()

                f.write(f"{i}\n")
                f.write(f"{start} --> {end}\n")
                f.write(f"{text}\n\n")

    @staticmethod
    def _format_timestamp(seconds):
        """
        將秒數轉換為 SRT 時間戳格式

        Args:
            seconds: 秒數（浮點數）

        Returns:
            str: HH:MM:SS,mmm 格式的時間戳
        """
        td = datetime.timedelta(seconds=seconds)
        hours = int(td.total_seconds() // 3600)
        minutes = int((td.total_seconds() % 3600) // 60)
        secs = int(td.total_seconds() % 60)
        millis = int((td.total_seconds() % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
