"""
Gemini 翻譯模組
使用 Google Gemini 2.5-flash API 進行高品質翻譯
"""

import os
import time
import json
import math
from pathlib import Path
from google import genai
from tenacity import retry, stop_after_attempt, wait_exponential


class GeminiTranslator:
    """Gemini AI 翻譯器"""
    MODEL_NAME = "gemini-2.5-pro"

    def __init__(self, config):
        """
        初始化 Gemini 翻譯器

        Args:
            config: 設定物件
        """
        self.config = config
        self.client = None
        self._setup_client()

    def _setup_client(self):
        """設定 Gemini API 客戶端"""
        api_key = self.config.get_gemini_api_key()

        # 使用新版 google-genai SDK
        self.client = genai.Client(api_key=api_key)
        print("   ✓ Gemini API 已連接")

    def translate_srt(self, srt_path, source_lang, target_lang):
        """
        翻譯 SRT 字幕檔案

        Args:
            srt_path: SRT 字幕檔案路徑
            source_lang: 來源語言代碼
            target_lang: 目標語言代碼

        Returns:
            Path: 翻譯後的 SRT 檔案路徑
        """
        srt_path = Path(srt_path)
        if not srt_path.exists():
            raise FileNotFoundError(f"找不到字幕檔案: {srt_path}")

        with open(srt_path, 'r', encoding='utf-8') as f:
            content = f.read()

        segments = self._parse_srt(content)
        if not segments:
            return srt_path

        print(f"   📝 共 {len(segments)} 段字幕需要翻譯")
        translated_texts = self._batch_translate(segments, source_lang, target_lang)

        output_path = srt_path.parent / f"{srt_path.stem}_{target_lang}.srt"
        self._generate_translated_srt(segments, translated_texts, output_path)
        return output_path

    @retry(
        stop=stop_after_attempt(5),  # 增加重試次數
        wait=wait_exponential(multiplier=2, min=5, max=60)  # 指數退避：5-60秒
    )
    def _fallback_translate(self, texts, source_lang, target_lang):
        """
        批內翻譯：將多個段落合併為清單，要求模型回傳 JSON 陣列並解析。
        Tenacity 會在失敗時自動重試（指數退避）。
        """
        if not texts:
            return []

        items = "\n".join([f"{idx+1}. {t}" for idx, t in enumerate(texts)])
        prompt = f"""請將下列 {source_lang} 文字翻譯為 {target_lang}。
請嚴格以 JSON 陣列輸出結果，例如：["翻譯1","翻譯2",...]
不要額外文字或說明。

原文列表：
{items}
"""

        try:
            response = self.client.models.generate_content(
                model=self.MODEL_NAME,
                contents=prompt
            )
        except Exception as e:
            err_str = str(e)
            # 遇到伺服器超載或配額限制時
            if 'UNAVAILABLE' in err_str or '503' in err_str or 'overloaded' in err_str.lower():
                print("   ⚠️  伺服器超載，暫停 30 秒後重試...")
                time.sleep(30)
            elif 'RESOURCE_EXHAUSTED' in err_str or 'quota' in err_str.lower():
                print("   ⚠️  配額限制，暫停 60 秒後重試...")
                time.sleep(60)
            raise

        raw = response.text.strip()

        # 優先直接解析 JSON
        try:
            translations = json.loads(raw)
            if isinstance(translations, list) and len(translations) == len(texts):
                return [t.strip() for t in translations]
        except Exception:
            pass

        # 容錯：擷取第一個 JSON 陣列片段再解析
        try:
            start = raw.index('[')
            end = raw.rindex(']') + 1
            json_part = raw[start:end]
            translations = json.loads(json_part)
            if isinstance(translations, list) and len(translations) == len(texts):
                return [t.strip() for t in translations]
        except Exception:
            pass

        # 最後手段：以換行或編號解析回傳
        lines = [line.strip() for line in raw.splitlines() if line.strip()]
        if len(lines) == len(texts):
            return lines

        print("   ⚠️ 無法解析回應為期望數量，將使用原文作為回退。")
        return texts

    def _batch_translate(self, segments, source_lang, target_lang):
        """
        批次翻譯：在伺服器超載時自動降低批次大小並增加延遲。
        """
        texts = [seg['text'] for seg in segments]
        total = len(texts)
        if total == 0:
            return []

        # 降低初始批次大小（從 200 改為 50），在遇到超載時更穩定
        batch_size = 50
        batch_delay = 2  # 批次間等待 2 秒

        if total <= batch_size:
            return self._fallback_translate(texts, source_lang, target_lang)

        translated_texts = []
        total_batches = math.ceil(total / batch_size)
        print(f"   📦 將分批翻譯 {total} 段字幕（每批 {batch_size} 段，共 {total_batches} 批）...")

        for i in range(0, total, batch_size):
            batch = texts[i:i + batch_size]
            batch_num = i // batch_size + 1
            print(f"   🔄 處理第 {batch_num}/{total_batches} 批...")

            try:
                batch_translated = self._fallback_translate(batch, source_lang, target_lang)
                translated_texts.extend(batch_translated)
            except Exception as e:
                print(f"   ⚠️ 第 {batch_num} 批翻譯失敗: {e}，將保留原文作為回退。")
                translated_texts.extend(batch)

            # 批次間增加等待時間
            if i + batch_size < total:
                print(f"   ⏸️  等待 {batch_delay} 秒後繼續下一批...")
                time.sleep(batch_delay)

        return translated_texts

    def _generate_translated_srt(self, segments, translated_texts, output_path):
        """
        生成 SRT 檔案（segments 與 translated_texts 長度應相符）
        """
        lines = []
        for idx, seg in enumerate(segments, 1):
            text = translated_texts[idx-1] if idx-1 < len(translated_texts) else seg['text']
            lines.append(str(seg.get('index', idx)))
            lines.append(seg.get('timestamp', f"{seg.get('start','00:00:00,000')} --> {seg.get('end','00:00:00,000')}"))
            lines.append(text)
            lines.append("")  # 空行分隔

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines))

    def _parse_srt(self, content):
        """
        解析 SRT 內容為段落列表（每段為 dict）
        """
        segments = []
        if not content:
            return segments

        normalized = content.replace('\r\n', '\n').replace('\r', '\n')
        parts = [p.strip() for p in normalized.split('\n\n') if p.strip()]

        for part in parts:
            lines = [l for l in part.split('\n') if l.strip() != '']
            if len(lines) < 2:
                continue

            idx_line = lines[0].strip()
            timestamp_line = lines[1].strip()
            text_lines = lines[2:] if len(lines) > 2 else []

            try:
                index = int(idx_line)
            except Exception:
                index = idx_line

            start = end = None
            if ' --> ' in timestamp_line:
                pts = timestamp_line.split(' --> ')
                start = pts[0].strip()
                end = pts[1].strip() if len(pts) > 1 else None

            text = '\n'.join(text_lines).strip()
            segments.append({
                'index': index,
                'timestamp': timestamp_line,
                'start': start,
                'end': end,
                'text': text
            })

        return segments

    def refine_srt(self, srt_path, language):
        """
        校正 SRT 字幕品質（同語言校正）

        Args:
            srt_path: SRT 字幕檔案路徑
            language: 語言代碼

        Returns:
            Path: 校正後的 SRT 檔案路徑
        """
        srt_path = Path(srt_path)
        if not srt_path.exists():
            raise FileNotFoundError(f"找不到字幕檔案: {srt_path}")

        with open(srt_path, 'r', encoding='utf-8') as f:
            content = f.read()

        segments = self._parse_srt(content)
        if not segments:
            return srt_path

        print(f"   📝 共 {len(segments)} 段字幕需要校正")
        refined_texts = self._refine_texts(segments, language)

        output_path = srt_path.parent / f"{srt_path.stem}_refined.srt"
        self._generate_translated_srt(segments, refined_texts, output_path)
        return output_path

    def _refine_texts(self, segments, language):
        """
        校正文字品質

        Args:
            segments: 字幕段落列表
            language: 語言代碼

        Returns:
            list: 校正後的文字列表
        """
        texts = [seg['text'] for seg in segments]
        refined = []
        for idx, t in enumerate(texts, 1):
            if not t.strip():
                refined.append(t)
                continue

            prompt = f"""請校正下列 {language} 文字（只回傳校正後文字）：
原文：{t}
"""
            try:
                resp = self.client.models.generate_content(model=self.MODEL_NAME, contents=prompt)
                refined_text = resp.text.strip()
                refined.append(refined_text)
                time.sleep(0.05)  # 小等待以避免瞬間突發流量
            except Exception as e:
                print(f"   ⚠️ 校正第 {idx} 段失敗: {e}，保留原文。")
                refined.append(t)
                time.sleep(0.2)
        return refined
