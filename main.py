import re

def fix_mojibake(damaged_text):
    # 1. 試したい文字コードのリスト（エンコード ⇄ デコード の組み合わせ）
    encodings = ['utf-8', 'shift_jis', 'euc-jp']
    
    print(f"--- 解読開始: 「{damaged_text}」 ---\n")
    
    # 2. 考えられるすべてのパターンを総当たりでループ（何十個でも増やせます）
    for try_encode in encodings:
        for try_decode in encodings:
            if try_encode == try_decode:
                continue  # 同じ文字コード同士の変換は意味がないのでスキップ
                
            try:
                # 一度間違った文字コードとしてバイナリ（生データ）に戻し、別の文字コードで読み直す
                # errors='ignore' で、変換できない不正なデータ（?になる部分）を無視して進める
                raw_bytes = damaged_text.encode(try_encode, errors='ignore')
                restored_text = raw_bytes.decode(try_decode, errors='ignore')
                
                # 3. 【あなたのアイデア！】ひらがなが含まれているか判定
                # [ぁ-ん] は「ぁ」から「ん」までのひらがな。{2,} で「2文字以上連続」を意味します
                if re.search(r'[ぁ-ん]{2,}', restored_text):
                    print(f"🎉【解読成功！】")
                    print(f"パターン: [{try_encode}] から [{try_decode}] へ間違って読まれていたケース")
                    print(f"元に戻した文字: {restored_text}\n")
                    return restored_text # ひらがなが見つかったのでここで処理を終了！
                    
                else:
                    # ひらがなが見つからなかった場合は、途中の失敗結果として記録（デバッグ用）
                    print(f"❌ 失敗... [{try_encode} -> {try_decode}]: {restored_text}")
                    
            except Exception:
                # 変換エラーが起きた場合は、そのまま次のパターンへ
                continue
                
    print("\n⚠️ 残念ながら、ひらがなが含まれる組み合わせは見つかりませんでした。")
    return None

# ==========================================
# テスト実行（先ほど話に出た2つの有名な文字化けで実験）
# ==========================================

print("=== テスト1: UTF-8 ➡ Shift_JIS でよくある文字化け ===")
test_text_1 = "縺薙ｓ縺ｫ縺｡縺ｯ"  # 「こんにちは」
fix_mojibake(test_text_1)

print("=== テスト2: EUC-JP ➡ UTF-8 でよくある文字化け ===")
test_text_2 = "ˤ"  # 「こんにちは」のEUC-JP化け（?や特殊文字の混ざり）
fix_mojibake(test_text_2)
