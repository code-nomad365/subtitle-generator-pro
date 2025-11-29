#!/usr/bin/env python3
"""
字幕生成器 Pro - 無字幕影片生成字幕專案
支援 Whisper 轉錄 + Gemini 翻譯
"""

import os
import sys
from pathlib import Path
import shutil  # 新增

# 導入自定義模組
from src.whisper_transcriber import WhisperTranscriber
from src.gemini_transcriber import GeminiTranscriber # 新增
from src.translator import GeminiTranslator
from src.file_manager import FileManager
from src.config import Config


def print_banner():
    """顯示程式標題"""
    print("\n" + "="*60)
    print("  字幕生成器 Pro - Subtitle Generator Pro")
    print("  Powered by Whisper + Gemini AI")
    print("="*60 + "\n")


def ask_transcriber_choice():
    """詢問使用者選擇哪種轉錄引擎"""
    print("🎙️  請選擇語音轉錄引擎：")
    print("  [1] Whisper (免費，本地運行，高品質，推薦)")
    print("  [2] Gemini API (付費，雲端運行，高品質，可能產生費用)")

    while True:
        choice = input("\n請選擇 [1/2]: ").strip()
        if choice == '1':
            return 'whisper'
        elif choice == '2':
            print("   ⚠️  您已選擇 Gemini API 進行轉錄，這將會產生費用。")
            return 'gemini'
        print("❌ 無效的選擇，請輸入 1 或 2。")


def ask_language_selection():
    """詢問使用者來源與目標語言"""
    languages = {
        '1': ('zh', '中文'),
        '2': ('en', '英文'),
        '3': ('ja', '日文'),
        '4': ('ko', '韓文'),
        '5': ('es', '西班牙文'),
        '6': ('fr', '法文'),
    }

    print("請選擇影片的原始語言：")
    for key, (code, name) in languages.items():
        print(f"  [{key}] {name} ({code})")

    while True:
        source_choice = input("\n請輸入原始語言編號 [1-6]: ").strip()
        if source_choice in languages:
            source_lang, source_lang_name = languages[source_choice]
            print(f"✓ 原始語言: {source_lang_name}")
            break
        print("❌ 無效的選擇，請重新輸入。")

    print("\n您需要翻譯或校正字幕嗎？")
    print("  [0] 不需要，只生成原始語言字幕")
    print("  [1] 需要，請選擇目標語言（或校正原始語言）")

    while True:
        translate_choice = input("\n請選擇 [0/1]: ").strip()
        if translate_choice == '0':
            return source_lang, None
        if translate_choice == '1':
            break
        print("❌ 無效的選擇，請輸入 0 或 1。")

    print("\n請選擇要翻譯或校正的目標語言：")
    for key, (code, name) in languages.items():
        print(f"  [{key}] {name} ({code})")

    while True:
        target_choice = input("\n請輸入目標語言編號 [1-6]: ").strip()
        if target_choice in languages:
            target_lang, target_lang_name = languages[target_choice]
            if target_lang == source_lang:
                print(f"✓ 將對 {target_lang_name} 字幕進行品質校正（來源與目標相同）")
            else:
                print(f"✓ 目標語言: {target_lang_name}")
            return source_lang, target_lang
        print("❌ 無效的選擇，請重新輸入。")


def _find_srt_for_video(video_path: Path, preferred_lang: str | None = None) -> Path | None:
    """
    嘗試尋找影片對應的 SRT 檔案，優先使用 {stem}_{preferred_lang}.srt，
    若無則尋找 {stem}.srt 或任何以 {stem} 開頭的 .srt 檔案。
    """
    parent = video_path.parent
    stem = video_path.stem

    candidates = []
    if preferred_lang:
        candidates.append(parent / f"{stem}_{preferred_lang}.srt")
    candidates.append(parent / f"{stem}.srt")

    # 加入任何以 stem 開頭的 srt（例如 _en / _zh / _refined 等）
    candidates.extend(sorted(parent.glob(f"{stem}*.srt")))

    for p in candidates:
        if isinstance(p, Path) and p.exists():
            return p
    return None


