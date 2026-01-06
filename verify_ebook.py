import os
import sys
import zipfile
import traceback
from urllib.parse import urljoin, unquote

try:
    from epy_reader.ebooks.epub import Epub
    from epy_reader.parser import parse_html
    from epy_reader.cjk_wrap import get_str_width
except ImportError:
    # Ensure src is in path if running from root
    sys.path.insert(0, os.path.abspath("src"))
    from epy_reader.ebooks.epub import Epub
    from epy_reader.parser import parse_html
    from epy_reader.cjk_wrap import get_str_width

def verify_ebook(file_path):
    print(f"开始测试电子书: {file_path}")
    report = []
    
    def log(msg, status="INFO"):
        line = f"[{status}] {msg}"
        print(line)
        report.append(line)

    def fail(msg):
        log(msg, "FAIL")

    def pass_(msg):
        log(msg, "PASS")

    # 1. 文件完整性检查
    log("=== 1. 文件完整性检查 ===")
    if not os.path.exists(file_path):
        fail(f"文件不存在: {file_path}")
        return report
    
    file_size = os.path.getsize(file_path)
    log(f"文件大小: {file_size / 1024 / 1024:.2f} MB")
    if file_size == 0:
        fail("文件为空")
        return report
    else:
        pass_("文件存在且不为空")

    try:
        epub = Epub(file_path)
        pass_("Zip文件结构正常，可以打开")
    except Exception as e:
        fail(f"无法打开Epub文件: {e}")
        return report

    try:
        epub.initialize()
        pass_("Epub初始化成功，元数据和目录解析正常")
    except Exception as e:
        fail(f"Epub初始化失败 (可能结构损坏): {e}")
        traceback.print_exc()
        return report

    # 2. 格式兼容性测试 (元数据、目录、章节)
    log("=== 2. 格式兼容性测试 ===")
    
    # 元数据
    try:
        meta = epub.get_meta()
        log(f"书名: {meta.title}")
        log(f"作者: {meta.creator}")
        log(f"语言: {meta.language}")
        if meta.title:
            pass_("元数据: 书名存在")
        else:
            fail("元数据: 书名缺失")
    except Exception as e:
        fail(f"获取元数据失败: {e}")

    # 目录
    if hasattr(epub, 'toc_entries') and epub.toc_entries:
        pass_(f"目录检测正常，共 {len(epub.toc_entries)} 个条目")
    else:
        fail("目录为空或解析失败")

    # 章节列表
    if hasattr(epub, 'contents') and epub.contents:
        pass_(f"章节列表检测正常，共 {len(epub.contents)} 个文件")
    else:
        fail("章节列表为空")
        return report

    # 3. 内容验证
    log("=== 3. 内容验证 ===")
    
    # 验证章节内容和排版
    test_width = 60
    log(f"正在验证前5个章节的排版 (目标宽度: {test_width})...")
    
    for i, content_id in enumerate(epub.contents[:5]):
        try:
            raw_html = epub.get_raw_text(content_id)
            if not raw_html.strip():
                log(f"章节 {i} 内容为空", "WARN")
                continue
                
            ts = parse_html(raw_html, textwidth=test_width)
            
            # 检查宽度
            max_w = 0
            over_lines = []
            for line in ts.text_lines:
                w = get_str_width(line)
                if w > max_w:
                    max_w = w
                if w > test_width:
                    over_lines.append((w, line[:20] + "..."))
            
            if max_w <= test_width:
                pass_(f"章节 {i} 排版宽度验证通过 (max={max_w})")
            else:
                fail(f"章节 {i} 排版宽度溢出 (max={max_w}, overflow_lines={len(over_lines)})")
                for w, l in over_lines[:3]:
                    log(f"  溢出示例: width={w}, content={l}")

        except Exception as e:
            fail(f"章节 {i} 处理失败: {e}")
            # traceback.print_exc()

    log("=== 测试完成 ===")
    return report

if __name__ == "__main__":
    if len(sys.argv) > 1:
        verify_ebook(sys.argv[1])
    else:
        print("Usage: python verify_ebook.py <epub_file_path>")
