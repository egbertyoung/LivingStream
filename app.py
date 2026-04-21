import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import json
import os

# 初始化数据库
def init_db():
    conn = sqlite3.connect('livingstream.db')
    c = conn.cursor()
    # VPS节点表
    c.execute('''CREATE TABLE IF NOT EXISTS vps_nodes
                 (id INTEGER PRIMARY KEY, name TEXT, location TEXT, ip TEXT, bandwidth TEXT, status TEXT, cpu_usage REAL, mem_usage REAL, bandwidth_usage REAL, cost REAL)''')
    # 主播表
    c.execute('''CREATE TABLE IF NOT EXISTS anchors
                 (id INTEGER PRIMARY KEY, name TEXT, category TEXT, language TEXT, followers INTEGER, monthly_revenue REAL, status TEXT, contract_end TEXT, commission_rate REAL)''')
    # 运营人员表
    c.execute('''CREATE TABLE IF NOT EXISTS ops
                 (id INTEGER PRIMARY KEY, name TEXT, position TEXT, responsibility TEXT, status TEXT, salary REAL, entry_date TEXT)''')
    # 运营数据表
    c.execute('''CREATE TABLE IF NOT EXISTS metrics
                 (id INTEGER PRIMARY KEY, date TEXT, dau INTEGER, retention_1d REAL, retention_7d REAL, avg_watch_time REAL, pay_rate REAL, arpu REAL, total_revenue REAL, profit REAL)''')
    # 任务进度表
    c.execute('''CREATE TABLE IF NOT EXISTS tasks
                 (id INTEGER PRIMARY KEY, name TEXT, stage TEXT, status TEXT, deadline TEXT, note TEXT)''')
    conn.commit()
    conn.close()

# 页面配置
st.set_page_config(page_title="LivingStream台湾直播项目管理系统", page_icon="📺", layout="wide")
init_db()

# 侧边栏导航
menu = st.sidebar.selectbox("功能导航", [
    "首页概览", "VPS节点管理", "主播管理", "运营团队管理", 
    "运营数据看板", "任务进度追踪", "项目知识库", "验证中心"
])

# 首页
if menu == "首页概览":
    st.title("📺 LivingStream 台湾直播项目管理系统")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        conn = sqlite3.connect('livingstream.db')
        node_count = pd.read_sql("SELECT COUNT(*) as cnt FROM vps_nodes", conn).iloc[0,0]
        st.metric("已部署节点数", node_count)
    with col2:
        anchor_count = pd.read_sql("SELECT COUNT(*) as cnt FROM anchors", conn).iloc[0,0]
        st.metric("已签约主播数", anchor_count)
    with col3:
        ops_count = pd.read_sql("SELECT COUNT(*) as cnt FROM ops WHERE status='在职'", conn).iloc[0,0]
        st.metric("运营团队人数", ops_count)
    with col4:
        total_rev = pd.read_sql("SELECT SUM(total_revenue) as rev FROM metrics", conn).iloc[0,0] or 0
        st.metric("累计营收(新台币)", f"{total_rev:,.0f}")
    conn.close()
    
    st.subheader("项目阶段进度")
    stages = ["基础搭建", "人员招聘", "冷启动", "成长期", "盈利期"]
    current_stage = st.select_slider("当前阶段", options=stages, value=stages[0])
    
    st.info("💡 左侧菜单可以切换功能模块，所有数据本地存储不会丢失，内置完整项目分析文档可随时查阅")

