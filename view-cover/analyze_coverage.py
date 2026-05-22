# -*- coding: utf-8 -*-
"""
取样方式档案 - 测试用例覆盖分析报告生成器
"""

import pandas as pd
import json
import re
from datetime import datetime
from pathlib import Path

REQUIREMENT_TEST_POINTS = {
    "架构级": {
        "数据一致性": [
            {"id": "ARCH-001", "name": "编码唯一性", "desc": "编码在档案内全局唯一"},
            {"id": "ARCH-002", "name": "名称唯一性", "desc": "名称在档案内全局唯一"},
            {"id": "ARCH-003", "name": "区间连续性", "desc": "固定抽样/固定百分比起始/终止数量区间连续"},
            {"id": "ARCH-004", "name": "数据完整性", "desc": "取样方式与检验方案的引用关系完整性"},
        ],
        "系统集成": [
            {"id": "ARCH-005", "name": "检验方案集成", "desc": "取样方式在检验方案中的正确引用"},
            {"id": "ARCH-006", "name": "检验单集成", "desc": "取样方式在检验单中的正确引用"},
            {"id": "ARCH-007", "name": "样本数量计算", "desc": "样本数量计算准确性"},
            {"id": "ARCH-008", "name": "国标查表集成", "desc": "GB/T 2828.1-2012标准正确查表"},
        ],
    },
    "业务级": {
        "预置全检取样方式": [
            {"id": "BIZ-001", "name": "预置数据完整性", "desc": "编码0000、名称'全检'、取样类型'全检'、启用'是'"},
            {"id": "BIZ-002", "name": "预置数据保护", "desc": "禁止删除、禁止修改"},
            {"id": "BIZ-003", "name": "预置数据停用", "desc": "允许停用"},
        ],
        "关键字段-编码": [
            {"id": "BIZ-004", "name": "编码生成规则", "desc": "系统维护，0001开始，4位流水生成"},
            {"id": "BIZ-005", "name": "编码唯一性", "desc": "在当前档案内信息唯一"},
            {"id": "BIZ-006", "name": "编码不可修改", "desc": "保存后编码不可修改"},
        ],
        "关键字段-名称": [
            {"id": "BIZ-007", "name": "名称非空校验", "desc": "名称不能为空"},
            {"id": "BIZ-008", "name": "名称唯一性", "desc": "在当前档案内信息唯一"},
        ],
        "关键字段-取样类型": [
            {"id": "BIZ-009", "name": "取样类型非空", "desc": "取样类型不能为空"},
            {"id": "BIZ-010", "name": "取样类型枚举", "desc": "全检、固定抽样数抽样、固定百分比抽样、按国标抽样"},
            {"id": "BIZ-011", "name": "取样类型切换", "desc": "切换时表体字段动态显示/隐藏"},
        ],
        "关键字段-检验水平": [
            {"id": "BIZ-012", "name": "检验水平条件显示", "desc": "取样类型=按国标抽样时显示"},
            {"id": "BIZ-013", "name": "检验水平非空校验", "desc": "按国标抽样时不能为空"},
            {"id": "BIZ-014", "name": "检验水平枚举值", "desc": "一般I，一般II，一般III，特殊S-1，特殊S-2，特殊S-3，特殊S-4"},
            {"id": "BIZ-015", "name": "检验水平默认值", "desc": "默认为一般II"},
        ],
        "关键字段-AQL": [
            {"id": "BIZ-016", "name": "AQL条件显示", "desc": "取样类型=按国标抽样时显示"},
            {"id": "BIZ-017", "name": "AQL非空校验", "desc": "按国标抽样时不能为空"},
            {"id": "BIZ-018", "name": "AQL枚举值", "desc": "0.01~1000等26个值"},
            {"id": "BIZ-019", "name": "AQL精度", "desc": "3位精度，自动舍0"},
        ],
        "关键字段-严格度": [
            {"id": "BIZ-020", "name": "严格度条件显示", "desc": "取样类型=按国标抽样时显示"},
            {"id": "BIZ-021", "name": "严格度非空校验", "desc": "按国标抽样时不能为空"},
            {"id": "BIZ-022", "name": "严格度枚举值", "desc": "正常、加严、放宽"},
            {"id": "BIZ-023", "name": "严格度默认值", "desc": "默认为正常"},
        ],
        "表体字段-起始数量": [
            {"id": "BIZ-024", "name": "起始数量条件显示", "desc": "取样类型=固定抽样数/固定百分比时显示"},
            {"id": "BIZ-025", "name": "起始数量非空校验", "desc": "不能为空"},
            {"id": "BIZ-026", "name": "起始数量数据类型", "desc": "0及正整数"},
            {"id": "BIZ-027", "name": "起始数量首行默认", "desc": "首行自动生成起始数量为0"},
            {"id": "BIZ-028", "name": "起始数量首行保护", "desc": "首行禁止删除"},
            {"id": "BIZ-029", "name": "起始数量校验规则", "desc": "起始数量必须小于终止数量"},
        ],
        "表体字段-终止数量": [
            {"id": "BIZ-030", "name": "终止数量条件显示", "desc": "取样类型=固定抽样数/固定百分比时显示"},
            {"id": "BIZ-031", "name": "终止数量非空校验", "desc": "不能为空"},
            {"id": "BIZ-032", "name": "终止数量数据类型", "desc": "正整数"},
            {"id": "BIZ-033", "name": "终止数量首行默认", "desc": "首行自动生成终止数量为无穷大"},
            {"id": "BIZ-034", "name": "终止数量首行保护", "desc": "首行禁止删除"},
            {"id": "BIZ-035", "name": "终止数量校验规则", "desc": "终止数量必须大于起始数量"},
        ],
        "表体字段-样本个数": [
            {"id": "BIZ-036", "name": "样本个数条件显示", "desc": "取样类型=固定抽样数时显示"},
            {"id": "BIZ-037", "name": "样本个数非空校验", "desc": "不能为空"},
            {"id": "BIZ-038", "name": "样本个数数据类型", "desc": "正整数"},
        ],
        "表体字段-样本比例": [
            {"id": "BIZ-039", "name": "样本比例条件显示", "desc": "取样类型=固定百分比时显示"},
            {"id": "BIZ-040", "name": "样本比例非空校验", "desc": "不能为空"},
            {"id": "BIZ-041", "name": "样本比例数据类型", "desc": "百分数"},
        ],
        "表体字段-取整规则": [
            {"id": "BIZ-042", "name": "取整规则条件显示", "desc": "取样类型=固定百分比时显示"},
            {"id": "BIZ-043", "name": "取整规则枚举值", "desc": "向上取整、向下取整"},
            {"id": "BIZ-044", "name": "取整规则默认值", "desc": "默认为向上取整"},
        ],
        "表体字段-样本字码": [
            {"id": "BIZ-045", "name": "样本字码条件显示", "desc": "取样类型=按国标抽样时显示"},
            {"id": "BIZ-046", "name": "样本字码非空校验", "desc": "不能为空"},
            {"id": "BIZ-047", "name": "样本字码系统维护", "desc": "系统自动生成，用户不可修改"},
        ],
        "表体字段-Ac": [
            {"id": "BIZ-048", "name": "Ac条件显示", "desc": "固定抽样/固定百分比时显示"},
            {"id": "BIZ-049", "name": "Ac可空性", "desc": "可为空"},
            {"id": "BIZ-050", "name": "Ac数据类型", "desc": "0及正整数"},
            {"id": "BIZ-051", "name": "Ac校验规则", "desc": "Ac必须小于Re"},
            {"id": "BIZ-052", "name": "Ac批改支持", "desc": "支持批改"},
        ],
        "表体字段-Re": [
            {"id": "BIZ-053", "name": "Re条件显示", "desc": "固定抽样/固定百分比时显示"},
            {"id": "BIZ-054", "name": "Re可空性", "desc": "可为空"},
            {"id": "BIZ-055", "name": "Re数据类型", "desc": "正整数"},
            {"id": "BIZ-056", "name": "Re校验规则", "desc": "Re必须大于Ac"},
            {"id": "BIZ-057", "name": "Re批改支持", "desc": "支持批改"},
        ],
        "表体字段-目标样本合格率": [
            {"id": "BIZ-058", "name": "目标样本合格率条件显示", "desc": "取样类型=固定百分比时显示"},
            {"id": "BIZ-059", "name": "目标样本合格率可空性", "desc": "可为空"},
            {"id": "BIZ-060", "name": "目标样本合格率数据类型", "desc": "百分数"},
            {"id": "BIZ-061", "name": "目标样本合格率批改支持", "desc": "支持批改"},
        ],
        "业务规则-按国标抽样表体生成": [
            {"id": "BIZ-062", "name": "生成触发条件", "desc": "检验水平、AQL、严格度全部录入完成"},
            {"id": "BIZ-063", "name": "清空触发条件", "desc": "清除检验水平、AQL、严格度任一字段"},
            {"id": "BIZ-064", "name": "区间获取", "desc": "从报检区间与样本字码表获取区间"},
            {"id": "BIZ-065", "name": "最后一行处理", "desc": "最后一行上限转换为无穷大"},
            {"id": "BIZ-066", "name": "样本字码查找", "desc": "根据检验水平查找对应列"},
            {"id": "BIZ-067", "name": "Ac/Re查找", "desc": "结合严格度、AQL查一次抽样方案表"},
            {"id": "BIZ-068", "name": "箭头处理", "desc": "向下箭头取向下最后一行非箭头值"},
        ],
        "功能按钮": [
            {"id": "BIZ-069", "name": "新增功能", "desc": "支持新增取样方式"},
            {"id": "BIZ-070", "name": "删除功能", "desc": "支持删除取样方式（预置全检除外）"},
            {"id": "BIZ-071", "name": "导入功能", "desc": "支持批量导入取样方式数据"},
            {"id": "BIZ-072", "name": "导出功能", "desc": "支持导出取样方式数据"},
        ],
    },
    "性能/安全": {
        "性能要求": [
            {"id": "PERF-001", "name": "查询性能", "desc": "档案查询响应时间"},
            {"id": "PERF-002", "name": "保存性能", "desc": "新增/修改保存响应时间"},
            {"id": "PERF-003", "name": "国标查表性能", "desc": "按国标抽样时查表性能"},
            {"id": "PERF-004", "name": "并发性能", "desc": "多用户同时操作的性能"},
        ],
        "权限控制": [
            {"id": "PERF-005", "name": "功能权限", "desc": "查询、新增、修改、删除、导入、导出"},
            {"id": "PERF-006", "name": "默认权限", "desc": "质量主管角色默认具有全部权限"},
        ],
        "数据安全": [
            {"id": "PERF-007", "name": "预置数据保护", "desc": "防止预置全检数据被误删除/修改"},
            {"id": "PERF-008", "name": "操作日志", "desc": "记录新增、修改、删除操作日志"},
        ],
    },
    "ERP/MRP级": {
        "检验成本集成": [
            {"id": "ERP-001", "name": "成本计算", "desc": "不同取样方式的检验成本计算"},
            {"id": "ERP-002", "name": "成本对比", "desc": "全检vs抽检的成本对比分析"},
        ],
        "检验周期集成": [
            {"id": "ERP-003", "name": "周期计算", "desc": "不同取样方式的检验周期计算"},
            {"id": "ERP-004", "name": "MRP影响", "desc": "检验周期对MRP运算的影响"},
        ],
        "质量风险集成": [
            {"id": "ERP-005", "name": "风险评估", "desc": "不同取样方式的质量风险评估"},
            {"id": "ERP-006", "name": "风险平衡", "desc": "成本与风险的平衡分析"},
        ],
        "供应商管理集成": [
            {"id": "ERP-007", "name": "供应商分级", "desc": "不同等级供应商采用不同取样方式"},
            {"id": "ERP-008", "name": "免检机制", "desc": "优秀供应商的免检或放宽检验机制"},
        ],
    },
}

