"""
testnb目录下所有ipynb文件的统一路径设置模块
作为finalquant架构师推荐的导入解决方案
"""

import sys
import os


def setup_finalquant_path():
    """
    设置finalquant模块的导入路径
    
    返回:
        bool: 设置是否成功
    """
    try:
        # 获取当前文件的绝对路径
        current_file_path = os.path.abspath(__file__)
        # 当前文件所在目录 (finalquant/testnb)
        testnb_dir = os.path.dirname(current_file_path)
        # finalquant目录
        finalquant_dir = os.path.dirname(testnb_dir)
        # 项目根目录
        project_root = os.path.dirname(finalquant_dir)
        
        # 按优先级添加路径
        paths_to_add = [
            project_root,           # c:\repo\future
            finalquant_dir,         # c:\repo\future\finalquant
        ]
        
        for path in paths_to_add:
            if path not in sys.path:
                sys.path.insert(0, path)
        
        print(f"✅ 路径设置完成:")
        print(f"   项目根目录: {project_root}")
        print(f"   finalquant目录: {finalquant_dir}")
        
        # 验证finalquant模块是否可以导入
        try:
            import finalquant
            print("✅ finalquant模块导入成功")
            return True
        except ImportError as e:
            print(f"❌ finalquant模块导入失败: {e}")
            return False
            
    except Exception as e:
        print(f"❌ 路径设置失败: {e}")
        return False


def import_finalquant_modules():
    """
    导入finalquant常用模块的便捷函数
    
    返回:
        dict: 包含导入模块的字典
    """
    modules = {}
    
    try:
        from finalquant.core.config import Config
        modules['Config'] = Config
        print("✅ Config模块导入成功")
    except ImportError as e:
        print(f"❌ Config模块导入失败: {e}")
        modules['Config'] = None
    
    try:
        from finalquant.data.gm_data import GMDataHandler
        modules['GMDataHandler'] = GMDataHandler
        print("✅ GMDataHandler模块导入成功")
    except ImportError as e:
        print(f"❌ GMDataHandler模块导入失败: {e}")
        modules['GMDataHandler'] = None
    
    return modules


# 自动执行路径设置
if __name__ == "__main__":
    setup_finalquant_path()