# VPS节点管理
elif menu == "VPS节点管理":
    st.title("🖥️ VPS节点管理")
    conn = sqlite3.connect('livingstream.db')
    
    # 节点列表
    st.subheader("已部署节点列表")
    nodes = pd.read_sql("SELECT * FROM vps_nodes", conn)
    if not nodes.empty:
        st.dataframe(nodes, use_container_width=True)
        # 资源使用率图表
        fig = px.bar(nodes, x="name", y=["cpu_usage", "mem_usage", "bandwidth_usage"], title="节点资源使用率(%)", barmode="group")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("暂无已部署节点")
    
    # 添加节点
    with st.expander("➕ 添加新节点"):
        name = st.text_input("节点名称")
        location = st.selectbox("节点位置", ["台湾中华电信机房", "台湾远传机房", "香港阿里云", "香港腾讯云", "其他"])
        ip = st.text_input("节点IP")
        bandwidth = st.text_input("带宽配置")
        status = st.selectbox("节点状态", ["正常运行", "维护中", "故障"])
        cpu_usage = st.slider("CPU使用率(%)", 0, 100, 20)
        mem_usage = st.slider("内存使用率(%)", 0, 100, 30)
        bandwidth_usage = st.slider("带宽使用率(%)", 0, 100, 25)
        cost = st.number_input("月成本(新台币)", min_value=0)
        if st.button("添加节点"):
            c = conn.cursor()
            c.execute('''INSERT INTO vps_nodes (name, location, ip, bandwidth, status, cpu_usage, mem_usage, bandwidth_usage, cost)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (name, location, ip, bandwidth, status, cpu_usage, mem_usage, bandwidth_usage, cost))
            conn.commit()
            st.success("✅ 节点添加成功！")
            st.rerun()
    conn.close()

# 主播管理
elif menu == "主播管理":
    st.title("🎤 主播管理")
    conn = sqlite3.connect('livingstream.db')
    
    # 主播列表
    st.subheader("已签约主播列表")
    anchors = pd.read_sql("SELECT * FROM anchors", conn)
    if not anchors.empty:
        st.dataframe(anchors, use_container_width=True)
        # 分类统计
        col1, col2 = st.columns(2)
        with col1:
            category_count = anchors.groupby("category").size().reset_index(name="count")
            fig = px.pie(category_count, values="count", names="category", title="主播内容分类分布")
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            lang_count = anchors.groupby("language").size().reset_index(name="count")
            fig2 = px.pie(lang_count, values="count", names="language", title="主播语言分布")
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("暂无已签约主播")
    
    # 添加主播
    with st.expander("➕ 添加新主播"):
        name = st.text_input("主播名称/昵称")
        category = st.selectbox("内容分类", ["娱乐才艺", "游戏直播", "电商带货", "生活分享", "知识类"])
        language = st.selectbox("语言能力", ["国语", "台语", "国语+台语", "其他"])
        followers = st.number_input("粉丝数", min_value=0)
        monthly_revenue = st.number_input("预估月营收(新台币)", min_value=0)
        status = st.selectbox("状态", ["已签约", "试播中", "待审核", "已解约"])
        contract_end = st.date_input("合同到期日")
        commission_rate = st.slider("主播分成比例(%)", 0, 100, 35)
        if st.button("添加主播"):
            c = conn.cursor()
            c.execute('''INSERT INTO anchors (name, category, language, followers, monthly_revenue, status, contract_end, commission_rate)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                     (name, category, language, followers, monthly_revenue, status, str(contract_end), commission_rate))
            conn.commit()
            st.success("✅ 主播添加成功！")
            st.rerun()
    conn.close()

# 运营团队管理
elif menu == "运营团队管理":
    st.title("👨💼 运营团队管理")
    conn = sqlite3.connect('livingstream.db')
    
    # 人员列表
    st.subheader("运营团队成员")
    ops = pd.read_sql("SELECT * FROM ops", conn)
    if not ops.empty:
        st.dataframe(ops, use_container_width=True)
        # 岗位分布
        position_count = ops.groupby("position").size().reset_index(name="count")
        fig = px.pie(position_count, values="count", names="position", title="岗位分布")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("暂无运营人员")
    
    # 添加人员
    with st.expander("➕ 添加运营人员"):
        name = st.text_input("姓名")
        position = st.selectbox("岗位", [
            "运营总监", "内容运营", "主播运营", "审核人员", 
            "技术运维", "商务运营", "客服"
        ])
        responsibility = st.text_area("岗位职责")
        status = st.selectbox("状态", ["在职", "试用期", "离职"])
        salary = st.number_input("月薪(新台币)", min_value=0)
        entry_date = st.date_input("入职日期")
        if st.button("添加人员"):
            c = conn.cursor()
            c.execute('''INSERT INTO ops (name, position, responsibility, status, salary, entry_date)
                      VALUES (?, ?, ?, ?, ?, ?)''',
                     (name, position, responsibility, status, salary, str(entry_date)))
            conn.commit()
            st.success("✅ 人员添加成功！")
            st.rerun()
    conn.close()

