import re
import sys

def fix_mojibake(damaged_text):
    # 1. 試したい文字コードのリスト（よく使う3大文字コード）
    encodings = ['utf-8', 'shift_jis', 'euc-jp']
    
    print(f"\n--- 🔍 解読を開始します: 「{damaged_text}」 ---")
    
    # 2. すべてのパターンを総当たりでループ
    for try_encode in encodings:
        for try_decode in encodings:
            if try_encode == try_decode:
                continue  # 同じ文字コード同士の変換はスキップ
                
            try:
                # 入力された文字を一度バイトデータに戻し、別の文字コードで読み直す
                raw_bytes = damaged_text.encode(try_encode, errors='ignore')
                restored_text = raw_bytes.decode(try_decode, errors='ignore')
                
                # 3. 【あなたのアイデア！】ひらがなが2文字以上連続しているか自動判定
                if re.search(r'[ぁ-ん]{2,}', restored_text):
                    print(f"🎉【解読成功！】")
                    print(f"👉 原因: [{try_encode}] のデータを、誤って [{try_decode}] として読み込んでいました。")
                    print(f"✨ 復元結果: {restored_text}\n")
                    return restored_text  # ひらがなが見つかったので即時ブレイクして終了！
                    
            except Exception:
                continue
                
    print("⚠️ 残念ながら、ひらがなを検出できる組み合わせは見つかりませんでした。\n")
    return None

def main():
    print("=========================================")
    print("       文字化け自動解除ツール (ryopc)      ")
    print("=========================================")
    print("※終了するには Ctrl + C を押してください。\n")
    
    while True:
        try:
            # ユーザーからの入力を受け付ける
            user_input = input("文字化けしたテキストを入力してください ➡ ")
            
            # 空文字の入力はスキップ
            if not user_input.strip():
                continue
                
            # 文字化け解除関数を実行
            fix_mojibake(user_input)
            
        except (KeyboardInterrupt, EOFError):
            # Ctrl+C または Ctrl+D で安全にツールを終了する
            print("\n\nツールを終了します。お疲れ様でした！")
            sys.exit(0)

if __name__ == "__main__":
    main()
