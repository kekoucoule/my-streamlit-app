import streamlit as st
from streamlit_echarts import st_pyecharts
from pyecharts.charts import Geo
from pyecharts.datasets import register_url
from pyecharts import options as opts
from pyecharts.globals import ChartType
from pyecharts.commons.utils import JsCode
import random
from pyecharts.charts import Line
from pyecharts.charts import Bar, Timeline
from pyecharts.charts import Pie
import pandas as pd
import altair as alt
from urllib.error import URLError
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import datetime as dt 
from dateutil.relativedelta import relativedelta
from datetime import datetime, timedelta
from pandas.tseries.offsets import Week
import pydeck as pdk
import dask
import dask.dataframe as dd



plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
# SimHei 中文黑体 Kaiti 楷体 LiSu 隶书 FangSong 仿宋 YouYuan 幼圆 STSong 华文宋体

st.set_page_config(page_title="浙江赤道", page_icon="📊")

st.markdown("#2024华东大区累计业务量:")
st.sidebar.header("浙江赤道数据展示")
# 分隔符
st.markdown("""---""")



@st.cache_data
def set_branch_company(row):
    if row['所属公司'] == "杭州鼎宸国际物流有限公司":
        return "杭州"
    elif row['所属公司'] == "杭州赤道国际物流有限公司":
        return "杭州"
    elif row['所属公司'] == "宁波赤道华航供应链有限公司":
        return "宁波"
    elif row['所属公司'] == "浙江赤道华航供应链有限公司":
        return "宁波"
    elif row['所属公司'] == "苏州赤道国际物流有限公司":
        return "苏州"
    elif row['所属公司'] == "义乌市易盛供应链管理有限公司":
        return "易盛"
    elif row['所属公司'] == "浙江赤道供应链有限公司":
        return "义乌"
    elif row['所属公司'] == "浙江智卖数字科技有限公司":
        return "智卖"
    elif row['所属公司'] == "湖南赤道国际货运代理有限公司":
        return "湖南"
    else:
        return row['所属公司']


@st.cache_data
def get_chidao_data():
    # D:\Code-test\客户数据——总\Customer churn dataset\csv_output
    csv_path = 'D:/Code-test/客户数据——总/Customer churn dataset/csv_output/csv_data-0223.csv'
    id_table1 = dd.read_csv(csv_path)
    id_table = id_table1.compute()
    # 使用apply函数来应用函数并创建新列
    id_table['分公司'] = id_table.apply(set_branch_company, axis=1)
    return id_table
@st.cache_data
def get_chidao_huamingce_data():
    # 读取花名册信息
    roster_data = pd.read_excel("D:/Code-test/客户数据——总/花名册-0220.xlsx", skiprows=0)

    return roster_data


@st.cache_data
def get_clear_table_data(roster_data, id_table):
    # 使用merge函数将两个数据框连接在一起，只连接"业务员姓名"和"所属部门"两列
    id_table = id_table.merge(roster_data[['业务员', '所属部门']], on='业务员', how='left')

    # 使用fillna函数将缺失值填充为"离职销售"
    id_table['所属部门'] = id_table['所属部门'].fillna("离职销售")
    # 特征工程，数据清洗
    # 删除字段中的空格
    id_table['渠道信息'] = id_table['渠道信息'].str.replace(' ', '')
    id_table['仓库代码'] = id_table['仓库代码'].str.replace(' ', '')

    # 将中文括号替换为英文括号
    id_table['渠道信息'] = id_table['渠道信息'].str.replace('（', '(').str.replace('）', ')')

    # 修改船期的字符类型
    id_table['开航日'] = id_table['开航日'].replace("0000-00-00", pd.NaT)
    id_table['预计船期'] = id_table['预计船期'].replace("0000-00-00", pd.NaT)

    id_table['开航日'] = pd.to_datetime(id_table['开航日'], format='%Y-%m-%d', errors='coerce')
    id_table['预计船期'] = pd.to_datetime(id_table['预计船期'], format='%Y-%m-%d', errors='coerce')

    id_table = id_table.rename(columns={'开航日': '船期', '预计船期': '预定船期', '客户': '客户名称'})

    id_table = id_table[id_table['客户名称'] != '测试测测试']

    id_table = id_table.rename(columns={'计费体积': '计费方'})
    clear_table = id_table[
        ['客户名称', '所属公司', '渠道信息', '仓库代码', '件数', '毛重', '体积', '船期', '业务员', '计费重', '计费方',
         '预定船期', '分公司', '所属部门']]

    # 新增船期_month列 统计船期的月份
    clear_table['船期_month'] = clear_table['船期'].values.astype('datetime64[M]')
    # 提取日期部分
    clear_table['船期_month'] = clear_table['船期_month'].dt.date
    # 新增船期_week列 统计船期的周
    # 将日期时间舍入到每周的周一
    clear_table['船期_week'] = clear_table['船期'] - Week(weekday=0)
    # # 新增船期_week列 统计船期的周
    # clear_table['船期_week'] = clear_table['船期_week'].dt.date
    clear_table['船期_周几'] = clear_table['船期'].dt.isocalendar().day
    # 使用between方法选择日期范围
    clear_table = clear_table[clear_table['船期'].between('2024-03-01', '2024-3-31')]
    clear_table = clear_table.sort_values(by='船期')


    return clear_table,id_table,roster_data