def load_test_cases(file_path):
    """加载测试用例"""
    df = pd.read_excel(file_path, sheet_name='Sheet1')
    df = df.dropna(how='all')
    df = df[df['测试模块'].notna() & (df['测试模块'] != '测试模块')]
    
    test_cases = []
    for idx, row in df.iterrows():
        test_cases.append({
            'id': f'TC-{len(test_cases)+1:03d}',
            'module': str(row.iloc[0]) if pd.notna(row.iloc[0]) else '',
            'scene': str(row.iloc[1]) if pd.notna(row.iloc[1]) else '',
            'sample_type': str(row.iloc[2]) if pd.notna(row.iloc[2]) else '',
            'name': str(row.iloc[3]) if pd.notna(row.iloc[3]) else '',
            'precondition': str(row.iloc[4]) if pd.notna(row.iloc[4]) else '',
            'steps': str(row.iloc[5]) if pd.notna(row.iloc[5]) else '',
            'expected': str(row.iloc[6]) if pd.notna(row.iloc[6]) else '',
            'priority': str(row.iloc[7]) if pd.notna(row.iloc[7]) else '',
            'remark': str(row.iloc[8]) if pd.notna(row.iloc[8]) else '',
        })
    return test_cases

def match_test_point(test_point, test_cases):
    """匹配测试点与测试用例"""
    keywords_map = {
        '编码唯一性': ['编码', '唯一', '重复'],
        '名称唯一性': ['名称', '唯一', '重复'],
        '区间连续性': ['区间', '连续', '起始', '终止'],
        '预置数据完整性': ['预置', '0000', '全检'],
        '预置数据保护': ['预置', '禁止', '删除', '修改'],
        '预置数据停用': ['预置', '停用', '启用'],
        '编码生成规则': ['编码', '自动生成', '流水'],
        '编码不可修改': ['编码', '修改', '只读'],
        '名称非空校验': ['名称', '非空', '必填'],
        '取样类型非空': ['取样类型', '非空'],
        '取样类型枚举': ['取样类型', '全检', '固定抽样', '固定百分比', '国标'],
        '取样类型切换': ['取样类型', '切换', '动态', '显示', '隐藏'],
        '检验水平条件显示': ['检验水平', '显示', '国标'],
        '检验水平非空校验': ['检验水平', '非空'],
        '检验水平枚举值': ['检验水平', '一般', '特殊'],
        '检验水平默认值': ['检验水平', '默认', '一般II'],
        'AQL条件显示': ['AQL', '显示', '国标'],
        'AQL非空校验': ['AQL', '非空'],
        'AQL枚举值': ['AQL', '枚举', '1.0'],
        'AQL精度': ['AQL', '精度'],
        '严格度条件显示': ['严格度', '显示', '国标'],
        '严格度非空校验': ['严格度', '非空'],
        '严格度枚举值': ['严格度', '正常', '加严', '放宽'],
        '严格度默认值': ['严格度', '默认', '正常'],
        '起始数量条件显示': ['起始数量', '显示'],
        '起始数量非空校验': ['起始数量', '非空'],
        '起始数量数据类型': ['起始数量', '整数'],
        '起始数量首行默认': ['起始数量', '首行', '默认', '0'],
        '起始数量首行保护': ['起始数量', '首行', '删除'],
        '起始数量校验规则': ['起始数量', '终止数量', '小于', '大于'],
        '终止数量条件显示': ['终止数量', '显示'],
        '终止数量非空校验': ['终止数量', '非空'],
        '终止数量数据类型': ['终止数量', '整数'],
        '终止数量首行默认': ['终止数量', '首行', '空', '无穷'],
        '终止数量首行保护': ['终止数量', '首行', '删除'],
        '终止数量校验规则': ['终止数量', '起始数量', '大于'],
        '样本个数条件显示': ['样本个数', '显示', '固定抽样'],
        '样本个数非空校验': ['样本个数', '非空'],
        '样本个数数据类型': ['样本个数', '整数'],
        '样本比例条件显示': ['样本比例', '显示', '固定百分比'],
        '样本比例非空校验': ['样本比例', '非空'],
        '样本比例数据类型': ['样本比例', '百分数'],
        '取整规则条件显示': ['取整规则', '显示'],
        '取整规则枚举值': ['取整规则', '向上', '向下'],
        '取整规则默认值': ['取整规则', '默认', '向上'],
        '样本字码条件显示': ['样本字码', '显示', '国标'],
        '样本字码非空校验': ['样本字码', '非空'],
        '样本字码系统维护': ['样本字码', '自动', '只读', '系统'],
        'Ac条件显示': ['Ac', '显示'],
        'Ac可空性': ['Ac', '可空'],
        'Ac数据类型': ['Ac', '整数'],
        'Ac校验规则': ['Ac', 'Re', '小于'],
        'Ac批改支持': ['Ac', '批改', '批量'],
        'Re条件显示': ['Re', '显示'],
        'Re可空性': ['Re', '可空'],
        'Re数据类型': ['Re', '整数'],
        'Re校验规则': ['Re', 'Ac', '大于'],
        'Re批改支持': ['Re', '批改', '批量'],
        '目标样本合格率条件显示': ['目标样本合格率', '显示'],
        '目标样本合格率可空性': ['目标样本合格率', '可空'],
        '目标样本合格率数据类型': ['目标样本合格率', '百分数'],
        '目标样本合格率批改支持': ['目标样本合格率', '批改', '批量'],
        '生成触发条件': ['生成', '触发', '检验水平', 'AQL', '严格度'],
        '清空触发条件': ['清空', '触发'],
        '区间获取': ['区间', '获取', '国标'],
        '最后一行处理': ['最后一行', '无穷', '空'],
        '样本字码查找': ['样本字码', '查找', '国标'],
        'Ac/Re查找': ['Ac', 'Re', '查找', '国标'],
        '箭头处理': ['箭头', '国标'],
        '新增功能': ['新增'],
        '删除功能': ['删除'],
        '导入功能': ['导入'],
        '导出功能': ['导出'],
        '查询性能': ['查询', '性能'],
        '保存性能': ['保存', '性能'],
        '国标查表性能': ['国标', '查表', '性能'],
        '并发性能': ['并发', '性能'],
        '功能权限': ['权限', '操作'],
        '默认权限': ['权限', '默认', '质量主管'],
        '操作日志': ['日志'],
        '成本计算': ['成本', '计算'],
        '成本对比': ['成本', '对比'],
        '周期计算': ['周期', '计算'],
        'MRP影响': ['MRP', '影响'],
        '风险评估': ['风险', '评估'],
        '风险平衡': ['风险', '平衡'],
        '供应商分级': ['供应商', '分级'],
        '免检机制': ['免检', '放宽'],
        '检验方案集成': ['检验方案', '集成', '引用'],
        '检验单集成': ['检验单', '集成', '引用'],
        '样本数量计算': ['样本数量', '计算', '样本量'],
        '国标查表集成': ['国标', '查表'],
        '数据完整性': ['数据完整性', '引用关系'],
    }
    
    keywords = keywords_map.get(test_point['name'], [test_point['name']])
    matched_cases = []
    match_type = 'uncovered'
    
    for tc in test_cases:
        tc_content = f"{tc['name']} {tc['expected']} {tc['steps']} {tc['scene']} {tc['sample_type']}"
        match_count = sum(1 for kw in keywords if kw in tc_content)
        
        if match_count >= 2:
            matched_cases.append(tc)
            if match_count >= len(keywords) * 0.5:
                match_type = 'covered'
            else:
                if match_type != 'covered':
                    match_type = 'partial'
        elif match_count == 1:
            if match_type == 'uncovered':
                match_type = 'partial'
            matched_cases.append(tc)
    
    return match_type, matched_cases

