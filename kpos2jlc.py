# -*- coding: utf-8 -*-
"""
一个用于将 KiCad 生成的坐标 (POS) CSV 文件转换为 JLCPCB 兼容格式的 Python 脚本。

此脚本会执行以下操作:
1. 从命令行接收一个 KiCad 坐标 CSV 文件作为输入。
2. 将 KiCad 的列名和值映射到 JLCPCB 要求的格式。
3. 生成一个新的坐标 CSV 文件，采用 `UTF-8 with BOM` 编码以兼容 Excel。
4. 在控制台打印一份简明的转换报告。
"""
import csv
import os
import sys

'''
KiCad POS CSV Header:
"Ref","Val","Package","PosX","PosY","Rot","Side"

JLC POS CSV Header:
"Designator", "Footprint", "Mid X", "Mid Y", "Layer", "Rotation", "Comment"

Mapping:
KiCad               JLC
"Ref"          ->  "Designator"
"Package"      ->  "Footprint"
"PosX"         ->  "Mid X"
"PosY"         ->  "Mid Y"
"Side"         ->  "Layer"
"Rot"          ->  "Rotation"
"Val"          ->  "Comment"

Value Mapping for "Side" field:
"top"          ->  "T"
"bottom"       ->  "B"
'''

# --- 全局配置 ---

# 定义输出的 JLC 坐标文件的表头。
JLC_HEADER = ["Designator", "Footprint", "Mid X", "Mid Y", "Layer", "Rotation", "Comment"]

# 定义从 KiCad 坐标列名到 JLC 坐标列名的映射关系。
COLUMN_MAPPING = {
    "Ref": "Designator",
    "Package": "Footprint",
    "PosX": "Mid X",
    "PosY": "Mid Y",
    "Rot": "Rotation",
    "Val": "Comment"
}

# 定义输入 KiCad 坐标文件中必须存在的列。
MANDATORY_COLUMNS = ["Ref", "Package", "PosX", "PosY", "Rot", "Side"]


def convert_pos(kicad_pos_filename, jlc_pos_filename):
    """
    执行坐标文件的核心转换逻辑。

    Args:
        kicad_pos_filename (str): 输入的 KiCad 坐标文件路径。
        jlc_pos_filename (str): 输出的 JLC 坐标文件路径。
    """
    # 检查输入文件是否存在
    if not os.path.exists(kicad_pos_filename):
        print(f"错误: 输入文件 '{kicad_pos_filename}' 不存在。 ולא קיים")
        sys.exit(1)

    jlc_pos_data = []
    total_rows = 0

    # 使用 'utf-8' 编码读取源文件
    with open(kicad_pos_filename, mode='r', encoding='utf-8') as infile:
        # KiCad 的坐标文件通常包含注释行，我们需要跳过它们
        # 找到第一个非注释行（不以'#'开头）作为表头
        header_line = ""
        data_lines = []
        lines = infile.readlines()
        for i, line in enumerate(lines):
            if not line.strip().startswith('#'):
                header_line = line
                #剩下的行作为数据行
                data_lines = lines[i+1:]
                break
        
        if not header_line:
            print(f"错误: 在 '{kicad_pos_filename}' 中找不到有效的CSV表头。")
            sys.exit(1)
            
        # csv.reader需要一个可迭代对象，所以我们将header和data_lines结合起来
        reader = csv.DictReader([header_line] + data_lines)
        
        # 验证输入文件是否包含所有必需的列
        kicad_header = reader.fieldnames or []
        missing_cols = [col for col in MANDATORY_COLUMNS if col not in kicad_header]
        if missing_cols:
            print(f"错误: 输入文件 '{kicad_pos_filename}' 缺少以下必需的列: {', '.join(missing_cols)}")
            sys.exit(1)

        # 逐行处理坐标数据
        for row in reader:
            total_rows += 1

            # 根据 COLUMN_MAPPING 创建新的行数据
            new_row = {jlc_col: row.get(kicad_col, "") for kicad_col, jlc_col in COLUMN_MAPPING.items()}
            
            # 特殊处理 "Side" -> "Layer" 的值映射
            side = row.get("Side", "").strip().lower()
            if side == "top":
                new_row["Layer"] = "T"
            elif side == "bottom":
                new_row["Layer"] = "B"
            else:
                new_row["Layer"] = side # 如果不是 top/bottom，保留原值
                print(f"警告: 未知的 Side 值 '{side}' 在行 {total_rows} 中。")

            jlc_pos_data.append(new_row)

    # 使用 'utf-8-sig' 编码写入 JLC 坐标文件
    with open(jlc_pos_filename, mode='w', newline='', encoding='utf-8-sig') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=JLC_HEADER)
        writer.writeheader()
        writer.writerows(jlc_pos_data)

    # --- 打印最终报告 ---
    print("\n--- 坐标文件转换报告 ---")
    print(f"输入文件: {kicad_pos_filename}")
    print(f"总计读取行数: {total_rows}")
    print(f"成功写入的行数: {len(jlc_pos_data)}")
    print("\n" + "-" * 20)
    print(f"转换成功！ JLC 坐标文件已保存为:")
    print(f"-> {jlc_pos_filename}")
    print("-------------------------")


if __name__ == "__main__":
    # --- 主执行块 ---
    # 检查命令行参数是否正确
    if len(sys.argv) != 2:
        # 如果参数不正确，打印用法说明并退出
        print(f"用法: python3 {os.path.basename(__file__)} <KiCad_POS_文件.csv>")
        sys.exit(1)

    # 从命令行获取输入文件名
    kicad_filename = sys.argv[1]
    
    # 根据输入文件名自动生成输出文件名
    base_name, ext = os.path.splitext(kicad_filename)
    jlc_filename = f"{base_name}-JLC{ext}"

    # 调用主转换函数
    convert_pos(kicad_filename, jlc_filename)