# 运营数据看板
elif menu == "运营数据看板":
    st.title("📊 运营数据看板")
    conn = sqlite3.connect('livingstream.db')
    
    col1, col2 = st.columns([1, 3])
    with col1:
        st.subheader("录入今日数据")
        date = st.date_input("日期")
        dau = st.number_input("日活用户", min_value=0)
        retention_1d = st.slider("次日留存率(%)", 0, 100, 35)
        retention_7d = st.slider("7日留存率(%)", 0, 100, 20)
        avg_watch_time = st.number_input("人均观看时长(分钟)", min_value=0, value=30)
        pay_rate = st.slider("付费率(%)", 0, 100, 8)
        arpu = st.number_input("ARPU值(新台币)", min_value=0, value=150)
        total_revenue = st.number_input("当日总营收(新台币)", min_value=0)
        profit = st.number_input("当日净利润(新台币)", min_value=0)
        if st.button("💾 保存数据", type="primary"):
            c = conn.cursor()
            c.execute('''INSERT INTO metrics (date, dau, retention_1d, retention_7d, avg_watch_time, pay_rate, arpu, total_revenue, profit)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (str(date), dau, retention_1d, retention_7d, avg_watch_time, pay_rate, arpu, total_revenue, profit))
            conn.commit()
            st.success("✅ 数据保存成功！")
    
    with col2:
        st.subheader("运营趋势图")
        metrics = pd.read_sql("SELECT * FROM metrics ORDER BY date DESC LIMIT 30", conn)
        if not metrics.empty:
            tab1, tab2, tab3 = st.tabs(["用户指标", "营收指标", "利润趋势"])
            with tab1:
                fig = px.line(metrics, x="date", y=["retention_1d", "retention_7d"], title="留存率趋势")
                st.plotly_chart(fig, use_container_width=True)
                fig2 = px.line(metrics, x="date", y=["dau", "avg_watch_time"], title="活跃&观看时长趋势")
                st.plotly_chart(fig2, use_container_width=True)
            with tab2:
                fig3 = px.line(metrics, x="date", y=["total_revenue", "arpu", "pay_rate"], title="营收指标趋势")
                st.plotly_chart(fig3, use_container_width=True)
            with tab3:
                fig4 = px.line(metrics, x="date", y=["profit"], title="净利润趋势")
                st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("暂无运营数据，先在左侧录入数据即可生成图表")
    conn.close()

# 任务进度追踪
elif menu == "任务进度追踪":
    st.title("✅ 任务进度追踪")
    conn = sqlite3.connect('livingstream.db')
    stages = ["基础搭建", "人员招聘", "冷启动", "成长期", "盈利期"]
    
    current_stage = st.selectbox("当前项目阶段", stages, index=0)
    st.subheader(f"{current_stage}阶段任务")
    tasks = pd.read_sql(f"SELECT * FROM tasks WHERE stage='{current_stage}'", conn)
    if not tasks.empty:
        st.dataframe(tasks, use_container_width=True)
    else:
        st.info("当前阶段暂无任务")
    
    with st.expander("➕ 添加新任务"):
        task_name = st.text_input("任务名称")
        task_status = st.selectbox("任务状态", ["未开始", "进行中", "已完成", "已取消"])
        task_deadline = st.date_input("截止日期")
        task_note = st.text_area("任务备注")
        if st.button("添加任务"):
            c = conn.cursor()
            c.execute('INSERT INTO tasks (name, stage, status, deadline, note) VALUES (?, ?, ?, ?, ?)',
                     (task_name, current_stage, task_status, str(task_deadline), task_note))
            conn.commit()
            st.success("✅ 任务添加成功！")
            st.rerun()
    conn.close()

# 项目知识库
elif menu == "项目知识库":
    st.title("📚 项目知识库")
    with open("LivingStream台湾直播项目分析报告.md", "r", encoding="utf-8") as f:
        doc = f.read()
    st.markdown(doc)

# 验证中心
elif menu == "验证中心":
    st.title("✔️ 项目验证中心")
    conn = sqlite3.connect('livingstream.db')
    
    # 验证标准
    st.subheader("项目验证标准")
    verify_items = [
        {"name": "技术验证", "standard": "台湾本地用户访问延迟<50ms，直播流畅度≥99.9%", "status": "未验证"},
        {"name": "内容验证", "standard": "主播开播率≥80%，日均开播时长≥6小时，用户互动率≥15%", "status": "未验证"},
        {"name": "用户验证", "standard": "次日留存≥35%，7日留存≥20%，付费率≥8%", "status": "未验证"},
        {"name": "盈利验证", "standard": "第12个月实现盈亏平衡，第18个月月净利润≥100万新台币", "status": "未验证"}
    ]
    
    for item in verify_items:
        col1, col2, col3 = st.columns([2,3,1])
        with col1:
            st.write(f"**{item['name']}**")
        with col2:
            st.write(item['standard'])
        with col3:
            status = st.selectbox(f"状态_{item['name']}", ["未验证", "验证通过", "验证不通过"], index=["未验证", "验证通过", "验证不通过"].index(item['status']))
    
    # 历史验证记录
    st.subheader("验证记录")
    # 这里可以扩展添加验证记录功能，暂时展示空状态
    st.info("暂无验证记录，完成验证后可在此处添加记录")
    conn.close()