@st.cache_data
def get_address_data():
    address_table = pd.read_excel("D:/Code-test/客户数据——总/Customer churn dataset/address_US.xlsx")
    return address_table

# 调用读取数据的函数
id_table = get_chidao_data()
roster_data = get_chidao_huamingce_data()
address_table = get_address_data()
# 进行数据清洗和合并
clear_table,id_table,roster_data = get_clear_table_data(roster_data, id_table)

# 自定义函数，选择每个分组中非数值型列的最后一个值
def last_non_numeric(x):
    if x.dtype.kind not in 'biufc':
        return x.iloc[-1]
    else:
        return x.iloc[0]  # 对于数值型列，这里选择第一个值，你也可以根据需求调整

# 按照 '客户名称' 进行分组，并使用自定义函数来聚合非数值型列
customer_table = clear_table.groupby('客户名称').agg({
    '计费重': 'sum',
    '计费方': 'sum',
    '件数': 'sum',
    '业务员': last_non_numeric,  # 在这里使用自定义函数
    '所属部门': last_non_numeric,
    '分公司': last_non_numeric
}).reset_index()

customer_table["单量"] = id_table['客户名称'].value_counts()[customer_table["客户名称"]].values
# 计算抛货、重货
customer_table['货重比'] = customer_table['计费重'] / customer_table['计费方']
# 求客户的下单时间  最近一次 第一次下单时间
# 求最近一次下单时间
last_table= clear_table.groupby("客户名称").agg({'船期':'max'})
# 重命名
last_table.rename(columns={'船期':'最近一次下单时间'},inplace=True)
# left_table.head()
# 数据合并 以客户名称进行合并
customer_table = pd.merge(customer_table,last_table,on="客户名称")
# 第一次下单时间
frist_table= clear_table.groupby("客户名称").agg({'船期':'min'})
# 重命名
frist_table.rename(columns={'船期':'第一次下单时间'},inplace=True)

customer_table = pd.merge(customer_table,frist_table,on="客户名称")

customer_table['下单间隔_月'] = customer_table.apply(lambda X: (relativedelta(X['最近一次下单时间'], X['第一次下单时间']).years * 12 +
                                                     relativedelta(X['最近一次下单时间'], X['第一次下单时间']).months + 1), axis=1)

# 计算每个客户两个日期之间的准确天数
customer_table['下单间隔_日'] = (customer_table['最近一次下单时间'] - customer_table['第一次下单时间']).dt.days

# 计算月均货量 计费方
customer_table['月均货量'] = (customer_table['计费方'] / customer_table['下单间隔_月'])

#从大到小排序
customer_table = customer_table.sort_values(by=['计费方','单量'],ascending=False)

# 回订率情况
pivot_amount = clear_table.pivot_table(index='客户名称',columns='船期_month',values='计费方',aggfunc='mean').fillna(0)
columns_month = clear_table['船期_month'].sort_values().astype('str').unique()
pivot_amount = pivot_amount.applymap(lambda x: 1 if x>0 else 0)

def active_status(data):
    status=[]
    for i in range(len(pivot_amount.columns)):
        if data[i]==0:
            if len(status)>0:
                if  status[i-1]=='unrge':
                    status.append('unrge')
                else:
                    status.append('不活跃')
            else:
                status.append('unrge')
        else:
            if len(status)==0:
                status.append('新客')
            else:
                if status[i-1]=='不活跃':
                    status.append('回流')
                elif status[i-1]=='unrge':
                    status.append('新客')
                else:
                    status.append('活跃')
    return pd.Series(status, index=columns_month)

pivot_Subscription_status = pivot_amount.apply(active_status,axis=1)

