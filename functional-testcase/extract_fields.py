import PyPDF2
import re

pdf_path = '/Users/mei/Documents/trae_projects/需求文件/工序汇报单需求.pdf'
with open(pdf_path, 'rb') as file:
    pdf_reader = PyPDF2.PdfReader(file)
    
    # 读取第12-22页获取完整的关键字段信息
    full_text = ""
    for i in range(11, 23):  # 页码从0开始
        if i < len(pdf_reader.pages):
            text = pdf_reader.pages[i].extract_text()
            full_text += text + "\n"
    
    # 找到3.3.1.3部分
    start_idx = full_text.find('3.3.1.3')
    end_idx = full_text.find('3.3.1.4')
    if end_idx == -1:
        end_idx = full_text.find('3.3.2')
    
    section_text = full_text[start_idx:end_idx]
    
    # 保存完整内容到文件供查看
    with open('/Users/mei/Documents/trae_projects/3.3.1.3_section.txt', 'w', encoding='utf-8') as f:
        f.write(section_text)
    
    print("3.3.1.3部分内容已保存到 3.3.1.3_section.txt")
    print(f"内容长度: {len(section_text)} 字符")
