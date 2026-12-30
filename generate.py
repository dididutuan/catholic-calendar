#!/usr/bin/env python3
"""天主教礼仪年历（瞻礼单）中文 ICS 生成器。

零依赖（仅标准库）。用 computus 算复活节，推导移动瞻礼；
固定瞻礼按普世教会通用瞻礼单（General Roman Calendar），
中文名用中国天主教通用译名。

用法: python3 generate.py [起始年] [年数] [输出文件]
默认: 今年起 7 年，输出 catholic.ics
"""
import sys
from datetime import date, datetime, timedelta, timezone

# 等级: 节庆(Solemnity) / 庆日(Feast) / 纪念日(Memorial) / 主日 / 特殊
SOLEMNITY, FEAST, MEMORIAL = "节庆", "庆日", "纪念日"

# 固定瞻礼: (月, 日, 名称, 等级)
FIXED = [
    (1, 1, "天主之母圣母玛利亚", SOLEMNITY),
    (1, 2, "圣巴西略及圣额我略·纳齐盎主教圣师", MEMORIAL),
    (1, 6, "主显节", SOLEMNITY),
    (1, 17, "圣安当院长", MEMORIAL),
    (1, 21, "圣依搧斯贞女殉道", MEMORIAL),
    (1, 24, "圣方济各·沙雷主教圣师", MEMORIAL),
    (1, 25, "圣保禄宗徒归化", FEAST),
    (1, 26, "圣弟茂德及圣弟铎主教", MEMORIAL),
    (1, 28, "圣多玛斯·阿奎纳司铎圣师", MEMORIAL),
    (1, 31, "圣若望·鲍思高司铎", MEMORIAL),
    (2, 2, "献主节（圣母献耶稣于圣殿）", FEAST),
    (2, 5, "圣佳德贞女殉道", MEMORIAL),
    (2, 6, "圣保禄·三木及同伴殉道", MEMORIAL),
    (2, 10, "圣士嘉贞女", MEMORIAL),
    (2, 11, "露德圣母", MEMORIAL),
    (2, 14, "圣济利禄隐修士及圣默多狄主教", MEMORIAL),
    (2, 22, "建立圣伯多禄宗座", FEAST),
    (3, 7, "圣伯尔伯都亚及圣斐理琪殉道", MEMORIAL),
    (3, 17, "圣巴特利爵主教", MEMORIAL),
    (3, 19, "圣若瑟（圣母净配）", SOLEMNITY),
    (3, 25, "圣母领报（预报救主降生）", SOLEMNITY),
    (4, 7, "圣若翰·喇沙司铎", MEMORIAL),
    (4, 11, "圣达尼老主教殉道", MEMORIAL),
    (4, 21, "圣安瑟尔莫主教圣师", MEMORIAL),
    (4, 23, "圣乔治殉道", MEMORIAL),
    (4, 25, "圣马尔谷圣史", FEAST),
    (4, 29, "圣加大利纳贞女圣师", MEMORIAL),
    (5, 1, "圣若瑟劳工", MEMORIAL),
    (5, 2, "圣亚大纳修主教圣师", MEMORIAL),
    (5, 3, "圣斐理伯及圣雅各伯宗徒", FEAST),
    (5, 13, "法蒂玛圣母", MEMORIAL),
    (5, 14, "圣玛弟亚宗徒", FEAST),
    (5, 26, "圣斐理伯·内利司铎", MEMORIAL),
    (5, 31, "圣母访亲", FEAST),
    (6, 1, "圣儒斯定殉道", MEMORIAL),
    (6, 3, "圣加禄·良加及同伴殉道", MEMORIAL),
    (6, 11, "圣巴尔纳伯宗徒", MEMORIAL),
    (6, 13, "圣安多尼司铎圣师", MEMORIAL),
    (6, 21, "圣类思·公撒格会士", MEMORIAL),
    (6, 24, "圣若翰洗者诞辰", SOLEMNITY),
    (6, 28, "圣依搧内主教殉道", MEMORIAL),
    (6, 29, "圣伯多禄及圣保禄宗徒", SOLEMNITY),
    (7, 3, "圣多默宗徒", FEAST),
    (7, 9, "圣赵荣及同伴中华殉道圣人", FEAST),
    (7, 11, "圣本笃院长", MEMORIAL),
    (7, 16, "加尔默罗山圣母", MEMORIAL),
    (7, 22, "圣玛利亚·玛达肋纳", FEAST),
    (7, 25, "圣雅各伯宗徒", FEAST),
    (7, 26, "圣若亚敬及圣亚纳（圣母双亲）", MEMORIAL),
    (7, 29, "圣玛尔大、圣玛利亚及圣拉匝禄", MEMORIAL),
    (7, 31, "圣依纳爵·罗耀拉司铎", MEMORIAL),
    (8, 1, "圣亚丰索司铎圣师", MEMORIAL),
    (8, 4, "圣若翰·维雅纳司铎", MEMORIAL),
    (8, 6, "耶稣显圣容", FEAST),
    (8, 8, "圣道明司铎", MEMORIAL),
    (8, 10, "圣劳楞佐执事殉道", FEAST),
    (8, 11, "圣嘉勒贞女", MEMORIAL),
    (8, 14, "圣国瑞连司铎殉道", MEMORIAL),
    (8, 15, "圣母升天", SOLEMNITY),
    (8, 20, "圣伯尔纳铎院长圣师", MEMORIAL),
    (8, 22, "圣母元后", MEMORIAL),
    (8, 23, "圣罗撒贞女", MEMORIAL),
    (8, 24, "圣巴尔多禄茂宗徒", FEAST),
    (8, 27, "圣莫尼加", MEMORIAL),
    (8, 28, "圣奥斯定主教圣师", MEMORIAL),
    (8, 29, "圣若翰洗者殉道", MEMORIAL),
    (9, 3, "圣额我略一世教宗圣师", MEMORIAL),
    (9, 8, "圣母诞辰", FEAST),
    (9, 9, "圣伯多禄·克拉威司铎", MEMORIAL),
    (9, 13, "圣金口若望主教圣师", MEMORIAL),
    (9, 14, "光荣十字圣架", FEAST),
    (9, 15, "痛苦圣母", MEMORIAL),
    (9, 16, "圣高尔乃略教宗及圣西彼廉主教殉道", MEMORIAL),
    (9, 20, "圣金大建及同伴韩国殉道圣人", MEMORIAL),
    (9, 21, "圣玛窦宗徒圣史", FEAST),
    (9, 23, "圣毕奥司铎", MEMORIAL),
    (9, 27, "圣文生司铎", MEMORIAL),
    (9, 29, "圣弥额尔、圣加俾额尔及圣辣法厄尔总领天使", FEAST),
    (9, 30, "圣热罗尼莫司铎圣师", MEMORIAL),
    (10, 1, "圣女小德兰贞女圣师", MEMORIAL),
    (10, 2, "护守天使", MEMORIAL),
    (10, 4, "圣方济各·亚西西", MEMORIAL),
    (10, 7, "玫瑰圣母", MEMORIAL),
    (10, 15, "圣女大德兰贞女圣师", MEMORIAL),
    (10, 17, "圣依纳爵·安提约基主教殉道", MEMORIAL),
    (10, 18, "圣路加圣史", FEAST),
    (10, 22, "圣若望·保禄二世教宗", MEMORIAL),
    (10, 28, "圣西满及圣犹达宗徒", FEAST),
    (11, 1, "诸圣节", SOLEMNITY),
    (11, 2, "追思已亡节", "特殊纪念"),
    (11, 4, "圣嘉禄·鲍荣茂主教", MEMORIAL),
    (11, 9, "祝圣拉特朗大殿", FEAST),
    (11, 10, "圣良一世教宗圣师", MEMORIAL),
    (11, 11, "圣玛尔定主教", MEMORIAL),
    (11, 12, "圣若撒法主教殉道", MEMORIAL),
    (11, 17, "圣依撒伯尔会士", MEMORIAL),
    (11, 21, "献圣母于圣殿", MEMORIAL),
    (11, 22, "圣则济利亚贞女殉道", MEMORIAL),
    (11, 24, "圣陈安勇乐及同伴越南殉道圣人", MEMORIAL),
    (11, 30, "圣安德肋宗徒", FEAST),
    (12, 3, "圣方济各·沙勿略司铎", MEMORIAL),
    (12, 6, "圣尼各老主教", MEMORIAL),
    (12, 7, "圣安博主教圣师", MEMORIAL),
    (12, 8, "圣母无染原罪", SOLEMNITY),
    (12, 12, "瓜达卢佩圣母", MEMORIAL),
    (12, 13, "圣路济亚贞女殉道", MEMORIAL),
    (12, 14, "圣十字若望司铎圣师", MEMORIAL),
    (12, 25, "耶稣圣诞节", SOLEMNITY),
    (12, 26, "圣斯德望首位殉道", FEAST),
    (12, 27, "圣若望宗徒圣史", FEAST),
    (12, 28, "诸圣婴孩殉道", FEAST),
]