column_name_mapping = {
    '2023-01-01': '1月活跃度',
    '2023-02-01': '2月活跃度',
    '2023-03-01': '3月活跃度',
    '2023-04-01': '4月活跃度',
    '2023-05-01': '5月活跃度',
    '2023-06-01': '6月活跃度',
    '2023-07-01': '7月活跃度',  # 将 '2023-07-01' 映射到 '7月活跃度_原列名'
    '2023-08-01': '8月活跃度',  # 将 '2023-08-01' 映射到 '8月活跃度_原列名'
    '2023-09-01': '9月活跃度',  # 将 '2023-09-01' 映射到 '9月活跃度_原列名'
    '2023-10-01': '10月活跃度',  # 将 '2023-10-01' 映射到 '10月活跃度_原列名'
    '2023-11-01': '11月活跃度',  # 将 '2023-10-01' 映射到 '11月活跃度_原列名'
    '2023-12-01': '12月活跃度',   # 将 '2023-10-01' 映射到 '12月活跃度_原列名'
    '2024-01-01': '24-1月活跃度',
    '2024-02-01': '24-2月活跃度',
    '2024-03-01': '24-3月活跃度',
    '2024-04-01': '24-4月活跃度',
    '2024-05-01': '24-5月活跃度',
    '2024-06-01': '24-6月活跃度',
    '2024-07-01': '24-7月活跃度',  # 将 '2023-07-01' 映射到 '7月活跃度_原列名'
    '2024-08-01': '24-8月活跃度',  # 将 '2023-08-01' 映射到 '8月活跃度_原列名'
    '2024-09-01': '24-9月活跃度',  # 将 '2023-09-01' 映射到 '9月活跃度_原列名'
    '2024-10-01': '24-10月活跃度',  # 将 '2023-10-01' 映射到 '10月活跃度_原列名'
    '2024-11-01': '24-11月活跃度',  # 将 '2023-10-01' 映射到 '11月活跃度_原列名'
    '2024-12-01': '24-12月活跃度'   # 将 '2023-10-01' 映射到 '12月活跃度_原列名'
}
pivot_Subscription_status.rename(columns=column_name_mapping, inplace=True)
Subscription_status_counts = pivot_Subscription_status.replace('unrge',np.nan).apply(lambda x: pd.value_counts(x))

address_table_all =  pd.merge(clear_table, address_table, on='仓库代码', how='left')
def assign_channel(channel_info):
    if '美森' in channel_info or '自由行' in channel_info:
        return '美森线'
    elif '加速' in channel_info:
        return '加拿大线'
    elif '海外' in channel_info:
        return '海外仓线'
    elif 'SHEIN' in channel_info:
        return '希音线'
    else:
        return '普船线'

# 新增渠道列并应用函数进行分类
address_table_all['渠道'] = address_table_all['渠道信息'].apply(assign_channel)

# 计算每个客户、渠道信息下计费方的总和
address_table_all_grouped = address_table_all.groupby(['渠道', '仓库代码']).agg({
    '计费重': 'sum',
    '计费方': 'sum',
    '件数': 'sum',
    '分公司': 'count',
    'Latitude': last_non_numeric,
    'Longitude': last_non_numeric,
    '地址': last_non_numeric,
}).reset_index()
# # 增加单量字段
# customer_table["单量"] = id_table['客户名称'].value_counts()[customer_table["客户名称"]].values
# customer_table.head()
address_table_all_grouped.rename(columns={'分公司': '订单量'}, inplace=True)


grouped_data = clear_table.groupby(['分公司', '船期_month'])['计费方'].sum().round(2).reset_index()

# 找到数据范围最长（从1月到12月）的公司
company_month_counts = grouped_data.groupby('分公司')['船期_month'].nunique()
max_months_company = company_month_counts.idxmax()
max_months = company_month_counts[max_months_company]

# 选择数据范围最长的公司的数据
max_company_data = grouped_data[grouped_data['分公司'] == max_months_company]

# 创建 Line 图表
line_category = Line(init_opts=opts.InitOpts(theme='chalk'))

# 找出所有公司数据中最长的横轴
x_data_longest = max_company_data['船期_month'].tolist()

# 遍历唯一的公司并累积数据
for company in grouped_data['分公司'].unique():
    data = grouped_data[grouped_data['分公司'] == company]
    x_data = list(data['船期_month'])
    y_data = list(data['计费方'])

    # 如果公司的数据月份较少，用 None 填充以匹配最长的横轴数据
    if len(x_data) < len(x_data_longest):
        missing_months = len(x_data_longest) - len(x_data)
        x_data.extend([None] * missing_months)
        y_data.extend([None] * missing_months)

    # 为每家公司添加数据到图表中
    line_category.add_xaxis(xaxis_data=x_data_longest)  # 使用最长的横轴数据
    line_category.add_yaxis(series_name=company, y_axis=y_data, is_smooth=True)

