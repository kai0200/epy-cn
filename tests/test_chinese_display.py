import multiprocessing
from typing import List, Tuple

import pytest

from epy_reader.parser import parse_html
from epy_reader.models import TextStructure
from epy_reader.cjk_wrap import get_str_width
from epy_reader.utils import count_letters, count_letters_parallel


class FakeEbook:
    def __init__(self, contents: Tuple[str, ...]):
        self.texts = contents
        self.contents = tuple(range(len(contents)))

    def get_raw_text(self, idx: int) -> str:
        return self.texts[idx]


def _sum_nonspace_lengths(lines: Tuple[str, ...]) -> int:
    total = 0
    for i in lines:
        if i.strip() == "":
            continue
        if set(i.strip()) <= {"*"}:
            continue
        total += len(i.replace(" ", ""))
    return total


def test_long_paragraph_chinese_wrapping():
    html = "<div>这是用于验证中文长文本段落展示能力的测试内容，包含常用汉字、标点符号以及一些特殊字符（例如：全角标点、“引号”、省略号……）。请注意自动换行时不要拆分中文字符。</div>"
    for width in (20, 40, 60):
        ts = parse_html(html, textwidth=width)
        assert isinstance(ts, TextStructure)
        lines = ts.text_lines
        assert _sum_nonspace_lengths(lines) == len(
            "这是用于验证中文长文本段落展示能力的测试内容，包含常用汉字、标点符号以及一些特殊字符（例如：全角标点、“引号”、省略号……）。请注意自动换行时不要拆分中文字符。"
        )
        assert max(len(i) for i in lines) <= width
        # 验证视觉宽度不超过设定值
        assert max(get_str_width(i) for i in lines) <= width


def test_mixed_cn_en_text_wrapping():
    html = "<div>Mixed中英文Text，确保自动换行保持字符完整，English words stay intact.</div>"
    ts = parse_html(html, textwidth=30)
    assert isinstance(ts, TextStructure)
    lines = ts.text_lines
    expected = len("Mixed中英文Text，确保自动换行保持字符完整，English words stay intact.".replace(" ", ""))
    assert _sum_nonspace_lengths(lines) == expected
    assert max(get_str_width(i) for i in lines) <= 30


def test_table_chinese_content():
    html = """
    <table>
      <tr><td>表格标题</td><td>中文内容A</td></tr>
      <tr><td>列二</td><td>中文内容B</td></tr>
    </table>
    """
    ts = parse_html(html, textwidth=32)
    assert isinstance(ts, TextStructure)
    joined = "".join(ts.text_lines)
    assert "表格标题" in joined
    assert "中文内容A" in joined
    assert "中文内容B" in joined


def test_popup_like_text_wrapping_simulation():
    html = "<div>提示信息：操作成功。请继续下一步。</div>"
    ts = parse_html(html, textwidth=24)
    assert isinstance(ts, TextStructure)
    assert max(get_str_width(i) for i in ts.text_lines) <= 24


@pytest.mark.xfail(reason="当前未实现中文标点避头尾规则验证", strict=False)
def test_chinese_punctuation_avoid_head_tail():
    html = "<div>请注意，中文标点符号换行时应避免出现在行首或行尾，但当前实现未提供该版式规则。</div>"
    ts = parse_html(html, textwidth=10)
    assert isinstance(ts, TextStructure)
    punct = "，。、；：？！）】》”’".split("、")
    assert not any(i and i[0] in punct for i in ts.text_lines)


@pytest.mark.skip(reason="终端字体由终端控制，应用无法强制使用宋体/黑体/微软雅黑")
def test_chinese_font_rendering_support():
    pass


def test_encoding_consistency_utf8_gbk():
    s = "你好世界，中文测试。"
    gbk_bytes = s.encode("gbk")
    utf8_bytes = s.encode("utf-8")
    gbk_decoded = gbk_bytes.decode("gbk")
    utf8_decoded = utf8_bytes.decode("utf-8")
    assert gbk_decoded == utf8_decoded == s
    ts_gbk = parse_html(gbk_decoded, textwidth=20)
    ts_utf8 = parse_html(utf8_decoded, textwidth=20)
    assert isinstance(ts_gbk, TextStructure) and isinstance(ts_utf8, TextStructure)
    assert ts_gbk.text_lines == ts_utf8.text_lines


def test_auto_wrap_preserve_characters_no_split():
    s = "不应拆分的中文字符序列"
    ts = parse_html(f"<div>{s}</div>", textwidth=8)
    assert isinstance(ts, TextStructure)
    joined = "".join(ts.text_lines).replace("\n", "")
    assert s in joined


def test_resolutions_simulation_multiple_widths():
    html = "<div>分辨率适配测试：在不同宽度下正常显示中文内容。</div>"
    for width in (20, 50, 80):
        ts = parse_html(html, textwidth=width)
        assert isinstance(ts, TextStructure)
        assert max(get_str_width(i) for i in ts.text_lines) <= width


def test_high_concurrency_rendering_stability():
    contents = (
        "<div>高并发中文渲染稳定性A。</div>",
        "<div>高并发中文渲染稳定性B。</div>",
        "<div>高并发中文渲染稳定性C。</div>",
    )
    ebook = FakeEbook(contents)
    expected = count_letters(ebook)
    parent_conns: List[multiprocessing.connection.Connection] = []
    procs: List[multiprocessing.Process] = []
    for _ in range(4):
        parent_conn, child_conn = multiprocessing.Pipe()
        p = multiprocessing.Process(target=count_letters_parallel, args=(ebook, child_conn))
        parent_conns.append(parent_conn)
        procs.append(p)
        p.start()
    results = []
    for c in parent_conns:
        results.append(c.recv())
    for p in procs:
        p.join()
    for r in results:
        assert r.all == expected.all
        assert r.cumulative == expected.cumulative
