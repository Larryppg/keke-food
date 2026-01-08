"""
用户认证相关验证器

华中科技大学学号格式验证
"""

import re
from datetime import datetime
from django.core.exceptions import ValidationError


def validate_hust_student_id(student_id: str) -> tuple[bool, str]:
    """
    验证华科学号格式
    
    格式说明:
    - 第1位: U/M/D (大小写均可)
      - U: 本科生 (Undergraduate)
      - M: 硕士生 (Master)
      - D: 博士生 (Doctor)
    - 第2-5位: 入学年份 (2015 至当前年份)
    - 第6-10位: 学号后缀 (5位数字，且必须小于18000)
    
    示例有效学号:
    - U202112345
    - m201917999
    - D201500001
    
    Args:
        student_id: 要验证的学号字符串
        
    Returns:
        (is_valid, error_message) 元组
        - is_valid: 是否有效
        - error_message: 错误信息（如果无效）
    """
    if not student_id:
        return False, "学号不能为空"
    
    # 转换为大写进行验证
    student_id_upper = student_id.upper().strip()
    
    # 检查长度
    if len(student_id_upper) != 10:
        return False, "学号必须是10位"
    
    # 检查格式：首字母 + 4位年份 + 5位数字
    pattern = r'^[UMD](\d{4})(\d{5})$'
    match = re.match(pattern, student_id_upper)
    
    if not match:
        return False, "学号格式不正确，应为：U/M/D + 年份 + 5位数字"
    
    year_str = match.group(1)
    suffix_str = match.group(2)
    
    # 验证年份范围
    year = int(year_str)
    current_year = datetime.now().year
    
    if year < 2015:
        return False, "入学年份不能早于2015年"
    
    if year > current_year:
        return False, f"入学年份不能晚于{current_year}年"
    
    # 验证后5位必须小于18000
    suffix = int(suffix_str)
    if suffix >= 18000:
        return False, "学号后5位必须小于18000"
    
    return True, ""


def validate_student_id_for_form(student_id: str) -> None:
    """
    Django Form/Model 字段验证器
    
    用于在 Django 表单或模型中使用，验证失败时抛出 ValidationError
    """
    is_valid, error_message = validate_hust_student_id(student_id)
    if not is_valid:
        raise ValidationError(error_message)


# 学号类型映射
STUDENT_TYPE_MAP = {
    'U': '本科生',
    'M': '硕士生',
    'D': '博士生',
}


def parse_student_id(student_id: str) -> dict | None:
    """
    解析学号信息
    
    Args:
        student_id: 学号字符串
        
    Returns:
        解析结果字典，或 None（如果学号无效）
        {
            'type': '本科生',
            'type_code': 'U',
            'year': 2021,
            'suffix': 12345,
            'formatted': 'U202112345'
        }
    """
    is_valid, _ = validate_hust_student_id(student_id)
    if not is_valid:
        return None
    
    student_id_upper = student_id.upper().strip()
    type_code = student_id_upper[0]
    year = int(student_id_upper[1:5])
    suffix = int(student_id_upper[5:10])
    
    return {
        'type': STUDENT_TYPE_MAP.get(type_code, '未知'),
        'type_code': type_code,
        'year': year,
        'suffix': suffix,
        'formatted': student_id_upper,
    }
