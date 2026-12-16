import pytest
import config
from main import 읽기, 정제

설정 = config.설정()


def 행_만들기(값):
    return {
        설정["날짜열"]: "2026-03-02",
        설정["분류열"]: "식비",
        설정["수치열"]: 값
    }


def test_정상_행은_남는다():
    남김, 버림 = 정제([행_만들기("15000")], 설정)
    assert 남김 == [("2026-03-02", "식비", 15000)]
    assert sum(버림.values()) == 0


def test_빈_수치는_버린다():
    남김, 버림 = 정제([행_만들기("")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


def test_숫자가_아닌_수치는_버린다():
    남김, 버림 = 정제([행_만들기("abc")], 설정)
    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


@pytest.mark.parametrize("값, 남는가", [
    ("-1", False),
    ("0", True),
    ("99999", True),
    ("100000", True),
    ("100001", False),
])
def test_금액_경계값(값, 남는가):
    남김, 버림 = 정제([행_만들기(값)], 설정)
    assert (len(남김) == 1) == 남는가
    assert 버림["범위 밖"] == int(not 남는가)


def test_없는_파일은_오류를_낸다(tmp_path):
    with pytest.raises(FileNotFoundError):
        읽기(tmp_path / "없는파일.csv")


def test_쉼표가_있는_금액은_정상_변환된다():
    남김, 버림 = 정제([행_만들기("35,366")], 설정)
    assert 남김 == [("2026-03-02", "식비", 35366)]
    assert sum(버림.values()) == 0


def test_수치열이_없는_행은_키_오류가_발생한다():
    행 = 행_만들기("15000")
    del 행[설정["수치열"]]

    with pytest.raises(KeyError):
        정제([행], 설정)

 
def test_분류_검색():
    from main import 분류_찾기

    기록 = [
        ("2026-12-01", "식비", 5000),
        ("2026-12-02", "교통", 3000),
        ("2026-12-03", "식비", 8000),
    ]

    assert 분류_찾기(기록, "식비") == [
        ("2026-12-01", "식비", 5000),
        ("2026-12-03", "식비", 8000),
    ]


def test_없는_분류_검색():
    from main import 분류_찾기

    기록 = [("2026-12-01", "식비", 5000)]

    assert 분류_찾기(기록, "의료") == []


def test_CSV_내보내기(tmp_path):
    import csv
    from main import 내보내기

    기록 = [
        ("2026-12-01", "식비", 5000),
        ("2026-12-02", "교통", 3000),
        ("2026-12-03", "식비", 8000),
    ]

    파일 = tmp_path / "결과.csv"
    내보내기(기록, 파일)

    with open(파일, encoding="utf-8-sig") as f:
        결과 = list(csv.reader(f))

    assert 결과 == [
        ["분류", "합계", "건수", "최댓값"],
        ["식비", "13000", "2", "8000"],
        ["교통", "3000", "1", "3000"],
    ]


def test_기존_CSV_덮어쓰기_방지(tmp_path):
    import pytest
    from main import 내보내기

    파일 = tmp_path / "결과.csv"
    파일.write_text("기존 내용", encoding="utf-8")

    with pytest.raises(FileExistsError):
        내보내기([("2026-12-01", "식비", 5000)], 파일)

    assert 파일.read_text(encoding="utf-8") == "기존 내용"