# 设置图表的个性化配置
line_category.set_global_opts(
    title_opts=opts.TitleOpts(title="华东各分公司月度CBM统计"),
    xaxis_opts=opts.AxisOpts(
        type_="category",
        axisline_opts=opts.AxisLineOpts(is_show=True, linestyle_opts=opts.LineStyleOpts(width=1)),
        splitline_opts=opts.SplitLineOpts(is_show=True, linestyle_opts=opts.LineStyleOpts(width=1, type_='dashed'))
    ),
    yaxis_opts=opts.AxisOpts(
        axislabel_opts=opts.LabelOpts(formatter="{value} CBM")
    ),
    legend_opts=opts.LegendOpts(pos_right="right", pos_top="top"),
    tooltip_opts=opts.TooltipOpts(
        trigger="axis",
        axis_pointer_type="cross",
        background_color="rgba(255, 255, 255, 0.9)",
        border_width=1,
        border_color="#ccc",
    ),
)
grouped_data_c = clear_table.groupby(['所属部门', '船期_month'])['计费方'].sum().round(2).reset_index()

# 找到数据范围最长（从1月到12月）的公司
company_month_counts = grouped_data_c.groupby('所属部门')['船期_month'].nunique()
max_months_company = company_month_counts.idxmax()
max_months = company_month_counts[max_months_company]

# 选择数据范围最长的公司的数据
max_company_data = grouped_data_c[grouped_data_c['所属部门'] == max_months_company]

# 创建 Line 图表
line_category_c = Line(init_opts=opts.InitOpts(theme='chalk'))

# 找出所有公司数据中最长的横轴
x_data_longest = max_company_data['船期_month'].tolist()

# 遍历唯一的公司并累积数据
for company in grouped_data_c['所属部门'].unique():
    data = grouped_data_c[grouped_data_c['所属部门'] == company]
    x_data = list(data['船期_month'])
    y_data = list(data['计费方'])

    # 如果公司的数据月份较少，用 None 填充以匹配最长的横轴数据
    if len(x_data) < len(x_data_longest):
        missing_months = len(x_data_longest) - len(x_data)
        x_data.extend([None] * missing_months)
        y_data.extend([None] * missing_months)

    # 为每家公司添加数据到图表中
    line_category_c.add_xaxis(xaxis_data=x_data_longest)  # 使用最长的横轴数据
    line_category_c.add_yaxis(series_name=company, y_axis=y_data, is_smooth=True, is_symbol_show=True, label_opts=opts.LabelOpts(is_show=False))




# 设置图表的个性化配置
line_category_c.set_global_opts(
    title_opts=opts.TitleOpts(title="华东各部门月度CBM统计"),
    xaxis_opts=opts.AxisOpts(
        type_="category",
        axisline_opts=opts.AxisLineOpts(is_show=True, linestyle_opts=opts.LineStyleOpts(width=1)),
        splitline_opts=opts.SplitLineOpts(is_show=False, linestyle_opts=opts.LineStyleOpts(width=1, type_='dashed'))
    ),
    yaxis_opts=opts.AxisOpts(
        axislabel_opts=opts.LabelOpts(formatter="{value} CBM")
    ),
    legend_opts=opts.LegendOpts(pos_right="right", pos_top="top"),
    tooltip_opts=opts.TooltipOpts(
        trigger="axis",
        axis_pointer_type="cross",
        background_color="rgba(255, 255, 255, 0.9)",
        border_width=1,
        border_color="#ccc",
    ),
)
# 按照日期和客户对计费方进行汇总，并按月份筛选前十客户
top_10_customers = (
    clear_table.groupby(['船期_month', '客户名称'])['计费方']
    .sum()
    .round(2)
    .groupby(level=0, group_keys=False)
    .nlargest(10)
    .reset_index()
)

# 创建 Timeline 对象
line_customers = Timeline(init_opts=opts.InitOpts(
            # 设置主题
            theme='chalk'))

# 提取每个月的数据并创建柱状图
for month, data in top_10_customers.groupby('船期_month'):
    bar = (
        Bar()
        .add_xaxis(list(data['客户名称']))
        .add_yaxis("月度计费方", list(data['计费方']), category_gap=20)
        .set_global_opts(
            title_opts={"text": f"{month.strftime('%Y-%m')} 货量前十客户"},
            xaxis_opts={"axislabel_opts": {"rotate": 30, "interval": 0}},
        )
    )
    line_customers.add(bar, time_point=month.strftime('%Y-%m'))