def main():
    """主程式入口"""

    # 顯示標題
    print_banner()

    # 檢查參數
    if len(sys.argv) < 2:
        print("❌ 請提供影片檔案路徑")
        print("用法: python main.py <影片檔案路徑>")
        sys.exit(1)

    video_path = Path(sys.argv[1])

    # 檢查影片檔案是否存在
    if not video_path.exists():
        print(f"❌ 影片檔案不存在: {video_path}")
        sys.exit(1)

    print(f"📹 影片檔案: {video_path.name}")
    file_size_mb = video_path.stat().st_size / (1024 * 1024)
    print(f"📦 檔案大小: {file_size_mb:.1f} MB\n")

    # 詢問轉錄引擎選擇
    transcriber_choice = ask_transcriber_choice()

    # 詢問語言選項
    source_lang, target_lang = ask_language_selection()

    # 初始化設定，供後續建立 Translator/Transcriber 使用
    config = Config()   # <- 確保在 try 之前初始化

    print("\n" + "─"*60)
    print("開始處理...")
    print("─"*60 + "\n")

    try:
        # 步驟 1/4: 檢查 MP3 檔案是否已存在
        print("🎵 步驟 1/4: 檢查音訊檔案...")
        audio_path = video_path.parent / f"{video_path.stem}.mp3"

        if audio_path.exists():
            print(f"   ✓ 音訊檔案已存在: {audio_path.name}")
            # 先嘗試找已有的 SRT（優先找 source_lang）
            srt_path = _find_srt_for_video(video_path, preferred_lang=source_lang)
            if srt_path:
                print(f"   ✓ 找到現有字幕檔案: {srt_path.name}")
            else:
                # 若有 MP3 但找不到字幕，進行轉錄（步驟 2/4）
                print("\n🎙️  步驟 2/4: 語音轉錄...\n")
                _perform_transcription(transcriber_choice, audio_path, video_path, source_lang)
                # 轉錄完後再次尋找字幕檔
                srt_path = _find_srt_for_video(video_path, preferred_lang=source_lang)
                if not srt_path:
                    # fallback 使用預期檔名
                    srt_path = video_path.parent / f"{video_path.stem}_{source_lang}.srt"
        else:
            # 沒有 MP3，需要提取音訊（步驟 1-2/4）
            print(f"   📋 準備提取音訊...")
            
            # 步驟 2/4: 提取音訊
            print("\n🎵 步驟 2/4: 提取音訊...\n")
            file_manager = FileManager()
            audio_path = file_manager.extract_audio(video_path)
            print(f"✓ 音訊已提取: {audio_path.name}\n")

            # 步驟 3/4: 語音轉錄
            print("🎙️  步驟 3/4: 語音轉錄...\n")
            _perform_transcription(transcriber_choice, audio_path, video_path, source_lang)
            # 轉錄完成後尋找 srt
            srt_path = _find_srt_for_video(video_path, preferred_lang=source_lang)
            if not srt_path:
                srt_path = video_path.parent / f"{video_path.stem}_{source_lang}.srt"

        # 在進行翻譯或校正之前再次確認 srt 存在
        if not srt_path or not Path(srt_path).exists():
            print(f"\n❌ 找不到字幕檔案，已嘗試位置: {video_path.parent}")
            print("請確認是否已成功轉錄字幕，或手動將字幕檔放在影片相同資料夾並以影片檔名開頭。")
            sys.exit(1)

        # 步驟 4/4: 翻譯字幕（如果需要）
        if target_lang and target_lang != source_lang:
            print("🌐 步驟 4/4: 翻譯字幕...\n")
            translator = GeminiTranslator(config)
            translated_srt_path = translator.translate_srt(srt_path, source_lang=source_lang, target_lang=target_lang)
            print(f"✓ 翻譯後字幕: {translated_srt_path.name}\n")
        elif target_lang == source_lang:
            # 校正模式
            print("🔍 步驟 4/4: 字幕品質校正...\n")
            translator = GeminiTranslator(config)
            refined_srt_path = translator.refine_srt(srt_path, source_lang)
            print(f"✓ 校正後字幕: {refined_srt_path.name}\n")
        else:
            print(f"✓ 字幕已生成: {srt_path.name}\n")

        print("="*60)
        print("✅ 所有處理完成！")
        print("="*60)

        # ---------- 新增：將所有相關檔案移到以影片檔名命名的資料夾 ----------
        try:
            output_dir = video_path.parent / video_path.stem
            output_dir.mkdir(exist_ok=True)

            to_move = []

            # 原始影片
            to_move.append(video_path)

            # 音訊檔（若存在）
            if 'audio_path' in locals() and audio_path and Path(audio_path).exists():
                to_move.append(Path(audio_path))

            # 原始或轉錄產出的 srt
            if 'srt_path' in locals() and srt_path and Path(srt_path).exists():
                to_move.append(Path(srt_path))

            # 翻譯後或校正後的 srt（若有）
            if 'translated_srt_path' in locals() and translated_srt_path and Path(translated_srt_path).exists():
                to_move.append(Path(translated_srt_path))
            if 'refined_srt_path' in locals() and refined_srt_path and Path(refined_srt_path).exists():
                to_move.append(Path(refined_srt_path))

            for p in to_move:
                try:
                    dest = output_dir / p.name
                    # 若檔案已在目的地則跳過
                    if p.resolve() == dest.resolve():
                        continue
                    shutil.move(str(p), str(dest))
                except Exception:
                    # 若移動失敗就跳過，避免中斷整個流程
                    continue

            print(f"✓ 已將相關檔案移動到資料夾: {output_dir}")
        except Exception:
            pass
        # --------------------------------------------------------------------

    except KeyboardInterrupt:
        print("\n\n⚠️  使用者中斷處理")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 錯誤: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def _perform_transcription(transcriber_choice, audio_path, video_path, source_lang):
    """
    執行轉錄操作

    Args:
        transcriber_choice: 轉錄引擎選擇 ('whisper' 或 'gemini')
        audio_path: 音訊檔案路徑
        video_path: 影片檔案路徑
        source_lang: 來源語言
    """
    config = Config()

    if transcriber_choice == 'whisper':
        print("   💡 提示：這可能需要幾分鐘時間，請耐心等待...\n")
        transcriber = WhisperTranscriber(config)
        srt_path = transcriber.transcribe(audio_path, video_path.stem, language=source_lang)
        print(f"✓ 字幕已生成: {srt_path.name}\n")
    else:  # gemini
        print("   💡 提示：這可能需要幾分鐘時間，請耐心等待...\n")
        transcriber = GeminiTranscriber(config)
        srt_path = transcriber.transcribe(audio_path, video_path.stem, language=source_lang)
        print(f"✓ 字幕已生成: {srt_path.name}\n")


if __name__ == '__main__':
    import sys
    main()
