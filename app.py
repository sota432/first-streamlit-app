import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# ページ設定
st.set_page_config(page_title="Flashcard Optimizer", layout="wide")
st.title('🧠 英単語・忘却曲線オプティマイザー')

# --- 【ここが数学科の腕の見せ所】ロジック部分 ---
# --- 塾の方針（仕様）に合わせたロジック ---
def calculate_next_review(current_interval, is_correct):
    """
    塾のルール：翌日(1) -> 3日後(3) -> 7日後(7)
    """
    # 1. 間違えた場合
    if not is_correct:
        return 1  # どんな段階でも、間違えたら「翌日」からやり直し
    
    # 2. 正解した場合（ステップアップ）
    if current_interval == 0:
        return 1  # 新規登録 -> 翌日
    elif current_interval == 1:
        return 3  # 翌日クリア -> 3日後
    elif current_interval == 3:
        return 7  # 3日後クリア -> 7日後
    elif current_interval == 7:
        return 999 # 7日後もクリアしたら「殿堂入り（完了）」とするマーク
    else:
        # イレギュラーな数字が入っていた場合の保険
        return 1
# --- アプリの記憶領域（Session State）の準備 ---
# これがないと、ボタンを押すたびにデータが消えてしまいます
if 'word_db' not in st.session_state:
    # 空っぽのデータフレームで初期化
    st.session_state.word_db = pd.DataFrame(
        columns=['単語', '意味', '前回日付', '次回間隔(日)', '次回日付']
    )

# --- 画面構成 ---

col1, col2 = st.columns([1, 2])

# 左側：単語の登録エリア
with col1:
    st.subheader("📝 単語の登録")
    new_word = st.text_input("英単語")
    new_meaning = st.text_input("意味（日本語）")
    
    if st.button("リストに追加"):
        if new_word and new_meaning:
            # 新しいデータを追加
            today = datetime.now().date()
            new_data = pd.DataFrame({
                '単語': [new_word],
                '意味': [new_meaning],
                '前回日付': [today],
                '次回間隔(日)': [0],  # 初期値
                '次回日付': [today]   # 今日からスタート
            })
            # データを結合して保存
            st.session_state.word_db = pd.concat(
                [st.session_state.word_db, new_data], ignore_index=True
            )
            st.success(f"「{new_word}」を追加しました！")
        else:
            st.error("単語と意味を入力してください")

# 右側：学習モード
with col2:
    st.subheader("📖 本日の復習リスト")
    
    if st.session_state.word_db.empty:
        st.info("まだ単語がありません。左側から登録してください。")
    else:
        # データ表示（デバッグ用：全体を見る）
        st.dataframe(st.session_state.word_db)

        # ここで「テスト」機能を実装
        st.write("---")
        st.subheader("🔥 テスト実行")
        
        # 簡易的にリストの最後の単語をテストに出す例
        target_idx = len(st.session_state.word_db) - 1
        target_row = st.session_state.word_db.iloc[target_idx]
        
        # もし間隔が999（殿堂入り）なら、お祝いメッセージを出す
        if target_row['次回間隔(日)'] == 999:
            st.balloons() # 風船を飛ばす演出
            st.success(f"🎉 おめでとうございます！「{target_row['単語']}」はマスターしました！")
            # 完了した単語はテストに出さないようにスキップする処理などが本来は必要ですが
            # 今はシンプルに「すごい！」と褒めておきます
        else:
            st.metric(label="この単語わかる？", value=target_row['単語'])
        
        c1, c2 = st.columns(2)
        with c1:
            if st.button("❌ わからなかった"):
                # ロジック関数を呼び出して再計算
                new_interval = calculate_next_review(target_row['次回間隔(日)'], False)
                # データを更新
                st.session_state.word_db.at[target_idx, '次回間隔(日)'] = new_interval
                st.session_state.word_db.at[target_idx, '次回日付'] = datetime.now().date() + timedelta(days=new_interval)
                st.warning(f"残念... 次回は {new_interval} 日後に復習です。")
                
        with c2:
            if st.button("⭕ わかった！"):
                # ロジック関数を呼び出して再計算
                new_interval = calculate_next_review(target_row['次回間隔(日)'], True)
                # データを更新
                st.session_state.word_db.at[target_idx, '次回間隔(日)'] = new_interval
                st.session_state.word_db.at[target_idx, '次回日付'] = datetime.now().date() + timedelta(days=new_interval)
                st.success(f"ナイス！ 次回は {new_interval} 日後に復習です。")