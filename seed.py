import json
import os
import csv
from database import get_connection
from services.user_service import hash_password, create_user, get_user_by_username
from services.dataset_service import create_dataset, import_csv_to_table
from services.chart_service import create_chart
from services.report_service import create_report
from config import UPLOAD_DIR


def seed_data():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as cnt FROM users")
    count = cursor.fetchone()["cnt"]
    conn.close()

    if count > 0:
        return

    print("🌱 正在初始化种子数据...")

    admin = create_user("admin", "admin@example.com", "admin123", "admin")
    user1 = create_user("demo", "demo@example.com", "demo123", "user")
    print(f"  ✅ 创建用户: admin (admin123), demo (demo123)")

    sales_csv = os.path.join(UPLOAD_DIR, "seed_sales.csv")
    _create_seed_csv(sales_csv)
    ds1 = create_dataset(
        "销售数据", "2024年销售数据样本", "csv",
        sales_csv, 0, 0, "[]", admin["id"]
    )
    table_name = f"dataset_{ds1['id']}"
    row_count, col_count, columns_info = import_csv_to_table(sales_csv, table_name)
    _update_dataset(ds1["id"], row_count, col_count, columns_info)
    print(f"  ✅ 创建数据集: 销售数据 ({row_count} 行, {col_count} 列)")

    chart1_config = json.dumps({
        "type": "bar",
        "labelColumn": "product",
        "valueColumn": "amount",
        "title": "产品销售金额",
        "xLabel": "产品",
        "yLabel": "金额 (元)"
    })
    chart1 = create_chart(
        "产品销售金额柱状图", "各产品销售额对比", "bar",
        chart1_config, ds1["id"], None, admin["id"], True
    )

    chart2_config = json.dumps({
        "type": "pie",
        "labelColumn": "product",
        "valueColumn": "amount",
        "title": "产品销售占比",
        "xLabel": "",
        "yLabel": ""
    })
    chart2 = create_chart(
        "产品销售占比饼图", "各产品销售额占比", "pie",
        chart2_config, ds1["id"], None, admin["id"], True
    )

    chart3_config = json.dumps({
        "type": "line",
        "labelColumn": "product",
        "valueColumn": "amount",
        "title": "销售趋势",
        "xLabel": "产品",
        "yLabel": "金额 (元)"
    })
    chart3 = create_chart(
        "销售趋势折线图", "销售金额趋势", "line",
        chart3_config, ds1["id"], None, admin["id"], True
    )
    print(f"  ✅ 创建 3 个示例图表")

    report1 = create_report(
        "销售数据分析报告", "2024年销售数据综合分析",
        json.dumps({"summary": "本报告展示了2024年度销售数据概况，包含产品销售金额、占比和趋势分析。"}),
        [chart1["id"], chart2["id"], chart3["id"]],
        admin["id"], True
    )
    print(f"  ✅ 创建报表: 销售数据分析报告")
    print("🎉 种子数据初始化完成!")


def _create_seed_csv(filepath: str):
    data = [
        {"product": "笔记本电脑", "category": "电子产品", "amount": "45000", "quantity": "15", "region": "华东"},
        {"product": "智能手机", "category": "电子产品", "amount": "38000", "quantity": "25", "region": "华北"},
        {"product": "平板电脑", "category": "电子产品", "amount": "22000", "quantity": "12", "region": "华南"},
        {"product": "显示器", "category": "外设", "amount": "18000", "quantity": "20", "region": "华东"},
        {"product": "键盘", "category": "外设", "amount": "8500", "quantity": "50", "region": "华北"},
        {"product": "鼠标", "category": "外设", "amount": "6200", "quantity": "60", "region": "华南"},
        {"product": "耳机", "category": "音频", "amount": "12000", "quantity": "40", "region": "华东"},
        {"product": "音箱", "category": "音频", "amount": "9500", "quantity": "18", "region": "华北"},
        {"product": "打印机", "category": "办公设备", "amount": "15000", "quantity": "8", "region": "华南"},
        {"product": "投影仪", "category": "办公设备", "amount": "28000", "quantity": "5", "region": "华东"},
    ]
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)


def _update_dataset(dataset_id: int, row_count: int, col_count: int, columns_info: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE datasets SET row_count = ?, column_count = ?, columns_info = ? WHERE id = ?",
        (row_count, col_count, columns_info, dataset_id)
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    seed_data()