def analyze_coverage(test_cases):
    """执行覆盖分析"""
    results = {'covered': [], 'partial': [], 'uncovered': [], 'extra': []}
    matched_tc_ids = set()
    
    for level, categories in REQUIREMENT_TEST_POINTS.items():
        for category, test_points in categories.items():
            for tp in test_points:
                match_type, matched_cases = match_test_point(tp, test_cases)
                tp_result = {
                    'id': tp['id'],
                    'name': tp['name'],
                    'desc': tp['desc'],
                    'level': level,
                    'category': category,
                    'matched_cases': [tc['id'] for tc in matched_cases],
                }
                results[match_type].append(tp_result)
                for tc in matched_cases:
                    matched_tc_ids.add(tc['id'])
    
    for tc in test_cases:
        if tc['id'] not in matched_tc_ids:
            results['extra'].append({
                'id': tc['id'],
                'name': tc['name'],
                'scene': tc['scene'],
                'sample_type': tc['sample_type'],
            })
    
    return results

def analyze_blackbox_methods(test_cases):
    """黑盒测试方法分析"""
    methods = {
        'equivalence_partition': {'name': '等价类划分', 'score': 0, 'covered': [], 'missing': []},
        'boundary_analysis': {'name': '边界值分析', 'score': 0, 'covered': [], 'missing': []},
        'decision_table': {'name': '判定表覆盖', 'score': 0, 'covered': [], 'missing': []},
        'state_transition': {'name': '状态迁移覆盖', 'score': 0, 'covered': [], 'missing': []},
        'error_guessing': {'name': '错误推测', 'score': 0, 'covered': [], 'missing': []},
    }
    
    for tc in test_cases:
        tc_content = f"{tc['name']} {tc['scene']} {tc['expected']} {tc['steps']}"
        
        if any(kw in tc_content for kw in ['边界', '最小', '最大', '首行', '末行', '最后一行', '起始', '终止', '0', '空']):
            methods['boundary_analysis']['covered'].append(tc['id'])
        
        if any(kw in tc_content for kw in ['枚举', '类型', '全检', '固定抽样', '固定百分比', '国标', '正常', '加严', '放宽']):
            methods['equivalence_partition']['covered'].append(tc['id'])
        
        if any(kw in tc_content for kw in ['联动', '条件', '触发', '组合', 'Ac', 'Re', '检验水平', 'AQL', '严格度']):
            methods['decision_table']['covered'].append(tc['id'])
        
        if any(kw in tc_content for kw in ['状态', '启用', '停用', '切换', '草稿', '预置']):
            methods['state_transition']['covered'].append(tc['id'])
        
        if any(kw in tc_content for kw in ['非法', '错误', '异常', '禁止', '拦截', '报错', '失败', '溢出']):
            methods['error_guessing']['covered'].append(tc['id'])
    
    total_tcs = len(test_cases)
    for method in methods.values():
        if total_tcs > 0:
            method['score'] = round(len(method['covered']) / total_tcs * 100)
    
    methods['boundary_analysis']['missing'] = [
        '固定百分比样本比例边界值测试（0%、100%）',
        'AQL边界值测试（最小值0.01、最大值1000）',
        '检验数量边界值测试（样本数大于报检数量）',
    ]
    methods['equivalence_partition']['missing'] = [
        '检验水平特殊检验等级完整覆盖（S-1、S-2、S-3、S-4）',
        '严格度三种状态完整覆盖（正常、加严、放宽）',
    ]
    methods['state_transition']['missing'] = [
        '被引用状态下的操作限制测试',
        '解除引用后状态恢复测试',
    ]
    methods['error_guessing']['missing'] = [
        '区间重叠场景测试',
        '区间空隙场景测试',
        '并发操作冲突测试',
    ]
    methods['decision_table']['missing'] = [
        '检验水平+AQL+严格度全组合测试',
        '国标箭头处理全场景测试',
    ]
    
    return methods

