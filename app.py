import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ----------------------------
# 页面配置
# ----------------------------
st.set_page_config(
    page_title="公司员工数据看板",
    page_icon="📊",
    layout="wide"
)


# ----------------------------
# 安全注意事项：从环境变量/Secrets获取敏感信息
# 本地开发：在 .streamlit/secrets.toml 中设置
# 云端部署：在 Streamlit Cloud 的 Secrets 页面设置
# ----------------------------
# 例如，数据库密码应该这样获取，而不是硬编码
# DB_PASSWORD = st.secrets["DB_PASSWORD"]

# ----------------------------
# 函数定义：加载演示数据（非敏感数据）
# ----------------------------
@st.cache_data
def load_demo_data():
    """加载演示用的合成数据，不包含真实个人信息"""
    # 创建合成数据
    data = {
        '员工ID': range(1, 101),
        '部门': ['技术部'] * 30 + ['销售部'] * 25 + ['市场部'] * 20 + ['人力资源'] * 15 + ['财务部'] * 10,
        '职位等级': ['初级'] * 40 + ['中级'] * 35 + ['高级'] * 20 + ['管理层'] * 5,
        '薪资': [5000 + i * 100 for i in range(100)],
        '入职年限': [i % 10 + 1 for i in range(100)],
        '绩效评分': [3.0 + (i % 30) / 10 for i in range(100)]
    }
    df = pd.DataFrame(data)
    return df


# ----------------------------
# 主应用逻辑
# ----------------------------
def main():
    st.title("🏢 公司员工数据分析看板")
    st.markdown("> 这是一个**演示应用**，使用合成的非敏感数据")

    # 加载数据
    df = load_demo_data()

    # 侧边栏 - 筛选器
    st.sidebar.header("筛选选项")

    selected_departments = st.sidebar.multiselect(
        "选择部门",
        options=df['部门'].unique(),
        default=df['部门'].unique()
    )

    selected_levels = st.sidebar.multiselect(
        "选择职位等级",
        options=df['职位等级'].unique(),
        default=df['职位等级'].unique()
    )

    # 应用筛选
    filtered_df = df[
        (df['部门'].isin(selected_departments)) &
        (df['职位等级'].isin(selected_levels))
        ]

    # 显示关键指标
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("总员工数", len(filtered_df))
    with col2:
        st.metric("平均薪资", f"¥{filtered_df['薪资'].mean():.2f}")
    with col3:
        st.metric("平均绩效", f"{filtered_df['绩效评分'].mean():.2f}")
    with col4:
        st.metric("部门数量", filtered_df['部门'].nunique())

    # 选项卡布局
    tab1, tab2, tab3 = st.tabs(["📈 数据概览", "📊 可视化分析", "⚙️ 关于"])

    with tab1:
        st.subheader("筛选后的数据")
        # 安全实践：默认只显示前10行，避免意外暴露大量数据
        st.dataframe(filtered_df.head(10))

        # 提供数据下载（演示用途）
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="下载筛选数据 (CSV)",
            data=csv,
            file_name="filtered_employee_data.csv",
            mime="text/csv"
        )

    with tab2:
        st.subheader("薪资分布分析")

        col1, col2 = st.columns(2)

        with col1:
            # 部门平均薪资
            dept_salary = filtered_df.groupby('部门')['薪资'].mean().reset_index()
            fig1 = px.bar(dept_salary, x='部门', y='薪资',
                          title="各部门平均薪资")
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            # 薪资分布直方图
            fig2 = px.histogram(filtered_df, x='薪资',
                                title="薪资分布直方图")
            st.plotly_chart(fig2, use_container_width=True)

        # 绩效 vs 薪资散点图
        fig3 = px.scatter(filtered_df, x='绩效评分', y='薪资', color='部门',
                          title="绩效评分与薪资关系")
        st.plotly_chart(fig3, use_container_width=True)

    with tab3:
        st.subheader("关于此应用")
        st.markdown("""
        ### 安全特性说明
        - ✅ 使用**合成数据**，无真实员工信息
        - ✅ 敏感配置通过 **Secrets Management** 管理
        - ✅ 数据展示经过筛选和聚合
        - ✅ 默认只显示有限行数数据
        - ✅ 使用 HTTPS 加密传输

        ### 部署说明
        这是一个演示应用，展示了如何安全地构建和部署 Streamlit 应用。
        """)


if __name__ == "__main__":
    main()