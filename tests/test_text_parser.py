from epy_reader.models import CharPos, TextMark, TextSpan
from epy_reader.parser import HTMLtoLines


def test_text_mark_validation_check():
    assert TextMark(start=CharPos(row=3, col=1), end=CharPos(row=3, col=5)).is_valid()
    assert TextMark(start=CharPos(row=3, col=5), end=CharPos(row=3, col=5)).is_valid()
    assert not TextMark(start=CharPos(row=3, col=5), end=CharPos(row=3, col=2)).is_valid()
    assert TextMark(start=CharPos(row=3, col=5), end=CharPos(row=5, col=2)).is_valid()
    assert not TextMark(start=CharPos(row=8, col=5), end=CharPos(row=5, col=2)).is_valid()
    assert not TextMark(start=CharPos(row=0, col=3)).is_valid()


def test_mark_to_span():
    text = [
        "Lorem ipsum dolor sit amet,",
        "consectetur adipiscing elit.",
        "Curabitur rutrum massa",  # 2
        "pretium, pulvinar ligula a,",  # 3
        "aliquam est. Proin ut lectus",  # 4
        "ac massa fermentum commodo.",  # 5
        "Duis ac urna a felis mollis",
        "laoreet. Nullam finibus nibh",
        "convallis, commodo nisl sit",
        "amet, vestibulum mauris. Nulla",
        "lacinia ultrices lacinia. Duis",
        "auctor nunc non felis",
        "ultricies, ut egestas tellus",
        "rhoncus. Aenean ultrices",
        "efficitur lacinia. Aliquam",
        "eros lacus, luctus eu lacinia",
        "in, eleifend nec nunc. Nam",
        "condimentum malesuada",
        "facilisis.",
    ]

    assert HTMLtoLines._mark_to_spans(
        text, [TextMark(start=CharPos(row=2, col=3), end=CharPos(row=2, col=19))]
    ) == [TextSpan(start=CharPos(row=2, col=3), n_letters=16)]

    assert HTMLtoLines._mark_to_spans(
        text,
        [
            TextMark(start=CharPos(row=2, col=3), end=CharPos(row=3, col=5)),
        ],
    ) == [
        TextSpan(start=CharPos(row=2, col=3), n_letters=19),
        TextSpan(start=CharPos(row=3, col=0), n_letters=5),
    ]

    assert HTMLtoLines._mark_to_spans(
        text,
        [
            TextMark(start=CharPos(row=2, col=3), end=CharPos(row=5, col=3)),
        ],
    ) == [
        TextSpan(start=CharPos(row=2, col=3), n_letters=19),
        TextSpan(start=CharPos(row=3, col=0), n_letters=27),
        TextSpan(start=CharPos(row=4, col=0), n_letters=28),
        TextSpan(start=CharPos(row=5, col=0), n_letters=3),
    ]


def test_span_adjustment():
    # 'Lorem ipsum dolor sit amet, consectetur adipiscing elit. Curabitur rutrum massa.'

    text = [
        "Lorem ipsum dolor",
        "sit amet,",
        "consectetur",
        "adipiscing elit.",
        "Curabitur rutrum",
        "massa.",
    ]

    assert HTMLtoLines._adjust_wrapped_spans(
        text, TextSpan(start=CharPos(row=0, col=2), n_letters=0)
    ) == [TextSpan(start=CharPos(row=0, col=2), n_letters=0)]

    assert HTMLtoLines._adjust_wrapped_spans(
        text, TextSpan(start=CharPos(row=0, col=2), n_letters=5)
    ) == [TextSpan(start=CharPos(row=0, col=2), n_letters=5)]

    assert HTMLtoLines._adjust_wrapped_spans(
        text, TextSpan(start=CharPos(row=0, col=15), n_letters=2)
    ) == [TextSpan(start=CharPos(row=0, col=15), n_letters=2)]

    assert HTMLtoLines._adjust_wrapped_spans(
        text, TextSpan(start=CharPos(row=0, col=14), n_letters=7)
    ) == [
        TextSpan(start=CharPos(row=0, col=14), n_letters=3),
        TextSpan(start=CharPos(row=1, col=0), n_letters=4),
    ]

    # assert HTMLtoLines._adjust_wrapped_spans(
    #     text, TextSpan(start=CharPos(row=1, col=7), n_letters=20)
    # ) == [TextSpan(start=CharPos(row=0, col=14), n_letters=3), TextSpan(start=CharPos(row=1, col=0), n_letters=4)]


def test_group_blocks():
    block_list = [
        TextSpan(start=CharPos(row=0, col=0), n_letters=4),
        TextSpan(start=CharPos(row=1, col=0), n_letters=4),
        TextSpan(start=CharPos(row=3, col=0), n_letters=4),
        TextSpan(start=CharPos(row=3, col=0), n_letters=4),
        TextSpan(start=CharPos(row=15, col=0), n_letters=4),
        TextSpan(start=CharPos(row=15, col=0), n_letters=4),
    ]

    assert HTMLtoLines._group_spans_by_row(block_list) == {
        0: [TextSpan(start=CharPos(row=0, col=0), n_letters=4)],
        1: [TextSpan(start=CharPos(row=1, col=0), n_letters=4)],
        3: [
            TextSpan(start=CharPos(row=3, col=0), n_letters=4),
            TextSpan(start=CharPos(row=3, col=0), n_letters=4),
        ],
        15: [
            TextSpan(start=CharPos(row=15, col=0), n_letters=4),
            TextSpan(start=CharPos(row=15, col=0), n_letters=4),
        ],
    }