def identify_redundant_cases(test_cases):
    """识别冗余用例"""
    redundant = []
    seen_names = {}
    
    for tc in test_cases:
        name = tc['name']
        if name in seen_names and name:
            redundant.append({
                'type': '同名用例',
                'cases': [seen_names[name], tc['id']],
                'desc': f"用例 '{name}' 存在重复",
                'suggestion': '建议合并或区分命名',
            })
        else:
            seen_names[name] = tc['id']
    
    boundary_cases = [tc for tc in test_cases if '边界' in tc['scene'] or '边界' in tc['name']]
    if len(boundary_cases) > 3:
        redundant.append({
            'type': '边界值分散',
            'cases': [tc['id'] for tc in boundary_cases],
            'desc': f"边界值测试分散在 {len(boundary_cases)} 个用例中",
            'suggestion': '建议按字段归类，减少用例数量',
        })
    
    return redundant

def identify_missing_scenarios(coverage_results, methods):
    """识别缺失测试场景"""
    missing = {'high': [], 'medium': [], 'low': []}
    
    for tp in coverage_results['uncovered']:
        priority = 'high'
        if 'ERP' in tp['id'] or 'PERF' in tp['id']:
            priority = 'low'
        elif '可空' in tp['name'] or '精度' in tp['name']:
            priority = 'medium'
        
        missing[priority].append({
            'id': tp['id'],
            'name': tp['name'],
            'desc': tp['desc'],
            'level': tp['level'],
            'category': tp['category'],
            'methods': ['等价类划分', '边界值分析'],
        })
    
    for method_key, method in methods.items():
        for miss in method['missing']:
            missing['medium'].append({
                'id': f'MISS-{method_key[:3].upper()}-{len(missing["medium"])+1}',
                'name': miss,
                'desc': f'{method["name"]}方法缺失场景',
                'level': '黑盒测试',
                'category': method['name'],
                'methods': [method['name']],
            })
    
    return missing

def calculate_quality_score(coverage_results, methods):
    """计算质量评分"""
    total = len(coverage_results['covered']) + len(coverage_results['partial']) + len(coverage_results['uncovered'])
    covered = len(coverage_results['covered']) + len(coverage_results['partial']) * 0.5
    coverage_rate = (covered / total * 100) if total > 0 else 0
    
    method_scores = [m['score'] for m in methods.values()]
    avg_method_score = sum(method_scores) / len(method_scores) if method_scores else 0
    overall_score = coverage_rate * 0.6 + avg_method_score * 0.4
    
    if overall_score >= 85:
        grade = 'A'
    elif overall_score >= 70:
        grade = 'B'
    elif overall_score >= 60:
        grade = 'C'
    else:
        grade = 'D'
    
    return {'coverage_rate': round(coverage_rate, 1), 'method_avg': round(avg_method_score, 1), 'overall': round(overall_score, 1), 'grade': grade}

