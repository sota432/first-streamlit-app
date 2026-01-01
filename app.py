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


def make_empty_wordbook():
    return pd.DataFrame(columns=['単語', '意味', '前回日付', '次回間隔(日)', '次回日付'])


# --- アプリの記憶領域（Session State）の準備 ---
# これがないと、ボタンを押すたびにデータが消えてしまいます
if 'wordbooks' not in st.session_state:
    st.session_state.wordbooks = {'デフォルト': make_empty_wordbook()}
if 'selected_book' not in st.session_state:
    st.session_state.selected_book = 'デフォルト'

# --- 画面構成 ---

col1, col2 = st.columns([1, 2])

# 左側：単語の登録エリア
with col1:
    st.subheader("📚 単語帳")
    new_book = st.text_input("新しい単語帳名", placeholder="例: 熟語, 重要英単語")
    if st.button("単語帳を作成"):
        if not new_book:
            st.error("単語帳名を入力してください")
        elif new_book in st.session_state.wordbooks:
            st.warning("同名の単語帳がすでにあります")
        else:
            st.session_state.wordbooks[new_book] = make_empty_wordbook()
            st.session_state.selected_book = new_book
            st.success(f"「{new_book}」を作成しました")

    book_options = list(st.session_state.wordbooks.keys())
    default_index = book_options.index(st.session_state.selected_book) if st.session_state.selected_book in book_options else 0
    selected_book = st.selectbox("操作する単語帳", options=book_options, index=default_index, key="selected_book")
    st.write(f"現在の単語帳: {selected_book}")

    st.subheader("📝 単語の登録")
    new_word = st.text_input("英単語")
    new_meaning = st.text_input("意味（日本語）")

    if st.button("リストに追加"):
        if new_word and new_meaning:
            today = datetime.now().date()
            new_data = pd.DataFrame({
                '単語': [new_word],
                '意味': [new_meaning],
                '前回日付': [today],
                '次回間隔(日)': [0],
                '次回日付': [today]
            })
            current_book = st.session_state.selected_book
            st.session_state.wordbooks[current_book] = pd.concat(
                [st.session_state.wordbooks[current_book], new_data], ignore_index=True
            )
            st.success(f"「{current_book}」に「{new_word}」を追加しました！")
        else:
            st.error("単語と意味を入力してください")

# 右側：学習モード
with col2:
    st.subheader("📖 本日の復習リスト")

    current_book = st.session_state.selected_book
    current_df = st.session_state.wordbooks[current_book]

    if current_df.empty:
        st.info("まだ単語がありません。左側から登録してください。")
    else:
        st.write(f"表示中の単語帳: {current_book}")
        st.dataframe(current_df)

        st.write("---")
        st.subheader("🔥 テスト実行")

        target_idx = len(current_df) - 1
        target_row = current_df.iloc[target_idx]

        if target_row['次回間隔(日)'] == 999:
            st.balloons()
            st.success(f"🎉 おめでとうございます！「{target_row['単語']}」はマスターしました！")
        else:
            st.metric(label="この単語わかる？", value=target_row['単語'])

        c1, c2 = st.columns(2)
        with c1:
            if st.button("❌ わからなかった"):
                new_interval = calculate_next_review(target_row['次回間隔(日)'], False)
                st.session_state.wordbooks[current_book].at[target_idx, '次回間隔(日)'] = new_interval
                st.session_state.wordbooks[current_book].at[target_idx, '次回日付'] = datetime.now().date() + timedelta(days=new_interval)
                st.warning(f"残念... 次回は {new_interval} 日後に復習です。")

        with c2:
            if st.button("⭕ わかった！"):
                new_interval = calculate_next_review(target_row['次回間隔(日)'], True)
                st.session_state.wordbooks[current_book].at[target_idx, '次回間隔(日)'] = new_interval
                st.session_state.wordbooks[current_book].at[target_idx, '次回日付'] = datetime.now().date() + timedelta(days=new_interval)
                st.success(f"ナイス！ 次回は {new_interval} 日後に復習です。")