def test_text_mark_validation_check_chinese():
    """测试简体中文文本标记验证"""
    assert TextMark(start=CharPos(row=2, col=1), end=CharPos(row=2, col=5)).is_valid()
    assert TextMark(start=CharPos(row=2, col=5), end=CharPos(row=2, col=5)).is_valid()
    assert not TextMark(start=CharPos(row=2, col=5), end=CharPos(row=2, col=2)).is_valid()
    assert TextMark(start=CharPos(row=2, col=3), end=CharPos(row=4, col=2)).is_valid()
    assert not TextMark(start=CharPos(row=8, col=5), end=CharPos(row=5, col=2)).is_valid()
    assert not TextMark(start=CharPos(row=0, col=3)).is_valid()


def test_mark_to_span_chinese():
    """测试简体中文文本的标记到跨度转换"""
    text = [
        "这是一段测试文本，",
        "用于验证中文处理功能。",
        "春暖花开时节到",  # 2
        "万物复苏展新貌，",  # 3
        "山清水秀景色美",  # 4
        "鸟语花香满园飘。",  # 5
        "书香门第传家宝",
        "诗词歌赋韵味长",
        "琴棋书画雅致高",
        "文房四宝笔墨香",
    ]

    # 测试单行标记
    assert HTMLtoLines._mark_to_spans(
        text, [TextMark(start=CharPos(row=2, col=2), end=CharPos(row=2, col=5))]
    ) == [TextSpan(start=CharPos(row=2, col=2), n_letters=3)]

    # 测试跨行标记（两行）
    assert HTMLtoLines._mark_to_spans(
        text,
        [
            TextMark(start=CharPos(row=2, col=3), end=CharPos(row=3, col=4)),
        ],
    ) == [
        TextSpan(start=CharPos(row=2, col=3), n_letters=4),  # "花开时节" (从索引3到行尾，共4个字符)
        TextSpan(start=CharPos(row=3, col=0), n_letters=4),  # "万物复苏" (前4个字符)
    ]

    # 测试跨多行标记
    assert HTMLtoLines._mark_to_spans(
        text,
        [
            TextMark(start=CharPos(row=2, col=3), end=CharPos(row=5, col=3)),
        ],
    ) == [
        TextSpan(start=CharPos(row=2, col=3), n_letters=4),  # "花开时节" (从索引3到行尾，共4个字符)
        TextSpan(start=CharPos(row=3, col=0), n_letters=8),  # "万物复苏展新貌，" (整行，8个字符)
        TextSpan(start=CharPos(row=4, col=0), n_letters=7),  # "山清水秀景色美" (整行，7个字符)
        TextSpan(start=CharPos(row=5, col=0), n_letters=3),  # "鸟语花" (前3个字符)
    ]


def test_span_adjustment_chinese():
    """测试简体中文文本的跨度调整"""
    text = [
        "春江花月夜",
        "静夜思",
        "登高望远",
        "海内存知己",
        "天涯若比邻",
        "会当凌绝顶",
    ]

    # 测试空跨度
    assert HTMLtoLines._adjust_wrapped_spans(
        text, TextSpan(start=CharPos(row=0, col=2), n_letters=0)
    ) == [TextSpan(start=CharPos(row=0, col=2), n_letters=0)]

    # 测试单行跨度
    assert HTMLtoLines._adjust_wrapped_spans(
        text, TextSpan(start=CharPos(row=0, col=1), n_letters=3)
    ) == [TextSpan(start=CharPos(row=0, col=1), n_letters=3)]

    # 测试跨行跨度（从一行中间到下一行开始）
    # 从col=3开始，n_letters=4，即从"月"开始到下一个字符
    # "春江花月夜"长度为5，加上换行补偿1，所以第一行从col=3到结束是2个字符
    # 第二行从开始到col=2（end_col=7, prev=6, 所以是2个字符）
    assert HTMLtoLines._adjust_wrapped_spans(
        text, TextSpan(start=CharPos(row=0, col=3), n_letters=4)
    ) == [
        TextSpan(start=CharPos(row=0, col=3), n_letters=2),  # "月夜" (从col=3到行尾，考虑换行补偿)
        TextSpan(start=CharPos(row=1, col=0), n_letters=2),  # "静夜" (从行首到end_col=7的位置)
    ]


def test_group_blocks_chinese():
    """测试简体中文文本的块分组"""
    block_list = [
        TextSpan(start=CharPos(row=0, col=0), n_letters=3),
        TextSpan(start=CharPos(row=1, col=0), n_letters=3),
        TextSpan(start=CharPos(row=3, col=0), n_letters=4),
        TextSpan(start=CharPos(row=3, col=5), n_letters=2),
        TextSpan(start=CharPos(row=5, col=0), n_letters=6),
        TextSpan(start=CharPos(row=5, col=0), n_letters=6),
    ]

    assert HTMLtoLines._group_spans_by_row(block_list) == {
        0: [TextSpan(start=CharPos(row=0, col=0), n_letters=3)],
        1: [TextSpan(start=CharPos(row=1, col=0), n_letters=3)],
        3: [
            TextSpan(start=CharPos(row=3, col=0), n_letters=4),
            TextSpan(start=CharPos(row=3, col=5), n_letters=2),
        ],
        5: [
            TextSpan(start=CharPos(row=5, col=0), n_letters=6),
            TextSpan(start=CharPos(row=5, col=0), n_letters=6),
        ],
    }