##各分公司产品货量
grouped_Bar_qudao = address_table_all.groupby(['分公司', '渠道'])['计费方'].sum().round(2).unstack().fillna(0)


# 绘制柱状图
bar_Bar_qudao = Bar(init_opts=opts.InitOpts(
            # 设置主题
            theme='chalk'))
bar_Bar_qudao.set_global_opts(
    xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=0),
                             axisline_opts=opts.AxisLineOpts(is_show=True, linestyle_opts=opts.LineStyleOpts(width=1)),
        splitline_opts=opts.SplitLineOpts(is_show=False, linestyle_opts=opts.LineStyleOpts(width=1, type_='dashed'))),  # X 轴标签旋转角度
    title_opts=opts.TitleOpts(title="各分公司货量"),
)

# 添加不同渠道的计费方数据
for column in grouped_Bar_qudao.columns:
    bar_Bar_qudao.add_xaxis(grouped_Bar_qudao.index.tolist())  # X 轴：分公司名称
    bar_Bar_qudao.add_yaxis(series_name=column, y_axis=grouped_Bar_qudao[column].tolist(),label_opts=opts.LabelOpts(is_show=False))

# 按照日期和渠道对计费方进行汇总，并保留前十的渠道
top_10_cangku = (
    clear_table.groupby(['船期_month', '仓库代码'])['计费方']
    .sum()
    .round(2)
    .groupby(level=0, group_keys=False)
    .nlargest(10)
    .reset_index()
)

# 计算年度渠道计费方总和
yearly_cangku_billing = clear_table.groupby('仓库代码')['计费方'].sum().reset_index()
yearly_cangku_billing = yearly_cangku_billing.nlargest(10, '计费方')

# 创建饼图
pie_cangku_top_10 = (
    Pie(init_opts=opts.InitOpts(
            # 设置主题
            theme='chalk'))
    .add(
        series_name="年度仓库货量占比",
        data_pair=list(zip(list(yearly_cangku_billing['仓库代码']), list(yearly_cangku_billing['计费方']))),
        radius=["30%", "60%"],
        rosetype="radius",
        label_opts=opts.LabelOpts(
            formatter="{b}: {d}%",  # {b}表示标签名，{d}%表示占比
    )
    )
    .set_global_opts(title_opts={"text": "年度仓库货量占比"},legend_opts=opts.LegendOpts(is_show=False)  #删除或显示图例
 )
)

# 按照日期和渠道对计费方进行汇总，并保留前十的渠道
top_10_channels = (
    clear_table.groupby(['船期_month', '渠道信息'])['计费方']
    .sum()
    .round(2)
    .groupby(level=0, group_keys=False)
    .nlargest(10)
    .reset_index()
)

# 计算年度渠道计费方总和
yearly_channel_billing = clear_table.groupby('渠道信息')['计费方'].sum().reset_index()
yearly_channel_billing = yearly_channel_billing.nlargest(15, '计费方')

# 创建饼图
pie_top_15 = (
    Pie(init_opts=opts.InitOpts(
            # 设置主题
            theme='chalk'))
    .add(
        series_name="年度渠道货量占比",
        data_pair=list(zip(list(yearly_channel_billing['渠道信息']), list(yearly_channel_billing['计费方']))),
        radius=["30%", "60%"],
        rosetype="radius",
        label_opts=opts.LabelOpts(
            formatter="{b}: {d}%",  # {b}表示标签名，{d}%表示占比
    )
    )
    .set_global_opts(title_opts={"text": "年度渠道货量占比"},legend_opts=opts.LegendOpts(is_show=False)  #删除或显示图例
 )
)
# 按照日期和渠道对计费方进行汇总，并保留前十的渠道
top_qudao = (
    address_table_all.groupby(['船期_month', '渠道'])['计费方']
    .sum()
    .round(2)
    .groupby(level=0, group_keys=False)
)

# 计算年度渠道计费方总和
yearly_channel_qudao = address_table_all.groupby('渠道')['计费方'].sum().reset_index()
yearly_channel_qudao = yearly_channel_qudao.nlargest(4, '计费方')

# 创建饼图
top_qudao = (
    Pie(init_opts=opts.InitOpts(
            # 设置主题
            theme='chalk'))
    .add(
        series_name="年度渠道货量占比",
        data_pair=list(zip(list(yearly_channel_qudao['渠道']), list(yearly_channel_qudao['计费方']))),
        radius=["30%", "60%"],
        rosetype="radius",
        label_opts=opts.LabelOpts(
            formatter="{b}: {d}%",  # {b}表示标签名，{d}%表示占比
    )
    )
    .set_global_opts(title_opts={"text": "年度渠道货量占比"},legend_opts=opts.LegendOpts(is_show=True)  #删除或显示图例
 )
)



