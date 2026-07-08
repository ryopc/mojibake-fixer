import re
import sys
from collections import Counter

def detect_language_markers(text):
    """
    テキストに含まれる言語マーカーを検出し、スコアリング
    Returns: dict { 'language_code': confidence_score }
    """
    markers = {
        'ja_hiragana': (r'[ぁ-ん]', 2.0),      # ひらがな（最重要）
        'ja_katakana': (r'[ァ-ヴー]', 1.8),    # カタカナ
        'ja_kanji': (r'[\u4E00-\u9FFF]', 1.5), # 漢字（CJK統一)
        'zh_simplified': (r'[\u4E00-\u9FFF]', 1.3),  # 簡体字中文
        'zh_traditional': (r'[\u3400-\u4DBF\uF900-\uFAFF]', 1.4),  # 繁体字・康煕部首
        'ko_hangul': (r'[가-힣]', 2.0),        # ハングル
        'ru_cyrillic': (r'[а-яА-ЯёЁ]', 2.0),  # キリル文字（ロシア語）
        'el_greek': (r'[α-ωΑ-Ω]', 1.8),       # ギリシャ文字
        'ar_arabic': (r'[\u0600-\u06FF]', 1.7), # アラビア文字
        'he_hebrew': (r'[\u0590-\u05FF]', 1.7), # ヘブライ文字
        'th_thai': (r'[\u0E00-\u0E7F]', 1.8),  # タイ文字
        'hi_devanagari': (r'[\u0900-\u097F]', 1.7), # デーヴァナーガリー（ヒンディー）
    }
    
    scores = {}
    for lang_code, (pattern, weight) in markers.items():
        matches = re.findall(pattern, text)
        if matches:
            scores[lang_code] = len(matches) * weight
    
    return scores

def analyze_text_quality(text):
    """
    復元テキストの「自然さ」をスコアリング
    - 言語マーカーの密度
    - 連続する制御文字・非表示文字の割合
    - （日本語の場合）適切な漢字・ひらがな・カタカナの混合比
    """
    if not text:
        return 0.0
    
    # 言語マーカースコア
    lang_scores = detect_language_markers(text)
    lang_score = sum(lang_scores.values()) if lang_scores else 0.0
    
    # 制御文字・非表示文字の割合をペナルティ
    control_chars = len(re.findall(r'[\x00-\x1F\x7F-\x9F]', text))
    control_penalty = (control_chars / len(text)) * 100 if len(text) > 0 else 0.0
    
    # 最終スコア
    quality_score = lang_score - (control_penalty * 5)
    return max(0.0, quality_score)

def main():
    print("=" * 60)
    print("   🌍 多言語対応 文字化け自動解除ツール (ryopc edition)")
    print("=" * 60)
    print("対応言語: 日本語（ひらがな・カタカナ・漢字）")
    print("         中文（簡体字・繁体字）")
    print("         ハングル（韓国語）")
    print("         キリル文字（ロシア語など）")
    print("         ギリシャ語・アラビア語・タイ語・ヒンディー語 他")
    print("※終了するには Ctrl + C を押してください。\n")
    
    while True:
        try:
            user_input = input("文字化けしたテキストを入力してください ➡ ")
            
            if not user_input.strip():
                continue
            
            print(f"\n--- 🔍 解読を開始します: 「{user_input}」 ---\n")
            
            # 文字コードの組み合わせリスト
            encodings = ['utf-8', 'shift_jis', 'euc-jp', 'iso-2022-jp', 'cp932']
            
            # 候補を格納（スコア順）
            candidates = []
            
            # 全組み合わせをテスト
            for try_encode in encodings:
                for try_decode in encodings:
                    if try_encode == try_decode:
                        continue
                    
                    try:
                        # エンコード → デコード
                        raw_bytes = user_input.encode(try_encode, errors='ignore')
                        restored_text = raw_bytes.decode(try_decode, errors='ignore')
                        
                        # 品質スコアリング
                        quality = analyze_text_quality(restored_text)
                        
                        if quality > 0:
                            candidates.append({
                                'text': restored_text,
                                'score': quality,
                                'encode': try_encode,
                                'decode': try_decode,
                                'lang_markers': detect_language_markers(restored_text)
                            })
                    except Exception:
                        continue
            
            # スコア順でソート
            candidates.sort(key=lambda x: x['score'], reverse=True)
            
            if candidates:
                print("🎉【解読成功！候補を複数検出しました】\n")
                
                for idx, candidate in enumerate(candidates[:5], 1):
                    print(f"【候補 {idx}】スコア: {candidate['score']:.2f}")
                    print(f"  原因: [{candidate['encode']}] → [{candidate['decode']}]")
                    
                    # 検出した言語マーカーを表示
                    if candidate['lang_markers']:
                        lang_list = ', '.join(candidate['lang_markers'].keys())
                        print(f"  言語判定: {lang_list}")
                    
                    print(f"  復元結果: {candidate['text'][:100]}")
                    if len(candidate['text']) > 100:
                        print(f"            ...（省略、全文字数: {len(candidate['text'])}）")
                    print()
                
                # 最高スコア候補を推奨
                best = candidates[0]
                print(f"✨【推奨】最も確信度の高い復元結果:")
                print(f"  {best['text']}\n")
                
            else:
                print("⚠️ 残念ながら、言語マーカーを検出できる組み合わせは見つかりませんでした。")
                print("   以下をご確認ください:")
                print("   - 入力テキストが本当に文字化けしているか")
                print("   - サポート対象外の言語・文字コード")
                print("   - データ破損が激しい場合\n")
        
        except (KeyboardInterrupt, EOFError):
            print("\n\nツールを終了します。お疲れ様でした！")
            sys.exit(0)

if __name__ == "__main__":
    main()