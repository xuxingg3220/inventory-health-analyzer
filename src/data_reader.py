"""
数据读取模块 - 支持Excel/CSV多种格式
"""

import pandas as pd
from pathlib import Path


class DataReader:
    """数据文件读取器"""
    
    def __init__(self):
        self.supported_formats = ['.xlsx', '.xls', '.csv']
    
    def read(self, file_path: str) -> pd.DataFrame:
        """
        读取数据文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            DataFrame or None
        """
        path = Path(file_path)
        
        if not path.exists():
            print(f"   ✗ 文件不存在: {file_path}")
            return None
        
        suffix = path.suffix.lower()
        
        try:
            if suffix in ['.xlsx', '.xls']:
                return self._read_excel(path)
            elif suffix == '.csv':
                return self._read_csv(path)
            else:
                print(f"   ✗ 不支持的格式: {suffix}")
                return None
        except Exception as e:
            print(f"   ✗ 读取失败: {e}")
            return None
    
    def _read_excel(self, path: Path) -> pd.DataFrame:
        """读取Excel文件，自动识别有效工作表"""
        
        # 获取所有工作表
        xl_file = pd.ExcelFile(path)
        sheet_names = xl_file.sheet_names
        
        print(f"   发现 {len(sheet_names)} 个工作表: {sheet_names}")
        
        # 优先选择包含关键词的工作表
        priority_keywords = ['物料', '进出库', '明细', '库存', '入库', '出库']
        
        selected_sheet = None
        
        # 先找包含关键词的
        for keyword in priority_keywords:
            for sheet in sheet_names:
                if keyword in sheet:
                    selected_sheet = sheet
                    break
            if selected_sheet:
                break
        
        # 如果没找到，选数据量最大的
        if not selected_sheet:
            max_rows = 0
            for sheet in sheet_names:
                df = pd.read_excel(path, sheet_name=sheet, nrows=1000)
                if len(df) > max_rows:
                    max_rows = len(df)
                    selected_sheet = sheet
        
        print(f"   选择工作表: {selected_sheet}")
        
        # 读取数据
        df = pd.read_excel(path, sheet_name=selected_sheet)
        
        # 删除完全空白的行和列
        df = df.dropna(how='all').dropna(axis=1, how='all')
        
        return df
    
    def _read_csv(self, path: Path) -> pd.DataFrame:
        """读取CSV文件，自动识别编码"""
        
        # 尝试不同编码
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-8-sig']
        
        for encoding in encodings:
            try:
                df = pd.read_csv(path, encoding=encoding)
                print(f"   使用编码: {encoding}")
                return df
            except UnicodeDecodeError:
                continue
        
        # 如果都失败，使用自动检测
        df = pd.read_csv(path, encoding='utf-8', errors='ignore')
        return df