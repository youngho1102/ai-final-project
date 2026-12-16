# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import argparse

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값.replace(",", "").strip())
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별로 [합계, 건수, 최댓값] 을 한 번에 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]
        결과[분류][0] = 결과[분류][0] + 값
        결과[분류][1] = 결과[분류][1] + 1
        if 값 > 결과[분류][2]:
            결과[분류][2] = 값
    return 결과


def 표_찍기(제목, 표, 단위):
    """분류별 숫자 하나를 큰 값부터 줄 세워 찍는다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))

def 분류_찾기(남김, 찾을_분류):
    """지정한 분류의 기록만 반환한다."""
    결과 = []

    for 날짜, 분류, 값 in 남김:
        if 분류 == 찾을_분류:
            결과.append((날짜, 분류, 값))

    return 결과

def 내보내기(남김, 경로):
    """분류별 합계, 건수, 최댓값을 CSV 파일로 저장한다."""
    결과 = 묶기(남김)

    with open(경로, "x", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계", "건수", "최댓값"])

        for 분류 in sorted(결과, key=lambda k: -결과[k][0]):
            쓰기.writerow([
                분류,
                결과[분류][0],
                결과[분류][1],
                결과[분류][2]
            ])

def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    결과 = 묶기(남김)

    합계표 = {}
    건수표 = {}
    최댓값표 = {}
    for 분류 in 결과:
        합계표[분류] = 결과[분류][0]
        건수표[분류] = 결과[분류][1]
        최댓값표[분류] = 결과[분류][2]

    표_찍기("분류별 합계", 합계표, 단위)
    표_찍기("분류별 건수", 건수표, "건")
    표_찍기("분류별 최댓값", 최댓값표, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def main():
    파서 = argparse.ArgumentParser()
    파서.add_argument("--분류", help="검색할 분류 이름")
    파서.add_argument("--csv", help="결과를 저장할 CSV 파일 이름")
    인자 = 파서.parse_args()

    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    if 인자.분류 is not None:
        남김 = 분류_찾기(남김, 인자.분류)
        print("검색 결과: %s (%d건)" % (인자.분류, len(남김)))

        if len(남김) == 0:
            print("해당 분류의 기록이 없습니다.")
            return

    분석하고_출력하기(남김, 설정)

    if 인자.csv is not None:
        try:
            내보내기(남김, 인자.csv)
            print("CSV 파일 저장 완료: %s" % 인자.csv)
        except FileExistsError:
            print("이미 존재하는 파일입니다. 다른 이름을 지정하세요.")


if __name__ == "__main__":
    main()