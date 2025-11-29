"""
檔案管理模組
負責音訊提取、檔案整理等操作
"""

import subprocess
import shutil
from pathlib import Path


class FileManager:
    """檔案管理器"""

    def extract_audio(self, video_path):
        """
        從影片提取音訊

        Args:
            video_path: 影片檔案路徑

        Returns:
            Path: 提取的音訊檔案路徑
        """
        video_path = Path(video_path)
        audio_path = video_path.parent / f'{video_path.stem}.mp3'

        # 使用 FFmpeg 提取音訊
        cmd = [
            'ffmpeg',
            '-i', str(video_path),
            '-vn',  # 不包含影片
            '-acodec', 'libmp3lame',  # MP3 編碼
            '-ar', '16000',  # 16kHz 取樣率（Whisper 最佳化）
            '-ac', '1',  # 單聲道
            '-y',  # 覆蓋已存在的檔案
            str(audio_path)
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                check=True,
                text=True
            )
            return audio_path
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"音訊提取失敗: {e.stderr}")

    def organize_files(self, video_path, audio_path, srt_path, translated_srt_path=None):
        """
        整理所有檔案到以影片名稱命名的資料夾中

        Args:
            video_path: 原始影片路徑
            audio_path: 音訊檔案路徑
            srt_path: 字幕檔案路徑
            translated_srt_path: 翻譯後的字幕檔案路徑（可選）

        Returns:
            Path: 輸出資料夾路徑
        """
        video_path = Path(video_path)
        audio_path = Path(audio_path)
        srt_path = Path(srt_path)

        # 建立輸出資料夾（以影片名稱命名）
        output_dir = video_path.parent / video_path.stem
        output_dir.mkdir(exist_ok=True)

        print(f"   📁 建立資料夾: {output_dir.name}")

        # 移動檔案
        files_to_move = [
            (video_path, '影片'),
            (audio_path, '音訊'),
            (srt_path, '字幕')
        ]

        if translated_srt_path:
            files_to_move.append((Path(translated_srt_path), '翻譯字幕'))

        for file_path, file_type in files_to_move:
            if file_path.exists():
                dest = output_dir / file_path.name
                shutil.move(str(file_path), str(dest))
                print(f"   ✓ 已移動 {file_type}: {file_path.name}")

        return output_dir
