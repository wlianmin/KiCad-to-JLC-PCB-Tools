# -*- coding: utf-8 -*-
"""
一个用于将 KiCad 生成的 BOM (物料清单) CSV 文件转换为 JLCPCB 兼容格式的 Python 脚本。

此脚本会执行以下操作:
1. 从命令行接收一个 KiCad BOM CSV 文件作为输入。
2. 根据预设的排除规则 (例如，标记为 "DNP" 的元件) 过滤掉不需要的行。
3. 将 KiCad 的列名映射到 JLCPCB 要求的列名。
4. 生成一个新的 BOM CSV 文件，采用 `UTF-8 with BOM` 编码以兼容 Excel。
5. 在控制台打印一份详细的转换报告，包括被排除的元件列表。
"""
import csv
import os
import sys

'''
KiCad BOM CSV Header:
"Reference","Qty","Value","DNP","Exclude from BOM","Exclude from Board","Footprint","MPN","LCN","Desc","VDR"

JLC BOM CSV Header:
"Comment","Description","Designator","Footprint","Quantity","嘉立创编号","MPN","VDR"

Mapping:
KiCad               JLC
"Desc"          ->  "Comment"
"Value"         ->  "Description"
"Reference"     ->  "Designator"
"Footprint"     ->  "Footprint"
"Qty"           ->  "Quantity"
"LCN"           ->  "嘉立创编号"
"MPN"           ->  "MPN"
"VDR"           ->  "VDR"

'''
# --- 全局配置 ---

# 定义 KiCad BOM 中用于判断是否排除元件的列名。
# 如果这些列中的任何一列包含任何非空字符串，该元件行将被从最终的 BOM 中排除。
EXCLUSION_COLUMNS = ["DNP", "Exclude from BOM", "Exclude from Board"]

# 定义输出的 JLC BOM 文件的表头。
# 注意：此顺序是为 JLCPCB 的系统优化的，请勿随意更改。
JLC_HEADER = ["Comment", "Description", "Designator", "Footprint", "Quantity", "嘉立创编号", "MPN", "VDR"]

# 定义从 KiCad BOM 列名到 JLC BOM 列名的映射关系。
# "KiCad 列名": "JLC 列名"
COLUMN_MAPPING = {
    "Value": "Comment",
    "Desc": "Description",
    "Reference": "Designator",
    "Footprint": "Footprint",
    "Qty": "Quantity",
    "LCN": "嘉立创编号",
    "MPN": "MPN",
    "VDR": "VDR"
}

# 定义输入 KiCad BOM 中必须存在的列。
# 如果缺少任何一列，脚本将报错并退出，以防止生成不完整的 BOM。
MANDATORY_COLUMNS = ["Reference", "Value", "Footprint"]


def convert_bom(kicad_bom_filename, jlc_bom_filename):
    """
    执行 BOM 文件的核心转换逻辑。

    Args:
        kicad_bom_filename (str): 输入的 KiCad BOM 文件路径。
        jlc_bom_filename (str): 输出的 JLC BOM 文件路径。
    """
    # 检查输入文件是否存在
    if not os.path.exists(kicad_bom_filename):
        print(f"错误: 输入文件 '{kicad_bom_filename}' 不存在。")
        sys.exit(1)

    jlc_bom_data = []
    excluded_items_details = []
    total_rows = 0

    # 使用 'utf-8' 编码读取源文件
    with open(kicad_bom_filename, mode='r', encoding='utf-8') as infile:
        reader = csv.DictReader(infile)
        
        # 验证输入文件是否包含所有必需的列
        kicad_header = reader.fieldnames or []
        missing_cols = [col for col in MANDATORY_COLUMNS if col not in kicad_header]
        if missing_cols:
            print(f"错误: 输入文件 '{kicad_bom_filename}' 缺少以下必需的列: {', '.join(missing_cols)}")
            sys.exit(1)

        # 逐行处理 BOM 数据
        for row in reader:
            total_rows += 1
            
            # 检查是否需要排除该行
            exclusion_reason = None
            for col in EXCLUSION_COLUMNS:
                if row.get(col, "").strip():  # 如果排除列中有任何非空内容
                    exclusion_reason = f"列 '{col}' 的值为 '{row[col]}'"
                    break
            
            if exclusion_reason:
                excluded_items_details.append({"Reference": row.get("Reference", "N/A"), "Reason": exclusion_reason})
                continue

            # 根据 COLUMN_MAPPING 创建新的行数据
            new_row = {jlc_col: row.get(kicad_col, "") for kicad_col, jlc_col in COLUMN_MAPPING.items()}
            jlc_bom_data.append(new_row)

    # 使用 'utf-8-sig' 编码写入 JLC BOM 文件，以确保 Excel 正确显示中文字符
    with open(jlc_bom_filename, mode='w', newline='', encoding='utf-8-sig') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=JLC_HEADER)
        writer.writeheader()
        writer.writerows(jlc_bom_data)

    # --- 打印最终报告 ---
    print("\n--- BOM 转换报告 ---")
    print(f"输入文件: {kicad_bom_filename}")
    print(f"总计读取行数: {total_rows}")
    print(f"成功写入的行数: {len(jlc_bom_data)}")
    print(f"被排除的行数: {len(excluded_items_details)}")
    
    if excluded_items_details:
        print("\n被排除的项目详情:")
        for item in excluded_items_details:
            print(f"  - 元件: {item['Reference']:<15} 原因: {item['Reason']}")

    print("\n" + "-" * 20)
    print(f"转换成功！ JLC BOM 文件已保存为:")
    print(f"-> {jlc_bom_filename}")
    print("----------------------")


if __name__ == "__main__":
    # --- 主执行块 ---
    # 检查命令行参数是否正确
    if len(sys.argv) != 2:
        # 如果参数不正确，打印用法说明并退出
        print(f"用法: python3 {os.path.basename(__file__)} <KiCad_BOM_文件.csv>")
        sys.exit(1)

    # 从命令行获取输入文件名
    kicad_filename = sys.argv[1]
    
    # 根据输入文件名自动生成输出文件名
    # 例如: "my_bom.csv" -> "my_bom-JLC.csv"
    base_name, ext = os.path.splitext(kicad_filename)
    jlc_filename = f"{base_name}-JLC{ext}"

    # 调用主转换函数
    convert_bom(kicad_filename, jlc_filename)