# 核心指标, 计费方、计费重、下单客户数
total_cbm_1 = int(clear_table["计费方"].sum())
total_weight_2 = int(clear_table["计费重"].sum())
total_customers_3 = int(clear_table["客户名称"].count())
total1_customers_4 = len(clear_table["客户名称"].unique())

# 3列布局
left_column, middle_column, middle1_column, right_column = st.columns(4)

# 添加相关信息
with left_column:
    st.subheader("CBM:")
    st.subheader(f"{total_cbm_1:,}")
with middle_column:
    st.subheader("KG:")
    st.subheader(f"{total_weight_2:,}")
with middle1_column:
    st.subheader("订单量:")
    st.subheader(f"   {total_customers_3:,}")
with right_column:
    st.subheader("客户数:")
    st.subheader(f"   {total1_customers_4:,}")
# 分隔符
st.markdown("""---""")

# 近期业务量呈现
# 获取当前日期时间
current_date = datetime.now()

# 提取当前年
current_year = current_date.year

# 提取当前月份
current_month = current_date.month

# 获取当前日期所在周的年份、ISO周数和周一的日期
year, week_number, day_of_week = current_date.isocalendar()

# 计算本周的起始日期（假设周一为一周的开始）
current_week = current_date - timedelta(days=current_date.weekday())
current_week_day = current_week.day
# 提取当前日
current_day = current_date.day
clear_table['船期_month'] = pd.to_datetime(clear_table['船期_month'], format='%Y-%m-%d')

clear_table['船期_week'] = pd.to_datetime(clear_table['船期_week'], format='%Y-%m-%d')

# 计算本月总体积
this_year = clear_table[(clear_table['船期_month'].dt.year == current_year)]['计费方'].sum().round(1)
# 计算本月总体积
this_month = clear_table[(clear_table['船期_month'].dt.year == current_year) &
                         (clear_table['船期_month'].dt.month == current_month)]['计费方'].sum().round(1)
# 本月下单客户
this_month_c = len(clear_table[(clear_table['船期_month'].dt.year == current_year) &
                         (clear_table['船期_month'].dt.month == current_month)]['客户名称'].unique())
# 计算本周总体积
this_week = clear_table[(clear_table['船期_week'].dt.year == current_year) &
                         (clear_table['船期_week'].dt.month == current_month)&
                         (clear_table['船期_week'].dt.day == current_week_day)]['计费方'].sum().round(1)
# # 计算本日下单体积
# this_day = clear_table[(clear_table['船期'].dt.year == current_year) &
#                          (clear_table['船期'].dt.month == current_month)&
#                          (clear_table['船期'].dt.day == current_day)]['计费方'].sum().round(1)
# clear_table['船期_month'] = clear_table['船期_month'].dt.date
# clear_table['船期_week'] = clear_table['船期_month'].dt.date
st.subheader('近期业务量展示（CBM）：')
# 3列布局
left_column, middle_column, middle1_column, right_column = st.columns(4)
# 添加相关信息
with left_column:
    st.subheader("2024年:")
    st.subheader(f"{this_year:,}")
with middle_column:
    st.subheader("3月:")
    st.subheader(f"{this_month:,}")
with middle1_column:
    st.subheader("周:")
    st.subheader(f"{this_week:,}")
with right_column:
    st.subheader("月下单客户:")
    st.subheader(f"{this_month_c:,}")

data_mubiao = {
    '月份': ['一月', '二月', '三月', '四月', '五月', '六月', '七月', '八月', '九月', '十月', '十一月', '十二月'],
    '冲刺目标货量': [12640, 10164, 17950, 17010, 18740, 18610, 20315, 20970, 21490, 18553, 20533, 20820],
    '保底目标货量': [11295, 9155, 15458, 15895, 15960, 17434, 17892, 18246, 18935, 17372, 17835, 18890],
    '保底目标周均': [3160, 2541, 4488, 4253, 4685, 4653, 5079, 5243, 5373, 4638, 5133, 5205],
    '冲刺年度目标': 217795,
    '保底年度目标': 194367,
}

