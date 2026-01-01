import streamlit as st
import pandas as pd
import datetime

st.title('合唱サークル新歓ダッシュボード')

# 1. ユーザーからの入力を受け取るエリア
initial_strength=st.slider('現在の団員数')

# 2. ボタンが押されたら処理を開始する
if st.button('確認'):
    if initial_strength<35:
        nokori=35-initial_strength
        st.success(f'現在の団員数は {initial_strength} 人です。新歓目標の35人まで、あと {nokori} 人必要です！')
    elif initial_strength>=35:
        st.success(f'現在の団員数は {initial_strength} 人です。新歓目標を達成しています！おめでとうございます！')
        