CN_NUM = ["", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
          "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八",
          "十九", "二十", "二十一", "二十二", "二十三", "二十四", "二十五",
          "二十六", "二十七", "二十八", "二十九", "三十", "三十一",
          "三十二", "三十三", "三十四"]


def easter(year: int) -> date:
    """西方教会复活节（Anonymous Gregorian computus）。"""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return date(year, month, day)


def advent1(year: int) -> date:
    """将临期第一主日：11月27日至12月3日之间的主日。"""
    d = date(year, 11, 27)
    return d + timedelta(days=(6 - d.weekday()) % 7)


def movable(year: int):
    """移动瞻礼: [(date, 名称, 等级)]"""
    e = easter(year)
    adv = advent1(year)
    christmas = date(year, 12, 25)
    # 圣家节：圣诞后第一个主日；圣诞是主日则12月30日
    holy_family = christmas + timedelta(days=(6 - christmas.weekday()) % 7 or 7)
    if christmas.weekday() == 6:
        holy_family = date(year, 12, 30)
    # 主受洗节：1月6日后第一个主日（主显节按1月6日计）
    epiphany = date(year, 1, 6)
    baptism = epiphany + timedelta(days=(6 - epiphany.weekday()) % 7 or 7)
    items = [
        (baptism, "主受洗节", FEAST),
        (e - timedelta(days=46), "圣灰礼仪（四旬期开始）", "特殊日子"),
        (e - timedelta(days=42), "四旬期第一主日", "主日"),
        (e - timedelta(days=35), "四旬期第二主日", "主日"),
        (e - timedelta(days=28), "四旬期第三主日", "主日"),
        (e - timedelta(days=21), "四旬期第四主日（喜乐主日）", "主日"),
        (e - timedelta(days=14), "四旬期第五主日", "主日"),
        (e - timedelta(days=7), "圣枝主日（基督苦难主日）", "主日"),
        (e - timedelta(days=3), "圣周四（主的晚餐）", "特殊日子"),
        (e - timedelta(days=2), "圣周五（救主受难日）", "特殊日子"),
        (e - timedelta(days=1), "圣周六（至圣之夜逾越守夜）", "特殊日子"),
        (e, "耶稣复活节", SOLEMNITY),
        (e + timedelta(days=7), "救主慈悲主日（复活期第二主日）", "主日"),
        (e + timedelta(days=39), "耶稣升天节", SOLEMNITY),
        (e + timedelta(days=49), "圣神降临节", SOLEMNITY),
        (e + timedelta(days=50), "教会之母圣母玛利亚", MEMORIAL),
        (e + timedelta(days=56), "天主圣三节", SOLEMNITY),
        (e + timedelta(days=60), "基督圣体圣血节", SOLEMNITY),
        (e + timedelta(days=68), "耶稣圣心节", SOLEMNITY),
        (e + timedelta(days=69), "圣母无玷圣心", MEMORIAL),
        (adv - timedelta(days=7), "基督普世君王节（常年期第三十四主日）", SOLEMNITY),
        (adv, "将临期第一主日", "主日"),
        (adv + timedelta(days=7), "将临期第二主日", "主日"),
        (adv + timedelta(days=14), "将临期第三主日（喜乐主日）", "主日"),
        (adv + timedelta(days=21), "将临期第四主日", "主日"),
        (holy_family, "圣家节", FEAST),
    ]
    # 复活期其余主日
    for n, off in [(3, 14), (4, 21), (5, 28), (6, 35), (7, 42)]:
        items.append((e + timedelta(days=off),
                      f"复活期第{CN_NUM[n]}主日", "主日"))
    # 常年期主日：主受洗后一周为第二主日；基督君王为第三十四主日，倒数编号
    lent1 = e - timedelta(days=42)
    d, n = baptism + timedelta(days=7), 2
    while d < lent1:
        items.append((d, f"常年期第{CN_NUM[n]}主日", "主日"))
        d += timedelta(days=7)
        n += 1
    d, n = adv - timedelta(days=14), 33
    while d > e + timedelta(days=56):  # 圣三主日之后
        items.append((d, f"常年期第{CN_NUM[n]}主日", "主日"))
        d -= timedelta(days=7)
        n -= 1
    return items