year_col, year_col2 = st.columns(2)
# 将整数转换为浮点数，然后进行四舍五入
rounded_target = round(float(data_mubiao['保底年度目标']), 4)
rounded_target1 = round(float(data_mubiao['冲刺年度目标']), 4)
# 计算达成率，并格式化输出
rounded_target_round = (this_year / rounded_target) * 100
formatted_percentage = "{:.2f}%".format(rounded_target_round)
rounded_target1_round = (this_year / rounded_target1) * 100
formatted_percentage1 = "{:.2f}%".format(rounded_target1_round)
# 使用 metric 函数
year_col.metric("年度保底目标达成率:", data_mubiao['保底年度目标'], formatted_percentage, delta_color="inverse")
year_col2.metric("年度冲刺目标达成率:", data_mubiao['冲刺年度目标'], formatted_percentage1, delta_color="inverse")
month_col, month_col2 = st.columns(2)
# 将整数转换为浮点数，然后进行四舍五入
rounded_month = round(float(data_mubiao['保底目标货量'][0]), 4)
rounded_month1 = round(float(data_mubiao['冲刺目标货量'][0]), 4)
# 计算达成率，并格式化输出
rounded_month_round = (this_month / rounded_month) * 100
formatted_percentage_month = "{:.2f}%".format(rounded_month_round)
rounded_month1_round = (this_month / rounded_month1) * 100
formatted_percentage_month1 = "{:.2f}%".format(rounded_month1_round)
# 使用 metric 函数
month_col.metric("一月保底目标达成率:", data_mubiao['保底目标货量'][0], formatted_percentage_month, delta_color="inverse")
month_col2.metric("一月冲刺目标达成率:", data_mubiao['冲刺目标货量'][0], formatted_percentage_month1, delta_color="inverse")

# 将整数转换为浮点数，然后进行四舍五入
rounded_week = round(float(data_mubiao['保底目标周均'][0]), 4)
# 计算达成率，并格式化输出
rounded_week_round = (this_week/ rounded_week) * 100
formatted_percentage_week = "{:.2f}%".format(rounded_week_round)
# 使用 metric 函数
st.metric("周保底目标达成率:", data_mubiao['保底目标周均'][0], formatted_percentage_week, delta_color="inverse")

# 分隔符
st.markdown("""---""")


# # 活跃度情况
# Subscription_status_counts_df = Subscription_status_counts.fillna(0).T
# st.subheader('客户月度活跃情况：')
# # 指定横坐标的顺序
# x_axis_order = ['2023-01-01', '2023-02-01', '2023-03-01','2023-04-01', '2023-05-01','2023-06-01', '2023-07-01','2023-08-01', '2023-09-01','2023-10-01', '2023-11-01'
#                 , '2023-12-01', '2024-01-01', '2024-02-01', '2024-03-01']
# Subscription_status_counts_df.index = x_axis_order
#
# act_month = int(Subscription_status_counts_df['活跃'][-1])
# new_month = int(Subscription_status_counts_df['新客'][-1])
# return_month = int(Subscription_status_counts_df['回流'][-1])
# act_year_mean = Subscription_status_counts_df['活跃'].mean().round(0)
# new_year_mean = Subscription_status_counts_df['新客'].mean().round(0)
# return_year_mean = Subscription_status_counts_df['回流'].mean().round(0)
#
# act_month_round = (act_month/ act_year_mean) * 100
# format_act_month_round = "{:.2f}%".format(act_month_round)
# format_act_month_round_1 = "{:.2f}%".format(act_month_round-100)
# new_month_round = (new_month/ new_year_mean) * 100
# format_new_month_round = "{:.2f}%".format(new_month_round)
# format_new_month_round_1 = "{:.2f}%".format(new_month_round-100)
# return_month_round = (return_month/ return_year_mean) * 100
# format_return_month_round = "{:.2f}%".format(return_month_round)
# format_return_month_round_1 = "{:.2f}%".format(return_month_round-100)
# left_act, middle_act, right_act = st.columns(3)
# # 添加相关信息
# with left_act:
#     st.subheader("当月活跃客户数:")
#     st.subheader(act_month)
# with middle_act:
#     st.subheader("当月新客数:")
#     st.subheader(new_month)
# with right_act:
#     st.subheader("当月回流客户数:")
#     st.subheader(return_month)
#
#
#
# act_col_mean, act_col1_mean, act_col2_mean = st.columns(3)
# # 使用 metric 函数
# act_col_mean.metric("活跃客户增长率:",format_act_month_round, format_act_month_round_1, delta_color="inverse")
# act_col1_mean.metric("新客增长率:",format_new_month_round, format_new_month_round_1, delta_color="inverse")
# act_col2_mean.metric("回流客户增长率:",format_return_month_round, format_return_month_round_1, delta_color="inverse")
#
#
#
# tab2_1, tab2_2, tab2_3 = st.tabs(['数据图', '月活数据', '客户数据'])
# with tab2_1:
#     st.area_chart(Subscription_status_counts_df , y = ['活跃','新客','回流'] ,use_container_width=True)
# with tab2_2:
#     Subscription_status_counts_df
# with tab2_3:
#     pivot_Subscription_status
# # 分隔符
# st.markdown("""---""")


