import pandas as pd
import json
import re
from datetime import datetime
from pathlib import Path

class TestCoverageAnalyzer:
    def __init__(self, requirement_file, testcase_file):
        self.requirement_file = requirement_file
        self.testcase_file = testcase_file
        self.requirement_points = []
        self.testcases = []
        self.coverage_results = []
        
    def parse_requirement_doc(self):
        with open(self.requirement_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        current_category = ''
        current_subcategory = ''
        
        for line in lines:
            if line.startswith('### 架构级'):
                current_category = '架构级'
                current_subcategory = ''
            elif line.startswith('### 业务级'):
                current_category = '业务级'
                current_subcategory = ''
            elif line.startswith('### 性能/安全'):
                current_category = '性能/安全'
                current_subcategory = ''
            elif line.startswith('### ERP/MRP级'):
                current_category = 'ERP/MRP级'
                current_subcategory = ''
            elif line.startswith('#### '):
                current_subcategory = line.replace('#### ', '').strip()
            elif line.strip().startswith('- [ ]'):
                point_text = line.replace('- [ ]', '').strip()
                point_name = point_text.split('：')[0].replace('**', '').strip()
                point_desc = point_text.split('：')[1].strip() if '：' in point_text else ''
                
                self.requirement_points.append({
                    'category': current_category,
                    'subcategory': current_subcategory,
                    'name': point_name,
                    'description': point_desc,
                    'full_text': point_text,
                    'covered': False,
                    'coverage_type': '未覆盖',
                    'matched_cases': []
                })
        
        return self.requirement_points
    
    def parse_testcase_excel(self):
        excel_data = pd.read_excel(self.testcase_file, sheet_name=None)
        
        for sheet_name, df in excel_data.items():
            df = df.dropna(how='all')
            
            for idx, row in df.iterrows():
                if pd.isna(row.get('测试模块')) or row.get('测试模块') == '测试模块':
                    continue
                    
                testcase = {
                    'module': row.get('测试模块', ''),
                    'scenario': row.get('场景', ''),
                    'sampling_type': row.get('取样类型', ''),
                    'testpoint': row.get('测试点/场景描述', ''),
                    'precondition': row.get('前置条件', ''),
                    'steps': row.get('测试步骤', ''),
                    'expected': row.get('预期结果 (重点关注动态字段与逻辑)', ''),
                    'priority': row.get('优先级', ''),
                    'remark': row.get('备注', '')
                }
                
                if testcase['testpoint']:
                    self.testcases.append(testcase)
        
        return self.testcases
    
    def match_coverage(self):
        for req_point in self.requirement_points:
            matched_cases = []
            keywords = self._extract_keywords(req_point['name'] + ' ' + req_point['description'])
            
            for testcase in self.testcases:
                testcase_keywords = self._extract_keywords(
                    testcase['testpoint'] + ' ' + testcase['steps'] + ' ' + testcase['expected']
                )
                
                overlap = len(set(keywords) & set(testcase_keywords))
                if overlap >= 2:
                    matched_cases.append({
                        'testpoint': testcase['testpoint'],
                        'overlap': overlap,
                        'module': testcase['module']
                    })
            
            if len(matched_cases) > 0:
                req_point['covered'] = True
                req_point['matched_cases'] = matched_cases
                
                if len(matched_cases) == 1:
                    req_point['coverage_type'] = '已覆盖'
                else:
                    req_point['coverage_type'] = '部分覆盖'
        
        return self.coverage_results
    
    def _extract_keywords(self, text):
        keywords = []
        important_keywords = [
            '编码', '名称', '唯一性', '非空', '校验', '验证', '删除', '修改', '新增',
            '启用', '停用', '禁用', '状态', '切换', '预置', '保护', '权限', '导入', '导出',
            '区间', '连续', '重叠', '空隙', '起始', '终止', '数量', '样本', '比例',
            '取整', '向上', '向下', 'Ac', 'Re', '接收', '拒收', '合格率',
            '国标', 'AQL', '检验水平', '严格度', '字码', '箭头',
            '全检', '固定抽样', '固定百分比', '按国标', '生成', '自动',
            '清空', '联动', '显示', '隐藏', '字段', '表体', '表头',
            '边界', '默认', '枚举', '类型', '切换', '脏数据', '清理',
            '引用', '检验方案', '检验单', '计算', '成本', '周期', 'MRP',
            '风险', '供应商', '免检', '放宽', '加严', '正常',
            '批量', '溢出', '非法', '合法', '模板', '失败', 'Excel'
        ]
        
        for keyword in important_keywords:
            if keyword in text:
                keywords.append(keyword)
        
        return keywords
    
    def analyze_blackbox_methods(self):
        method_analysis = {
            'equivalence_partition': {
                'name': '等价类划分',
                'score': 0,
                'valid_classes': [],
                'invalid_classes': [],
                'coverage': []
            },
            'boundary_analysis': {
                'name': '边界值分析',
                'score': 0,
                'boundaries': [],
                'coverage': []
            },
            'decision_table': {
                'name': '判定表覆盖',
                'score': 0,
                'rules': [],
                'coverage': []
            },
            'state_transition': {
                'name': '状态迁移覆盖',
                'score': 0,
                'states': [],
                'coverage': []
            },
            'error_guessing': {
                'name': '错误推测',
                'score': 0,
                'risks': [],
                'coverage': []
            }
        }
        
        eq_valid = ['全检', '固定抽样数', '固定百分比', '按国标抽样']
        eq_invalid = ['空值', '非法类型']
        
        for eq in eq_valid:
            covered = any(eq in tc['sampling_type'] or eq in tc['testpoint'] for tc in self.testcases)
            method_analysis['equivalence_partition']['valid_classes'].append({
                'class': eq,
                'covered': covered
            })
        
        for eq in eq_invalid:
            covered = any(eq in tc['testpoint'] for tc in self.testcases)
            method_analysis['equivalence_partition']['invalid_classes'].append({
                'class': eq,
                'covered': covered
            })
        
        valid_covered = sum(1 for c in method_analysis['equivalence_partition']['valid_classes'] if c['covered'])
        invalid_covered = sum(1 for c in method_analysis['equivalence_partition']['invalid_classes'] if c['covered'])
        method_analysis['equivalence_partition']['score'] = int((valid_covered / len(eq_valid)) * 70 + (invalid_covered / len(eq_invalid)) * 30)
        
        boundaries = [
            {'name': '起始数量最小值(0)', 'covered': False},
            {'name': '起始数量最小值-1', 'covered': False},
            {'name': '终止数量最大值(无穷大)', 'covered': False},
            {'name': '区间边界(重叠)', 'covered': False},
            {'name': '区间边界(空隙)', 'covered': False},
            {'name': '样本个数溢出', 'covered': False},
            {'name': 'Ac/Re边界(Ac=0)', 'covered': False},
            {'name': 'Ac/Re边界(Ac>=Re)', 'covered': False}
        ]
        
        for boundary in boundaries:
            if any(boundary['name'].split('(')[0] in tc['testpoint'] for tc in self.testcases):
                boundary['covered'] = True
        
        method_analysis['boundary_analysis']['boundaries'] = boundaries
        boundary_covered = sum(1 for b in boundaries if b['covered'])
        method_analysis['boundary_analysis']['score'] = int((boundary_covered / len(boundaries)) * 100)
        
        decision_rules = [
            {'rule': '区间重叠判定', 'covered': False},
            {'rule': '区间空隙判定', 'covered': False},
            {'rule': 'Ac<Re判定', 'covered': False},
            {'rule': '样本量>报检量判定', 'covered': False}
        ]
        
        for rule in decision_rules:
            if any(rule['rule'].split('判定')[0] in tc['testpoint'] for tc in self.testcases):
                rule['covered'] = True
        
        method_analysis['decision_table']['rules'] = decision_rules
        rule_covered = sum(1 for r in decision_rules if r['covered'])
        method_analysis['decision_table']['score'] = int((rule_covered / len(decision_rules)) * 100)
        
        states = [
            {'state': '草稿状态', 'covered': False},
            {'state': '启用状态', 'covered': False},
            {'state': '禁用状态', 'covered': False},
            {'state': '被引用状态', 'covered': False},
            {'state': '预置状态', 'covered': False}
        ]
        
        for state in states:
            if any(state['state'] in tc['testpoint'] or state['state'] in str(tc['steps']) for tc in self.testcases):
                state['covered'] = True
        
        method_analysis['state_transition']['states'] = states
        state_covered = sum(1 for s in states if s['covered'])
        method_analysis['state_transition']['score'] = int((state_covered / len(states)) * 100)
        
        risks = [
            {'risk': '国标查表准确性', 'covered': False},
            {'risk': '区间重叠/空隙', 'covered': False},
            {'risk': '固定百分比取整', 'covered': False},
            {'risk': '预置全检误操作', 'covered': False},
            {'risk': 'Ac/Re设置不合理', 'covered': False},
            {'risk': '国标标准升级', 'covered': False}
        ]
        
        for risk in risks:
            if any(risk['risk'] in tc['testpoint'] for tc in self.testcases):
                risk['covered'] = True
        
        method_analysis['error_guessing']['risks'] = risks
        risk_covered = sum(1 for r in risks if r['covered'])
        method_analysis['error_guessing']['score'] = int((risk_covered / len(risks)) * 100)
        
        return method_analysis
    
    def identify_redundant_cases(self):
        redundant = []
        
        testpoint_count = {}
        for tc in self.testcases:
            tp = tc['testpoint']
            if tp in testpoint_count:
                testpoint_count[tp].append(tc)
            else:
                testpoint_count[tp] = [tc]
        
        for tp, cases in testpoint_count.items():
            if len(cases) > 1:
                redundant.append({
                    'type': '功能重复',
                    'testpoint': tp,
                    'count': len(cases),
                    'cases': [c['module'] for c in cases]
                })
        
        return redundant
    
    def identify_missing_scenarios(self):
        missing = []
        
        for req_point in self.requirement_points:
            if not req_point['covered']:
                missing.append({
                    'category': req_point['category'],
                    'subcategory': req_point['subcategory'],
                    'testpoint': req_point['name'],
                    'description': req_point['description'],
                    'priority': self._determine_priority(req_point)
                })
        
        return sorted(missing, key=lambda x: x['priority'], reverse=True)
    
    def _determine_priority(self, req_point):
        high_keywords = ['唯一性', '非空', '校验', '删除', '保护', '权限', '国标', '计算']
        medium_keywords = ['默认', '显示', '联动', '切换', '清空']
        
        text = req_point['name'] + req_point['description']
        
        for keyword in high_keywords:
            if keyword in text:
                return '高'
        
        for keyword in medium_keywords:
            if keyword in text:
                return '中'
        
        return '低'
    
    def generate_improvement_suggestions(self):
        suggestions = []
        
        missing_scenarios = self.identify_missing_scenarios()
        
        high_priority = [m for m in missing_scenarios if m['priority'] == '高']
        if high_priority:
            suggestions.append({
                'priority': 'P0',
                'category': '高优先级缺失场景',
                'suggestions': [f"补充【{m['testpoint']}】测试用例" for m in high_priority[:5]],
                'count': len(high_priority)
            })
        
        method_analysis = self.analyze_blackbox_methods()
        
        if method_analysis['state_transition']['score'] < 60:
            suggestions.append({
                'priority': 'P1',
                'category': '状态迁移测试不足',
                'suggestions': ['补充状态机各状态的测试', '补充状态迁移路径的测试'],
                'count': 1
            })
        
        if method_analysis['error_guessing']['score'] < 60:
            suggestions.append({
                'priority': 'P1',
                'category': '错误推测测试不足',
                'suggestions': ['补充风险场景的测试用例', '补充异常场景的测试'],
                'count': 1
            })
        
        medium_priority = [m for m in missing_scenarios if m['priority'] == '中']
        if medium_priority:
            suggestions.append({
                'priority': 'P2',
                'category': '中优先级缺失场景',
                'suggestions': [f"补充【{m['testpoint']}】测试用例" for m in medium_priority[:3]],
                'count': len(medium_priority)
            })
        
        return suggestions
    
    def calculate_quality_grade(self, method_analysis):
        scores = [
            method_analysis['equivalence_partition']['score'],
            method_analysis['boundary_analysis']['score'],
            method_analysis['decision_table']['score'],
            method_analysis['state_transition']['score'],
            method_analysis['error_guessing']['score']
        ]
        avg_score = sum(scores) / len(scores)
        
        if avg_score >= 85:
            return 'A'
        elif avg_score >= 70:
            return 'B'
        elif avg_score >= 60:
            return 'C'
        else:
            return 'D'
    
    def generate_report(self):
        self.parse_requirement_doc()
        self.parse_testcase_excel()
        self.match_coverage()
        
        total = len(self.requirement_points)
        covered = sum(1 for p in self.requirement_points if p['covered'])
        uncovered = total - covered
        
        method_analysis = self.analyze_blackbox_methods()
        quality_grade = self.calculate_quality_grade(method_analysis)
        
        report_data = {
            'summary': {
                'total_requirements': total,
                'covered_count': covered,
                'uncovered_count': uncovered,
                'coverage_rate': f"{int(covered/total*100)}%",
                'quality_grade': quality_grade,
                'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            },
            'method_scores': {
                'equivalence_partition': method_analysis['equivalence_partition']['score'],
                'boundary_analysis': method_analysis['boundary_analysis']['score'],
                'decision_table': method_analysis['decision_table']['score'],
                'state_transition': method_analysis['state_transition']['score'],
                'error_guessing': method_analysis['error_guessing']['score']
            },
            'method_analysis': method_analysis,
            'requirement_points': self.requirement_points,
            'testcases': self.testcases,
            'redundant_cases': self.identify_redundant_cases(),
            'missing_scenarios': self.identify_missing_scenarios(),
            'improvement_suggestions': self.generate_improvement_suggestions()
        }
        
        return report_data
    
    def generate_html_report(self, report_data, output_file):
        html_template = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>取样方式档案 - 测试用例覆盖分析报告</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.7.0/dist/chart.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Microsoft YaHei', 'Segoe UI', Tahoma, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 32px;
            margin-bottom: 10px;
        }
        
        .header .subtitle {
            font-size: 16px;
            opacity: 0.9;
        }
        
        .content {
            padding: 40px;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        
        .stat-card {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            transition: transform 0.3s;
        }
        
        .stat-card:hover {
            transform: translateY(-5px);
        }
        
        .stat-card .number {
            font-size: 48px;
            font-weight: bold;
            margin-bottom: 10px;
        }
        
        .stat-card .label {
            font-size: 16px;
            color: #666;
        }
        
        .stat-card.total .number { color: #667eea; }
        .stat-card.covered .number { color: #10b981; }
        .stat-card.uncovered .number { color: #ef4444; }
        .stat-card.grade .number { color: #f59e0b; }
        
        .progress-section {
            margin-bottom: 40px;
        }
        
        .progress-bar {
            height: 30px;
            background: #e5e7eb;
            border-radius: 15px;
            overflow: hidden;
            margin: 20px 0;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #10b981 0%, #34d399 100%);
            transition: width 0.5s;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }
        
        .section {
            margin-bottom: 40px;
        }
        
        .section h2 {
            font-size: 24px;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
            color: #1f2937;
        }
        
        .section h3 {
            font-size: 20px;
            margin: 20px 0 15px 0;
            color: #374151;
        }
        
        .method-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }
        
        .method-card {
            background: white;
            border: 2px solid #e5e7eb;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
        }
        
        .method-card .score {
            font-size: 36px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .method-card .name {
            font-size: 14px;
            color: #666;
        }
        
        .table-container {
            overflow-x: auto;
            margin: 20px 0;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        th {
            background: #667eea;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }
        
        td {
            padding: 12px 15px;
            border-bottom: 1px solid #e5e7eb;
        }
        
        tr:hover {
            background: #f9fafb;
        }
        
        .badge {
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
        }
        
        .badge-covered { background: #d1fae5; color: #065f46; }
        .badge-uncovered { background: #fee2e2; color: #991b1b; }
        .badge-partial { background: #fef3c7; color: #92400e; }
        .badge-high { background: #fee2e2; color: #991b1b; }
        .badge-medium { background: #fef3c7; color: #92400e; }
        .badge-low { background: #d1fae5; color: #065f46; }
        
        .suggestion-item {
            background: #f9fafb;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
        }
        
        .chart-container {
            position: relative;
            height: 400px;
            margin: 30px 0;
        }
        
        .footer {
            background: #f9fafb;
            padding: 20px 40px;
            text-align: center;
            color: #666;
            border-top: 1px solid #e5e7eb;
        }
        
        .analysis-summary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
        }
        
        .analysis-summary h3 {
            color: white;
            margin-bottom: 15px;
        }
        
        .analysis-summary ul {
            list-style: none;
            padding: 0;
        }
        
        .analysis-summary li {
            padding: 8px 0;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }
        
        .analysis-summary li:last-child {
            border-bottom: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 取样方式档案 - 测试用例覆盖分析报告</h1>
            <div class="subtitle">生成时间：''' + report_data['summary']['analysis_time'] + '''</div>
        </div>
        
        <div class="content">
            <div class="stats-grid">
                <div class="stat-card total">
                    <div class="number">''' + str(report_data['summary']['total_requirements']) + '''</div>
                    <div class="label">需求测试点总数</div>
                </div>
                <div class="stat-card covered">
                    <div class="number">''' + str(report_data['summary']['covered_count']) + '''</div>
                    <div class="label">已覆盖</div>
                </div>
                <div class="stat-card uncovered">
                    <div class="number">''' + str(report_data['summary']['uncovered_count']) + '''</div>
                    <div class="label">未覆盖</div>
                </div>
                <div class="stat-card grade">
                    <div class="number">''' + report_data['summary']['quality_grade'] + '''</div>
                    <div class="label">质量评级</div>
                </div>
            </div>
            
            <div class="progress-section">
                <h2>📈 覆盖率进度</h2>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ''' + report_data['summary']['coverage_rate'].replace('%','') + '''%">
                        ''' + report_data['summary']['coverage_rate'] + '''
                    </div>
                </div>
            </div>
            
            <div class="section">
                <h2>🎯 黑盒测试方法分析</h2>
                <div class="method-grid">
                    <div class="method-card">
                        <div class="score">''' + str(report_data['method_scores']['equivalence_partition']) + '''</div>
                        <div class="name">等价类划分</div>
                    </div>
                    <div class="method-card">
                        <div class="score">''' + str(report_data['method_scores']['boundary_analysis']) + '''</div>
                        <div class="name">边界值分析</div>
                    </div>
                    <div class="method-card">
                        <div class="score">''' + str(report_data['method_scores']['decision_table']) + '''</div>
                        <div class="name">判定表覆盖</div>
                    </div>
                    <div class="method-card">
                        <div class="score">''' + str(report_data['method_scores']['state_transition']) + '''</div>
                        <div class="name">状态迁移覆盖</div>
                    </div>
                    <div class="method-card">
                        <div class="score">''' + str(report_data['method_scores']['error_guessing']) + '''</div>
                        <div class="name">错误推测</div>
                    </div>
                </div>
            </div>
            
            <div class="section">
                <h2>📋 缺失测试场景（前20项）</h2>
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>分类</th>
                                <th>子分类</th>
                                <th>测试点</th>
                                <th>说明</th>
                                <th>优先级</th>
                            </tr>
                        </thead>
                        <tbody>
'''
        
        for i, missing in enumerate(report_data['missing_scenarios'][:20]):
            priority_class = 'badge-high' if missing['priority'] == '高' else ('badge-medium' if missing['priority'] == '中' else 'badge-low')
            html_template += f'''
                            <tr>
                                <td>{missing['category']}</td>
                                <td>{missing['subcategory']}</td>
                                <td>{missing['testpoint']}</td>
                                <td>{missing['description']}</td>
                                <td><span class="badge {priority_class}">{missing['priority']}</span></td>
                            </tr>
'''
        
        html_template += '''
                        </tbody>
                    </table>
                </div>
            </div>
            
            <div class="section">
                <h2>✅ 已覆盖测试点（前20项）</h2>
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>分类</th>
                                <th>子分类</th>
                                <th>测试点</th>
                                <th>覆盖状态</th>
                            </tr>
                        </thead>
                        <tbody>
'''
        
        covered_points = [p for p in report_data['requirement_points'] if p['covered']][:20]
        for point in covered_points:
            coverage_class = 'badge-covered' if point['coverage_type'] == '已覆盖' else 'badge-partial'
            html_template += f'''
                            <tr>
                                <td>{point['category']}</td>
                                <td>{point['subcategory']}</td>
                                <td>{point['name']}</td>
                                <td><span class="badge {coverage_class}">{point['coverage_type']}</span></td>
                            </tr>
'''
        
        html_template += '''
                        </tbody>
                    </table>
                </div>
            </div>
            
            <div class="section">
                <h2>💡 改进建议</h2>
'''
        
        for suggestion in report_data['improvement_suggestions']:
            html_template += f'''
                <div class="suggestion-item">
                    <strong>{suggestion['priority']} - {suggestion['category']}</strong>
                    <ul>
'''
            for sug in suggestion['suggestions']:
                html_template += f'<li>{sug}</li>\n'
            html_template += '''
                    </ul>
                </div>
'''
        
        html_template += '''
            </div>
            
            <div class="section">
                <h2>📊 覆盖率分布图表</h2>
                <div class="chart-container">
                    <canvas id="coverageChart"></canvas>
                </div>
            </div>
            
            <div class="section">
                <h2>📈 测试方法评分图表</h2>
                <div class="chart-container">
                    <canvas id="methodChart"></canvas>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <p>本报告由测试用例覆盖分析工具自动生成</p>
            <p>分析时间：''' + report_data['summary']['analysis_time'] + '''</p>
        </div>
    </div>
    
    <script>
        // 覆盖率饼图
        const coverageCtx = document.getElementById('coverageChart').getContext('2d');
        new Chart(coverageCtx, {
            type: 'doughnut',
            data: {
                labels: ['已覆盖', '未覆盖'],
                datasets: [{
                    data: [''' + str(report_data['summary']['covered_count']) + ''', ''' + str(report_data['summary']['uncovered_count']) + '''],
                    backgroundColor: ['#10b981', '#ef4444'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
        
        // 测试方法评分柱状图
        const methodCtx = document.getElementById('methodChart').getContext('2d');
        new Chart(methodCtx, {
            type: 'bar',
            data: {
                labels: ['等价类划分', '边界值分析', '判定表覆盖', '状态迁移', '错误推测'],
                datasets: [{
                    label: '评分',
                    data: [''' + str(report_data['method_scores']['equivalence_partition']) + ''', 
                           ''' + str(report_data['method_scores']['boundary_analysis']) + ''', 
                           ''' + str(report_data['method_scores']['decision_table']) + ''', 
                           ''' + str(report_data['method_scores']['state_transition']) + ''', 
                           ''' + str(report_data['method_scores']['error_guessing']) + '''],
                    backgroundColor: ['#667eea', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    </script>
</body>
</html>'''
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_template)
    
    def generate_markdown_report(self, report_data, output_file):
        md_content = f'''# 取样方式档案 - 测试用例覆盖分析报告

**生成时间：** {report_data['summary']['analysis_time']}

---

## 📊 覆盖率统计

| 指标 | 数值 |
|------|------|
| 需求测试点总数 | {report_data['summary']['total_requirements']} |
| 已覆盖 | {report_data['summary']['covered_count']} |
| 未覆盖 | {report_data['summary']['uncovered_count']} |
| 覆盖率 | {report_data['summary']['coverage_rate']} |
| 质量评级 | {report_data['summary']['quality_grade']} |

---

## 🎯 黑盒测试方法分析

| 测试方法 | 评分 |
|---------|------|
| 等价类划分 | {report_data['method_scores']['equivalence_partition']} |
| 边界值分析 | {report_data['method_scores']['boundary_analysis']} |
| 判定表覆盖 | {report_data['method_scores']['decision_table']} |
| 状态迁移覆盖 | {report_data['method_scores']['state_transition']} |
| 错误推测 | {report_data['method_scores']['error_guessing']} |

---

## 📋 缺失测试场景

共识别出 **{len(report_data['missing_scenarios'])}** 个未覆盖的测试场景：

| 分类 | 子分类 | 测试点 | 说明 | 优先级 |
|------|--------|--------|------|--------|
'''
        
        for missing in report_data['missing_scenarios'][:30]:
            md_content += f"| {missing['category']} | {missing['subcategory']} | {missing['testpoint']} | {missing['description']} | {missing['priority']} |\n"
        
        md_content += '''

---

## ✅ 已覆盖测试点

'''
        
        covered_points = [p for p in report_data['requirement_points'] if p['covered']]
        md_content += f"共 **{len(covered_points)}** 个测试点已被覆盖：\n\n"
        
        for point in covered_points[:30]:
            md_content += f"- **{point['name']}** ({point['category']} - {point['subcategory']})\n"
        
        md_content += '''

---

## 💡 改进建议

'''
        
        for suggestion in report_data['improvement_suggestions']:
            md_content += f"### {suggestion['priority']} - {suggestion['category']}\n\n"
            for sug in suggestion['suggestions']:
                md_content += f"- {sug}\n"
            md_content += "\n"
        
        md_content += '''---

## 📝 分析总结

本报告基于需求分析文档和测试用例文档进行了深度对比分析，识别了测试覆盖的完整性情况。

**主要发现：**
1. 当前测试覆盖率为 ''' + report_data['summary']['coverage_rate'] + '''，质量评级为 ''' + report_data['summary']['quality_grade'] + ''' 级
2. 存在 ''' + str(report_data['summary']['uncovered_count']) + ''' 个未覆盖的测试场景需要补充
3. 黑盒测试方法应用情况需要进一步优化

**建议优先补充：**
- 高优先级的缺失测试场景
- 状态迁移相关的测试用例
- 错误推测相关的异常场景测试

---

*本报告由测试用例覆盖分析工具自动生成*
'''
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(md_content)

if __name__ == '__main__':
    requirement_file = r'd:\ai生成测试用例\view-cover\input\需求分析_取样方式档案_final_20260315.md'
    testcase_file = r'd:\ai生成测试用例\view-cover\input\取样方式档案测试用例.xlsx'
    
    output_dir = Path(r'd:\ai生成测试用例\view-cover\output')
    output_dir.mkdir(exist_ok=True)
    
    analyzer = TestCoverageAnalyzer(requirement_file, testcase_file)
    report_data = analyzer.generate_report()
    
    html_file = output_dir / '取样方式档案_覆盖分析报告.html'
    md_file = output_dir / '取样方式档案_覆盖分析报告.md'
    json_file = output_dir / '取样方式档案_覆盖分析数据.json'
    
    analyzer.generate_html_report(report_data, html_file)
    analyzer.generate_markdown_report(report_data, md_file)
    
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
    
    print("=" * 60)
    print("✅ 分析报告生成完成！")
    print("=" * 60)
    print(f"\n📊 覆盖率统计：")
    print(f"   - 需求测试点总数: {report_data['summary']['total_requirements']}")
    print(f"   - 已覆盖: {report_data['summary']['covered_count']}")
    print(f"   - 未覆盖: {report_data['summary']['uncovered_count']}")
    print(f"   - 覆盖率: {report_data['summary']['coverage_rate']}")
    print(f"   - 质量评级: {report_data['summary']['quality_grade']}")
    print(f"\n📁 输出文件：")
    print(f"   - HTML报告: {html_file}")
    print(f"   - Markdown报告: {md_file}")
    print(f"   - JSON数据: {json_file}")
    print("\n" + "=" * 60)
