import streamlit as st
import pandas as pd
import plotly.express as px
# import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader
import os

import streamlit as st
import hashlib


# 简单的密码验证
def check_password():
    """返回`True`如果用户输入了正确的密码"""

    def password_entered():
        """检查输入的密码是否正确"""
        if st.session_state["password"] == st.secrets["password"]:
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # 不要存储密码
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        # 第一次运行，显示输入框
        st.text_input("请输入密码", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        # 密码错误，显示输入框+错误信息
        st.text_input("请输入密码", type="password", on_change=password_entered, key="password")
        st.error("😕 密码不正确")
        return False
    else:
        # 密码正确
        return True


if check_password():
    # 这里是你的主应用代码
    st.title("你的受保护应用")
    st.write("欢迎！你已经成功登录")
else:
    st.stop()  # 阻止显示其他内容

# 原有的应用代码
st.set_page_config(page_title="公司员工数据看板", page_icon="📊", layout="wide")


@st.cache_data
def load_demo_data():
    """加载演示用的合成数据"""
    data = {
        '员工ID': range(1, 101),
        '部门': ['技术部'] * 30 + ['销售部'] * 25 + ['市场部'] * 20 + ['人力资源'] * 15 + ['财务部'] * 10,
        '职位等级': ['初级'] * 40 + ['中级'] * 35 + ['高级'] * 20 + ['管理层'] * 5,
        '薪资': [5000 + i * 100 for i in range(100)],
        '入职年限': [i % 10 + 1 for i in range(100)],
        '绩效评分': [3.0 + (i % 30) / 10 for i in range(100)]
    }
    return pd.DataFrame(data)


def main():
    st.title("🏢 公司员工数据分析看板")
    st.markdown("> **安全访问** - 需要认证才能查看数据")

    df = load_demo_data()

    # 侧边栏筛选器
    st.sidebar.header("筛选选项")
    selected_departments = st.sidebar.multiselect("选择部门", options=df['部门'].unique(), default=df['部门'].unique())
    selected_levels = st.sidebar.multiselect("选择职位等级", options=df['职位等级'].unique(),
                                             default=df['职位等级'].unique())

    filtered_df = df[(df['部门'].isin(selected_departments)) & (df['职位等级'].isin(selected_levels))]

    # 显示指标
    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric("总员工数", len(filtered_df))
    with col2: st.metric("平均薪资", f"¥{filtered_df['薪资'].mean():.2f}")
    with col3: st.metric("平均绩效", f"{filtered_df['绩效评分'].mean():.2f}")
    with col4: st.metric("部门数量", filtered_df['部门'].nunique())

    # 数据展示
    tab1, tab2 = st.tabs(["📈 数据概览", "📊 可视化分析"])

    with tab1:
        st.dataframe(filtered_df.head(10))

    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            fig1 = px.bar(filtered_df.groupby('部门')['薪资'].mean().reset_index(),
                          x='部门', y='薪资', title="各部门平均薪资")
            st.plotly_chart(fig1, use_container_width=True)
        with col2:
            fig2 = px.histogram(filtered_df, x='薪资', title="薪资分布直方图")
            st.plotly_chart(fig2, use_container_width=True)


if __name__ == "__main__":
    main()