def events_for_year(year: int):
    evs = [(date(year, m, d), name, rank) for m, d, name, rank in FIXED]
    evs += movable(year)
    return sorted(evs)


def esc(text: str) -> str:
    return (text.replace("\\", "\\\\").replace(";", "\\;")
                .replace(",", "\\,").replace("\n", "\\n"))


def fold(line: str) -> str:
    """按 RFC 5545 折行（每行不超过75字节）。"""
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    out, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > 73:
            out.append(cur.decode("utf-8"))
            cur = b" " + b
        else:
            cur += b
    out.append(cur.decode("utf-8"))
    return "\r\n".join(out)


def build_ics(start_year: int, years: int) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//dididutuan//catholic-calendar//ZH",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:天主教瞻礼单",
        "X-WR-TIMEZONE:Asia/Shanghai",
        "REFRESH-INTERVAL;VALUE=DURATION:P7D",
        "X-PUBLISHED-TTL:P7D",
    ]
    count = 0
    for year in range(start_year, start_year + years):
        for d, name, rank in events_for_year(year):
            count += 1
            uid = f"{d.isoformat()}-{count}@catholic-calendar.dididutuan"
            lines += [
                "BEGIN:VEVENT",
                f"UID:{uid}",
                f"DTSTAMP:{stamp}",
                f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}",
                f"DTEND;VALUE=DATE:{(d + timedelta(days=1)).strftime('%Y%m%d')}",
                f"SUMMARY:{esc(name)}",
                f"DESCRIPTION:{esc('等级：' + rank + '。普世教会通用瞻礼单，中文名按中国天主教通用译名；各地教区瞻礼或有移庆，请以本堂瞻礼单为准。')}",
                "TRANSP:TRANSPARENT",
                "END:VEVENT",
            ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in lines) + "\r\n", count


if __name__ == "__main__":
    start = int(sys.argv[1]) if len(sys.argv) > 1 else date.today().year
    years = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    out = sys.argv[3] if len(sys.argv) > 3 else "catholic.ics"
    ics, count = build_ics(start, years)
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write(ics)
    print(f"{out}: {start}-{start + years - 1} 年，共 {count} 个事件")