def generate_html_report(coverage_results, methods, redundant, missing, quality, test_cases, output_path):
    """生成HTML报告"""
    total = len(coverage_results['covered']) + len(coverage_results['partial']) + len(coverage_results['uncovered'])
    date_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>取样方式档案 - 测试覆盖分析报告</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Microsoft YaHei', 'Segoe UI', Tahoma, sans-serif; background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); min-height: 100vh; color: #e0e0e0; padding: 20px; }}
        .container {{ max-width: 1400px; margin: 0 auto; }}
        h1 {{ text-align: center; color: #00d4ff; margin-bottom: 10px; font-size: 2.2em; text-shadow: 0 0 20px rgba(0, 212, 255, 0.5); }}
        .subtitle {{ text-align: center; color: #888; margin-bottom: 30px; font-size: 1.1em; }}
        .stats-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-bottom: 30px; }}
        .stat-card {{ background: rgba(255, 255, 255, 0.05); border-radius: 15px; padding: 25px; text-align: center; border: 1px solid rgba(255, 255, 255, 0.1); backdrop-filter: blur(10px); transition: transform 0.3s, box-shadow 0.3s; }}
        .stat-card:hover {{ transform: translateY(-5px); box-shadow: 0 10px 30px rgba(0, 212, 255, 0.2); }}
        .stat-card.covered {{ border-color: #00ff88; }}
        .stat-card.uncovered {{ border-color: #ff4757; }}
        .stat-card.extra {{ border-color: #ffa502; }}
        .stat-card.total {{ border-color: #00d4ff; }}
        .stat-card.quality {{ border-color: #ff6b9d; }}
        .stat-number {{ font-size: 3em; font-weight: bold; margin-bottom: 10px; }}
        .stat-card.covered .stat-number {{ color: #00ff88; }}
        .stat-card.uncovered .stat-number {{ color: #ff4757; }}
        .stat-card.extra .stat-number {{ color: #ffa502; }}
        .stat-card.total .stat-number {{ color: #00d4ff; }}
        .stat-card.quality .stat-number {{ color: #ff6b9d; }}
        .stat-label {{ font-size: 1.1em; color: #aaa; }}
        .coverage-bar {{ background: rgba(255, 255, 255, 0.1); border-radius: 10px; height: 30px; margin: 20px 0; overflow: hidden; }}
        .coverage-fill {{ height: 100%; background: linear-gradient(90deg, #00ff88, #00d4ff); border-radius: 10px; display: flex; align-items: center; justify-content: flex-end; padding-right: 15px; font-weight: bold; color: #1a1a2e; }}
        .section {{ background: rgba(255, 255, 255, 0.05); border-radius: 15px; padding: 25px; margin-bottom: 25px; border: 1px solid rgba(255, 255, 255, 0.1); }}
        .section-title {{ font-size: 1.5em; color: #00d4ff; margin-bottom: 20px; display: flex; align-items: center; gap: 10px; }}
        .section-title::before {{ content: ''; width: 5px; height: 30px; background: linear-gradient(180deg, #00d4ff, #00ff88); border-radius: 3px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
        th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid rgba(255, 255, 255, 0.1); }}
        th {{ background: rgba(0, 212, 255, 0.2); color: #00d4ff; font-weight: 600; }}
        tr:hover {{ background: rgba(255, 255, 255, 0.05); }}
        .tag {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.85em; font-weight: 500; margin: 2px; }}
        .tag.covered {{ background: rgba(0, 255, 136, 0.2); color: #00ff88; }}
        .tag.uncovered {{ background: rgba(255, 71, 87, 0.2); color: #ff4757; }}
        .tag.partial {{ background: rgba(255, 165, 2, 0.2); color: #ffa502; }}
        .tag.extra {{ background: rgba(138, 43, 226, 0.2); color: #b56cff; }}
        .tag.redundant {{ background: rgba(255, 107, 157, 0.2); color: #ff6b9d; }}
        .tag.missing {{ background: rgba(255, 193, 7, 0.2); color: #ffc107; }}
        .chart-container {{ display: grid; grid-template-columns: 1fr 1fr; gap: 30px; margin-bottom: 30px; }}
        .chart-box {{ background: rgba(0, 0, 0, 0.3); border-radius: 10px; padding: 20px; }}
        .chart-title {{ text-align: center; color: #00d4ff; margin-bottom: 15px; font-size: 1.1em; }}
        .issue-card {{ background: rgba(0, 0, 0, 0.3); border-radius: 10px; padding: 15px; margin-bottom: 10px; border-left: 4px solid; }}
        .issue-card.critical {{ border-left-color: #ff4757; }}
        .issue-card.major {{ border-left-color: #ffa502; }}
        .issue-card.minor {{ border-left-color: #00d4ff; }}
        .issue-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
        .issue-title {{ font-weight: 600; color: #fff; }}
        .issue-severity {{ padding: 2px 10px; border-radius: 10px; font-size: 0.8em; }}
        .issue-severity.critical {{ background: rgba(255, 71, 87, 0.3); color: #ff4757; }}
        .issue-severity.major {{ background: rgba(255, 165, 2, 0.3); color: #ffa502; }}
        .issue-severity.minor {{ background: rgba(0, 212, 255, 0.3); color: #00d4ff; }}
        .issue-desc {{ color: #aaa; font-size: 0.9em; margin-bottom: 10px; }}
        .issue-suggestion {{ background: rgba(0, 255, 136, 0.1); padding: 10px; border-radius: 5px; font-size: 0.9em; color: #00ff88; }}
        .method-badge {{ display: inline-block; padding: 3px 10px; border-radius: 15px; font-size: 0.8em; margin-right: 5px; margin-bottom: 5px; }}
        .method-badge.equivalence {{ background: rgba(0, 212, 255, 0.3); color: #00d4ff; }}
        .method-badge.boundary {{ background: rgba(0, 255, 136, 0.3); color: #00ff88; }}
        .method-badge.decision {{ background: rgba(255, 165, 2, 0.3); color: #ffa502; }}
        .method-badge.state {{ background: rgba(138, 43, 226, 0.3); color: #b56cff; }}
        .method-badge.error {{ background: rgba(255, 71, 87, 0.3); color: #ff4757; }}
        .summary-box {{ background: linear-gradient(135deg, rgba(0, 212, 255, 0.1), rgba(0, 255, 136, 0.1)); border-radius: 15px; padding: 25px; margin-bottom: 30px; border: 1px solid rgba(0, 212, 255, 0.3); }}
        .summary-title {{ color: #00d4ff; font-size: 1.3em; margin-bottom: 15px; }}
        .summary-content {{ line-height: 1.8; color: #ccc; }}
        .highlight {{ color: #00ff88; font-weight: 600; }}
        .warning {{ color: #ffa502; font-weight: 600; }}
        .danger {{ color: #ff4757; font-weight: 600; }}
        .pink {{ color: #ff6b9d; font-weight: 600; }}
        .quality-score {{ display: flex; align-items: center; gap: 20px; padding: 20px; background: rgba(0, 0, 0, 0.3); border-radius: 10px; margin-bottom: 20px; }}
        .score-circle {{ width: 120px; height: 120px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 2.5em; font-weight: bold; border: 5px solid; }}
        .score-circle.good {{ border-color: #00ff88; color: #00ff88; background: rgba(0, 255, 136, 0.1); }}
        .score-circle.medium {{ border-color: #ffa502; color: #ffa502; background: rgba(255, 165, 2, 0.1); }}
        .score-circle.poor {{ border-color: #ff4757; color: #ff4757; background: rgba(255, 71, 87, 0.1); }}
        .score-details {{ flex: 1; }}
        .score-item {{ display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.1); }}
        .score-item:last-child {{ border-bottom: none; }}
        .legend {{ display: flex; gap: 20px; justify-content: center; margin-bottom: 20px; flex-wrap: wrap; }}
        .legend-item {{ display: flex; align-items: center; gap: 8px; }}
        .legend-color {{ width: 20px; height: 20px; border-radius: 4px; }}
        .legend-color.covered {{ background: #00ff88; }}
        .legend-color.uncovered {{ background: #ff4757; }}
        .legend-color.partial {{ background: #ffa502; }}
        .legend-color.extra {{ background: #b56cff; }}
        .legend-color.redundant {{ background: #ff6b9d; }}
        @media (max-width: 768px) {{ .stats-grid {{ grid-template-columns: repeat(2, 1fr); }} .chart-container {{ grid-template-columns: 1fr; }} }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 取样方式档案</h1>
        <p class="subtitle">测试用例覆盖分析报告 | 生成时间: {date_str}</p>
        
        <div class="stats-grid">
            <div class="stat-card total">
                <div class="stat-number">{total}</div>
                <div class="stat-label">需求测试点总数</div>
            </div>
            <div class="stat-card covered">
                <div class="stat-number">{len(coverage_results['covered'])}</div>
                <div class="stat-label">已覆盖</div>
            </div>
            <div class="stat-card uncovered">
                <div class="stat-number">{len(coverage_results['uncovered'])}</div>
                <div class="stat-label">未覆盖</div>
            </div>
            <div class="stat-card quality">
                <div class="stat-number">{quality['grade']}</div>
                <div class="stat-label">用例质量评级</div>
            </div>
        </div>
        
        <div class="coverage-bar">
            <div class="coverage-fill" style="width: {quality['coverage_rate']}%;">{quality['coverage_rate']}%</div>
        </div>
        
        <div class="legend">
            <div class="legend-item"><div class="legend-color covered"></div><span>已覆盖</span></div>
            <div class="legend-item"><div class="legend-color partial"></div><span>部分覆盖</span></div>
            <div class="legend-item"><div class="legend-color uncovered"></div><span>未覆盖</span></div>
            <div class="legend-item"><div class="legend-color extra"></div><span>额外覆盖</span></div>
        </div>
        
        <div class="section">
            <h2 class="section-title">📋 分析摘要</h2>
            <div class="summary-box">
                <div class="summary-title">主要发现</div>
                <div class="summary-content">
                    <p>• 需求测试点总数：<span class="highlight">{total}</span> 个，其中已覆盖 <span class="highlight">{len(coverage_results['covered'])}</span> 个，部分覆盖 <span class="warning">{len(coverage_results['partial'])}</span> 个，未覆盖 <span class="danger">{len(coverage_results['uncovered'])}</span> 个</p>
                    <p>• 总体覆盖率为 <span class="highlight">{quality['coverage_rate']}%</span>，质量评级为 <span class="pink">{quality['grade']}级</span></p>
                    <p>• 测试用例共 <span class="highlight">{len(test_cases)}</span> 条，额外覆盖 <span class="warning">{len(coverage_results['extra'])}</span> 条超出需求范围</p>
                    <p>• 黑盒测试方法平均得分 <span class="highlight">{quality['method_avg']}分</span></p>
                    <p>• 发现 <span class="warning">{len(redundant)}</span> 处冗余用例，建议优化</p>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2 class="section-title">🔍 黑盒测试方法分析</h2>
            <div class="quality-score">
                <div class="score-circle {'good' if quality['overall'] >= 70 else 'medium' if quality['overall'] >= 60 else 'poor'}">{quality['overall']}</div>
                <div class="score-details">
                    <div class="score-item"><span>覆盖率得分</span><span>{quality['coverage_rate']}分</span></div>
                    <div class="score-item"><span>方法平均分</span><span>{quality['method_avg']}分</span></div>
                    <div class="score-item"><span>综合得分</span><span>{quality['overall']}分</span></div>
                    <div class="score-item"><span>质量评级</span><span>{quality['grade']}级</span></div>
                </div>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>测试方法</th>
                        <th>得分</th>
                        <th>覆盖用例数</th>
                        <th>状态</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td>等价类划分</td><td>{methods['equivalence_partition']['score']}分</td><td>{len(methods['equivalence_partition']['covered'])}</td><td><span class="tag {'covered' if methods['equivalence_partition']['score'] >= 70 else 'partial' if methods['equivalence_partition']['score'] >= 50 else 'uncovered'}">{'良好' if methods['equivalence_partition']['score'] >= 70 else '一般' if methods['equivalence_partition']['score'] >= 50 else '不足'}</span></td></tr>
                    <tr><td>边界值分析</td><td>{methods['boundary_analysis']['score']}分</td><td>{len(methods['boundary_analysis']['covered'])}</td><td><span class="tag {'covered' if methods['boundary_analysis']['score'] >= 70 else 'partial' if methods['boundary_analysis']['score'] >= 50 else 'uncovered'}">{'良好' if methods['boundary_analysis']['score'] >= 70 else '一般' if methods['boundary_analysis']['score'] >= 50 else '不足'}</span></td></tr>
                    <tr><td>判定表覆盖</td><td>{methods['decision_table']['score']}分</td><td>{len(methods['decision_table']['covered'])}</td><td><span class="tag {'covered' if methods['decision_table']['score'] >= 70 else 'partial' if methods['decision_table']['score'] >= 50 else 'uncovered'}">{'良好' if methods['decision_table']['score'] >= 70 else '一般' if methods['decision_table']['score'] >= 50 else '不足'}</span></td></tr>
                    <tr><td>状态迁移覆盖</td><td>{methods['state_transition']['score']}分</td><td>{len(methods['state_transition']['covered'])}</td><td><span class="tag {'covered' if methods['state_transition']['score'] >= 70 else 'partial' if methods['state_transition']['score'] >= 50 else 'uncovered'}">{'良好' if methods['state_transition']['score'] >= 70 else '一般' if methods['state_transition']['score'] >= 50 else '不足'}</span></td></tr>
                    <tr><td>错误推测</td><td>{methods['error_guessing']['score']}分</td><td>{len(methods['error_guessing']['covered'])}</td><td><span class="tag {'covered' if methods['error_guessing']['score'] >= 70 else 'partial' if methods['error_guessing']['score'] >= 50 else 'uncovered'}">{'良好' if methods['error_guessing']['score'] >= 70 else '一般' if methods['error_guessing']['score'] >= 50 else '不足'}</span></td></tr>
                </tbody>
            </table>
        </div>
        
        <div class="section">
            <h2 class="section-title">❌ 缺失测试场景</h2>
'''
    
    if missing['high']:
        html += '<h3 style="color: #ff4757; margin-bottom: 15px;">🔴 高优先级</h3>'
        for item in missing['high'][:10]:
            method_badges = ' '.join([f'<span class="method-badge">{m}</span>' for m in item['methods']])
            html += f'''<div class="issue-card critical">
                <div class="issue-header"><span class="issue-title">{item['id']}: {item['name']}</span><span class="issue-severity critical">高优先级</span></div>
                <div class="issue-desc">{item['desc']}</div>
                <div>{method_badges}</div>
            </div>'''
    
    if missing['medium']:
        html += '<h3 style="color: #ffa502; margin-bottom: 15px; margin-top: 20px;">🟡 中优先级</h3>'
        for item in missing['medium'][:10]:
            html += f'''<div class="issue-card major">
                <div class="issue-header"><span class="issue-title">{item['id']}: {item['name']}</span><span class="issue-severity major">中优先级</span></div>
                <div class="issue-desc">{item['desc']}</div>
            </div>'''
    
    html += '''
        </div>
        
        <div class="section">
            <h2 class="section-title">⚠️ 冗余用例分析</h2>
'''
    
    if redundant:
        for r in redundant:
            html += f'''<div class="issue-card major">
                <div class="issue-header"><span class="issue-title">{r['type']}</span><span class="tag redundant">冗余</span></div>
                <div class="issue-desc">{r['desc']}</div>
                <div class="issue-suggestion">💡 建议：{r['suggestion']}</div>
            </div>'''
    else:
        html += '<p style="color: #00ff88;">✅ 未发现明显冗余用例</p>'
    
    html += '''
        </div>
        
        <div class="section">
            <h2 class="section-title">❌ 未覆盖的需求测试点</h2>
            <table>
                <thead><tr><th>ID</th><th>名称</th><th>层级</th><th>分类</th><th>描述</th></tr></thead>
                <tbody>
'''
    
    for tp in coverage_results['uncovered'][:20]:
        html += f'<tr><td>{tp["id"]}</td><td>{tp["name"]}</td><td>{tp["level"]}</td><td>{tp["category"]}</td><td>{tp["desc"]}</td></tr>'
    
    html += '''
                </tbody>
            </table>
        </div>
        
        <div class="section">
            <h2 class="section-title">✅ 已覆盖的需求测试点</h2>
            <table>
                <thead><tr><th>ID</th><th>名称</th><th>层级</th><th>分类</th><th>匹配用例</th></tr></thead>
                <tbody>
'''
    
    for tp in coverage_results['covered'][:20]:
        html += f'<tr><td>{tp["id"]}</td><td>{tp["name"]}</td><td>{tp["level"]}</td><td>{tp["category"]}</td><td>{", ".join(tp["matched_cases"])}</td></tr>'
    
    html += f'''
                </tbody>
            </table>
        </div>
        
        <div class="section">
            <h2 class="section-title">➕ 测试用例额外覆盖的内容</h2>
            <p style="margin-bottom: 15px; color: #888;">以下测试用例超出了需求文档范围，属于额外测试：</p>
            <table>
                <thead><tr><th>用例ID</th><th>测试点名称</th><th>场景</th><th>取样类型</th></tr></thead>
                <tbody>
'''
    
    for tc in coverage_results['extra']:
        html += f'<tr><td>{tc["id"]}</td><td>{tc["name"]}</td><td>{tc["scene"]}</td><td>{tc["sample_type"]}</td></tr>'
    
    html += '''
                </tbody>
            </table>
        </div>
        
        <div class="section">
            <h2 class="section-title">💡 综合改进建议</h2>
            <div class="issue-card critical">
                <div class="issue-header"><span class="issue-title">补充缺失的高优先级测试场景</span><span class="issue-severity critical">高优先级</span></div>
                <div class="issue-suggestion">建议优先补充未覆盖的业务级测试点，特别是国标抽样相关的测试场景</div>
            </div>
            <div class="issue-card major">
                <div class="issue-header"><span class="issue-title">完善边界值测试</span><span class="issue-severity major">中优先级</span></div>
                <div class="issue-suggestion">补充AQL、检验水平等关键字段的边界值测试用例</div>
            </div>
            <div class="issue-card minor">
                <div class="issue-header"><span class="issue-title">增加状态迁移测试</span><span class="issue-severity minor">低优先级</span></div>
                <div class="issue-suggestion">完善启用/停用状态切换和引用状态相关的测试用例</div>
            </div>
        </div>
        
        <p style="text-align: center; color: #666; margin-top: 30px;">本报告由测试用例覆盖分析工具自动生成</p>
    </div>
    
    <script>
        // 图表初始化
        const ctx = document.createElement('canvas');
    </script>
</body>
</html>
'''
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

def generate_md_report(coverage_results, methods, redundant, missing, quality, test_cases, output_path):
    """生成Markdown报告"""
    total = len(coverage_results['covered']) + len(coverage_results['partial']) + len(coverage_results['uncovered'])
    date_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    md = f'''# 取样方式档案 - 测试覆盖分析报告

> 生成时间: {date_str}

---

## 📊 覆盖率统计

| 指标 | 数量 |
|------|------|
| 需求测试点总数 | **{total}** |
| 已覆盖 | **{len(coverage_results['covered'])}** |
| 部分覆盖 | **{len(coverage_results['partial'])}** |
| 未覆盖 | **{len(coverage_results['uncovered'])}** |
| 测试用例额外内容 | **{len(coverage_results['extra'])}** |
| **总体覆盖率** | **{quality['coverage_rate']}%** |

### 覆盖率进度
{'█' * int(quality['coverage_rate'] / 5)}{'░' * (20 - int(quality['coverage_rate'] / 5))} {quality['coverage_rate']}%

---

## 📋 分析摘要

- 需求测试点总数：**{total}** 个
- 已覆盖：**{len(coverage_results['covered'])}** 个
- 部分覆盖：**{len(coverage_results['partial'])}** 个
- 未覆盖：**{len(coverage_results['uncovered'])}** 个
- 测试用例总数：**{len(test_cases)}** 条
- 质量评级：**{quality['grade']}级**（综合得分：{quality['overall']}分）

---

## 🔍 黑盒测试方法分析

### 质量评分

| 测试方法 | 评分 | 覆盖用例数 | 状态 |
|---------|------|-----------|------|
| 等价类划分 | {methods['equivalence_partition']['score']}分 | {len(methods['equivalence_partition']['covered'])} | {'良好' if methods['equivalence_partition']['score'] >= 70 else '一般' if methods['equivalence_partition']['score'] >= 50 else '不足'} |
| 边界值分析 | {methods['boundary_analysis']['score']}分 | {len(methods['boundary_analysis']['covered'])} | {'良好' if methods['boundary_analysis']['score'] >= 70 else '一般' if methods['boundary_analysis']['score'] >= 50 else '不足'} |
| 判定表覆盖 | {methods['decision_table']['score']}分 | {len(methods['decision_table']['covered'])} | {'良好' if methods['decision_table']['score'] >= 70 else '一般' if methods['decision_table']['score'] >= 50 else '不足'} |
| 状态迁移覆盖 | {methods['state_transition']['score']}分 | {len(methods['state_transition']['covered'])} | {'良好' if methods['state_transition']['score'] >= 70 else '一般' if methods['state_transition']['score'] >= 50 else '不足'} |
| 错误推测 | {methods['error_guessing']['score']}分 | {len(methods['error_guessing']['covered'])} | {'良好' if methods['error_guessing']['score'] >= 70 else '一般' if methods['error_guessing']['score'] >= 50 else '不足'} |

---

## ⚠️ 冗余用例分析

'''
    
    if redundant:
        for r in redundant:
            md += f'''### {r['type']}
- **涉及用例**: {', '.join(r['cases'])}
- **分析**: {r['desc']}
- **优化建议**: {r['suggestion']}

'''
    else:
        md += '✅ 未发现明显冗余用例\n\n'
    
    md += '''---

## ❌ 缺失测试场景

### 🔴 高优先级

'''
    
    for item in missing['high'][:10]:
        md += f'''- **{item['id']}**: {item['name']}
  - 描述: {item['desc']}
  - 层级: {item['level']} / {item['category']}

'''
    
    md += '''### 🟡 中优先级

'''
    
    for item in missing['medium'][:10]:
        md += f'''- **{item['id']}**: {item['name']}
  - 描述: {item['desc']}

'''
    
    md += '''---

## ❌ 未覆盖的需求测试点

'''
    
    for tp in coverage_results['uncovered']:
        md += f'- [{tp["id"]}] **{tp["name"]}** - {tp["desc"]} ({tp["level"]}/{tp["category"]})\n'
    
    md += '''

---

## ✅ 已覆盖的需求测试点

'''
    
    for tp in coverage_results['covered']:
        md += f'- [{tp["id"]}] **{tp["name"]}** - 匹配用例: {", ".join(tp["matched_cases"])}\n'
    
    md += '''

---

## ➕ 测试用例额外覆盖的内容

'''
    
    for tc in coverage_results['extra']:
        md += f'- [{tc["id"]}] {tc["name"]} ({tc["scene"]})\n'
    
    md += '''

---

## 💡 综合改进建议

### 📌 用例优化建议（冗余处理）
- 合并或区分重复的测试用例
- 按字段归类边界值测试用例

### 🔴 高优先级 - 建议补充
- 补充未覆盖的业务级测试点
- 完善国标抽样相关的测试场景

### 🟡 中优先级 - 建议考虑
- 补充边界值测试用例
- 完善状态迁移测试

### 🔵 低优先级 - 可延后
- 性能测试用例
- ERP/MRP集成测试

---

*本报告由测试用例覆盖分析工具自动生成*
'''
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(md)

def generate_json_data(coverage_results, methods, redundant, missing, quality, test_cases, output_path):
    """生成JSON数据文件"""
    data = {
        'summary': {
            'total_requirements': len(coverage_results['covered']) + len(coverage_results['partial']) + len(coverage_results['uncovered']),
            'covered_count': len(coverage_results['covered']),
            'partial_count': len(coverage_results['partial']),
            'uncovered_count': len(coverage_results['uncovered']),
            'extra_count': len(coverage_results['extra']),
            'total_test_cases': len(test_cases),
            'coverage_rate': f"{quality['coverage_rate']}%",
            'quality_grade': quality['grade'],
            'overall_score': quality['overall'],
        },
        'method_scores': {
            'equivalence_partition': methods['equivalence_partition']['score'],
            'boundary_analysis': methods['boundary_analysis']['score'],
            'decision_table': methods['decision_table']['score'],
            'state_transition': methods['state_transition']['score'],
            'error_guessing': methods['error_guessing']['score'],
        },
        'covered_points': coverage_results['covered'],
        'partial_points': coverage_results['partial'],
        'uncovered_points': coverage_results['uncovered'],
        'extra_cases': coverage_results['extra'],
        'redundant_cases': redundant,
        'missing_scenarios': missing,
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def main():
    """主函数"""
    base_dir = Path(__file__).parent
    input_file = base_dir / 'input' / '取样方式档案测试用例.xlsx'
    output_dir = base_dir / 'output'
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("取样方式档案 - 测试用例覆盖分析报告生成器")
    print("=" * 60)
    
    print("\n[1/6] 加载测试用例...")
    test_cases = load_test_cases(input_file)
    print(f"  ✓ 成功加载 {len(test_cases)} 条测试用例")
    
    print("\n[2/6] 执行覆盖匹配分析...")
    coverage_results = analyze_coverage(test_cases)
    print(f"  ✓ 已覆盖: {len(coverage_results['covered'])}")
    print(f"  ✓ 部分覆盖: {len(coverage_results['partial'])}")
    print(f"  ✓ 未覆盖: {len(coverage_results['uncovered'])}")
    print(f"  ✓ 额外覆盖: {len(coverage_results['extra'])}")
    
    print("\n[3/6] 执行黑盒测试方法分析...")
    methods = analyze_blackbox_methods(test_cases)
    for key, method in methods.items():
        print(f"  ✓ {method['name']}: {method['score']}分")
    
    print("\n[4/6] 识别冗余用例...")
    redundant = identify_redundant_cases(test_cases)
    print(f"  ✓ 发现 {len(redundant)} 处冗余")
    
    print("\n[5/6] 识别缺失测试场景...")
    missing = identify_missing_scenarios(coverage_results, methods)
    print(f"  ✓ 高优先级: {len(missing['high'])} 项")
    print(f"  ✓ 中优先级: {len(missing['medium'])} 项")
    print(f"  ✓ 低优先级: {len(missing['low'])} 项")
    
    print("\n[6/6] 计算质量评分...")
    quality = calculate_quality_score(coverage_results, methods)
    print(f"  ✓ 覆盖率: {quality['coverage_rate']}%")
    print(f"  ✓ 方法平均分: {quality['method_avg']}分")
    print(f"  ✓ 综合得分: {quality['overall']}分")
    print(f"  ✓ 质量评级: {quality['grade']}级")
    
    print("\n" + "=" * 60)
    print("生成报告文件...")
    print("=" * 60)
    
    html_path = output_dir / '取样方式档案_覆盖分析报告.html'
    md_path = output_dir / '取样方式档案_覆盖分析报告.md'
    json_path = output_dir / '取样方式档案_覆盖分析数据.json'
    
    print(f"\n[HTML] {html_path}")
    generate_html_report(coverage_results, methods, redundant, missing, quality, test_cases, html_path)
    
    print(f"[MD] {md_path}")
    generate_md_report(coverage_results, methods, redundant, missing, quality, test_cases, md_path)
    
    print(f"[JSON] {json_path}")
    generate_json_data(coverage_results, methods, redundant, missing, quality, test_cases, json_path)
    
    print("\n" + "=" * 60)
    print("✅ 报告生成完成！")
    print("=" * 60)
    print(f"\n📊 覆盖率: {quality['coverage_rate']}%")
    print(f"📝 质量评级: {quality['grade']}级")
    print(f"\n📁 报告文件:")
    print(f"   - {html_path}")
    print(f"   - {md_path}")
    print(f"   - {json_path}")

if __name__ == '__main__':
    main()
