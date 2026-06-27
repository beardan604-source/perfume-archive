import pandas as pd
import psycopg2

# 填入你刚才在 app.py 里配置好的那套信息
DB_CONFIG = {
    "host": "aws-1-ap-northeast-1.pooler.supabase.com",
    "port": 6543,
    "user": "postgres.coggqoswxrgajguhcfrd",
    "password": "你的真实密码",
    "dbname": "postgres",
    "sslmode": "require"
}

def import_csv():
    # 读取你的 CSV
    df = pd.read_csv("香水list.xlsx - 香水明细.csv")
    
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    # 将 DataFrame 数据批量插入
    for _, row in df.iterrows():
        cur.execute("""
            INSERT INTO perfumes (brand, name, perfumer, scent_type, notes, features, category)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (row['品牌'], row['名称'], row['调香师'], row['香调'], row['气味香调'], row['特色'], row['香味分类']))
    
    conn.commit()
    cur.close()
    conn.close()
    print(f"✅ 成功导入了 {len(df)} 款香水！")

import_csv()