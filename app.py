import os
import streamlit as st
import psycopg2

# 1. 在这里调用 os.getenv
# 它会去读取你在 Streamlit Cloud 里设置的 Secrets
DB_PASSWORD = os.getenv("DB_PASSWORD") 

def get_db_connection():
    return psycopg2.connect(
        host="aws-1-ap-northeast-1.pooler.supabase.com",
        port=6543,
        user="postgres.coggqoswxrgajguhcfrd",
        password=DB_PASSWORD,  # 这里直接使用变量，不要加引号
        dbname="postgres",
        sslmode="require"
    )

st.title("✨ 寻香档案馆")

# --- 1. 侧边栏：添加新香水 ---
with st.sidebar:
    st.header("➕ 新增藏品")
    with st.form("add_form"):
        brand = st.text_input("品牌")
        name = st.text_input("名称")
        perfumer = st.text_input("调香师")
        category = st.selectbox("分类", ["花香调", "木质调", "果香调", "东方调", "其他"])
        submit = st.form_submit_button("入库")
        if submit:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO perfumes (brand, name, perfumer, category) VALUES (%s, %s, %s, %s)", 
                        (brand, name, perfumer, category))
            conn.commit()
            conn.close()
            st.success("入库成功！")
            st.rerun()

# --- 2. 获取并清洗数据 ---
conn = get_db_connection()
df = pd.read_sql("SELECT * FROM perfumes ORDER BY id DESC", conn)
conn.close()
# 隐藏 NaN：将所有空值转为空字符串
df = df.fillna('')

# --- 3. 标签页切换 ---
tab1, tab2 = st.tabs(["🖼️ 藏品展示", "✍️ 数据编辑"])

# 标签页 1：美观展示
with tab1:
    search = st.text_input("🔍 搜索香水...", key="search")
    display_df = df[df['name'].str.contains(search, case=False, na=False)] if search else df
    
    for i in range(0, len(display_df), 3):
        cols = st.columns(3)
        for j in range(3):
            if i + j < len(display_df):
                row = display_df.iloc[i + j]
                with cols[j]:
                    with st.container(border=True):
                        st.subheader(f"{row['brand']} | {row['name']}")
                        st.caption(f"调香师: {row['perfumer']}")
                        st.write(f"🏷️ 分类: :orange[{row['category']}]")

# 标签页 2：表格修改
with tab2:
    st.info("💡 在下方表格中修改内容，修改后点击 '保存' 按钮同步到数据库。")
    edited_df = st.data_editor(df, use_container_width=True, num_rows="dynamic")
    
    if st.button("💾 保存所有修改"):
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            # 重新写入数据
            cur.execute("TRUNCATE TABLE perfumes") 
            for _, row in edited_df.iterrows():
                # 确保插入时处理了空字符串，防止数据库类型错误
                cur.execute("""
                    INSERT INTO perfumes (brand, name, perfumer, category) 
                    VALUES (%s, %s, %s, %s)
                """, (row['brand'], row['name'], row['perfumer'], row['category']))
            conn.commit()
            conn.close()
            st.success("数据已更新！")
            st.rerun()
        except Exception as e:
            st.error(f"保存失败: {e}")