# 美洲各站点分布
# 假设 address_table_all_grouped 是包含地图信息的 DataFrame
address_table_all_grouped_1 = address_table_all_grouped[(address_table_all_grouped['Latitude'].notnull()) & (address_table_all_grouped['Latitude'] != '暂无')]
# # 将 'Latitude' 和 'Longitude' 列转换为数值型数据
address_table_all_grouped_1 = address_table_all_grouped_1[['Latitude','Longitude','计费方']]
# '仓库代码','计费方'
address_table_all_grouped_1.rename(columns={'Latitude': 'lat', 'Longitude': 'lon', '计费方': 'number'},inplace=True)
# 定义分箱的边界
bins = [0, 10, 20, 30, 40, 50, 100, 200, 300, 20000]  # 这里设置了分箱的边界值

# 使用cut函数进行分箱
address_table_all_grouped_1['size'] = pd.cut(address_table_all_grouped_1['number'], bins=bins, labels=[100* 50, 200* 50, 300* 50, 400* 50, 500* 50, 1000* 50, 2000* 50, 3000* 50, 3500* 50])

# 使用 apply 方法将映射函数应用到 'color' 列
address_table_all_grouped_1['color'] = address_table_all_grouped_1['number'].apply(lambda x: np.random.rand(4).tolist())

address_table_all_grouped_1.reset_index(drop=True, inplace=True)

st.subheader('华东大区美洲各仓点货量分布：')
st.map(address_table_all_grouped_1,
    latitude='lat',
    longitude='lon',
    size='size',
    color='color',
    zoom = 3)


# 分隔符
st.markdown("""---""")


# 侧边栏
st.sidebar.header("请在这里筛选:")
branch = st.sidebar.multiselect(
    "选择分公司:",
    options=clear_table["分公司"].unique(),
    default=["义乌"]
)

department = st.sidebar.multiselect(
    "选择所属部门:",
    options=clear_table["所属部门"].unique(),
    default=["义乌销售1部", "义乌销售2部", "义乌销售3部", "义乌销售4部"]
)

Shipment = st.sidebar.multiselect(
    "选择船期_month:",
    options=clear_table["船期_month"].unique(),
    default=[clear_table["船期_month"].max(),clear_table["船期_month"].max()-pd.DateOffset(months=1)]
)

clear_table_selection = clear_table.query(
    "分公司 == @branch & 所属部门 == @department & 船期_month == @Shipment"
)



# 核心指标, 计费方、计费重、下单客户数
total_cbm = int(clear_table_selection["计费方"].sum())
total_weight = int(clear_table_selection["计费重"].sum())
total_customers = int(clear_table_selection["客户名称"].count())
total1_customers = len(clear_table_selection["客户名称"].unique())

st.subheader(f"请在侧边栏筛选您想要获取的数据条件：")
# 3列布局
left_column, middle_column, middle1_column, right_column = st.columns(4)

# 添加相关信息
with left_column:
    st.subheader("CBM:")
    st.subheader(f" {total_cbm:,}")
with middle_column:
    st.subheader("KG:")
    st.subheader(f"{total_weight:,}")
with middle1_column:
    st.subheader("订单量:")
    st.subheader(f"   {total_customers:,}")
with right_column:
    st.subheader("客户数:")
    st.subheader(f"   {total1_customers:,}")

data_week_max2 = clear_table_selection.pivot_table(index='船期_week',columns='所属部门',values='计费方',aggfunc='sum').fillna(0)

tab1_1, tab1_2 = st.tabs(['数据图', '数据'])

with tab1_1:

    st.line_chart(data_week_max2)


with tab1_2:

    data_week_max2


# 分隔符
st.markdown("""---""")




st_pyecharts(line_category,height=500)
st_pyecharts(line_category_c,height=500)
# 分隔符
st.markdown("""---""")

st_pyecharts(line_customers,height=400)
# 分隔符
st.markdown("""---""")

st_pyecharts(bar_Bar_qudao,height=400)
# 分隔符
st.markdown("""---""")

st_pyecharts(top_qudao,height=400)
st_pyecharts(pie_cangku_top_10,height=400)
st_pyecharts(pie_top_15,height=400)