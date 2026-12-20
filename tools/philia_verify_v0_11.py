#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
philia_verify_v0_11 — 피킹 문장이 PDF 글자층 안에 있는지 대조한다.

이 도구가 답하는 것은 하나뿐이다 — "이 문장이 이 PDF 글자층 안에 있는가".
**철자가 종이 원본과 같은지는 답하지 않는다.** 스캔본 글자층에는 오자가 있고
(Cannon 1929 p.403 은 supplies 가 suppties 로 들어가 있다), 그 오자를 그대로
베낀 문장이 FOUND 로 통과한다. 철자 확인은 쪽 이미지를 보는 별도 작업이다.

v0.10 → v0.11 에서 고친 것
  **본문 글꼴이 번호로만 나오는 PDF 를 읽는다.** 글꼴에 Encoding 도 ToUnicode 도
  없으면 pdfplumber 는 글자 대신 "(cid:69)" 같은 번호를 내보낸다. 실측 — Walsh
  et al. 2001 (Cell Stress Chaperones 6:386–393), 본문 글꼴 Palatino-Roman.
  v0.10 은 원문에 있는 본문 다섯 문장을 모두 NOT_FOUND 로 냈다.

  v0.11 은 PDF 안에 든 글꼴 파일(Type 1, FontFile)의 글자표를 읽어 번호를 글자로
  바꾼다. 글자표가 StandardEncoding 이면 그 표를, 글꼴이 제 표를 가졌으면 그 표의
  글자 이름을 쓴다. 번호를 문자 코드로 어림하지 않는다 — Universal-GreekwithMathPi
  에서 97 은 a 가 아니라 α 다. 이름으로 풀리지 않는 기호는 PI_GLYPHS 에 적힌 것만
  바꾼다 (Walsh 2001 쪽 이미지에서 하나씩 확인한 15종). 나머지는 번호로 남긴다.

  **켜지는 조건** — 바꾼 뒤 알파벳(a–z)이 된 번호가 문서의 글자(공백 제외) 중
  FONT_MAP_MIN_SHARE 이상일 때만 켜진다. 기호 몇 개만 번호로 나오는 PDF 에서는
  켜지지 않고 v0.10 과 똑같이 돈다.

  켜지면 바꾼 글자로 쪽 전체·가운데 자르기·단 경계 읽기를 한 번씩 더 해서, v0.10
  haystack **뒤에** 덧붙인다 (이름 끝에 "m"). 판정 단계는 앞에서부터 본다.
  이 읽기에서만, 단 경계를 못 찾은 쪽은 홀짝이 같은 가장 가까운 쪽의 경계를
  빌린다 (좌우 단의 줄 높이가 어긋난 쪽에서는 경계 찾기가 실패한다).

  **바꾸지 않은 것** — 정규화, 판정 단계와 순서, 문턱값, 꼬리 처리, 형식 깃발,
  쪽 보정, 해시, v0.10 까지의 haystack.

v0.9 → v0.10 에서 고친 것
  **단 경계를 쪽마다 찾는다.** v0.9 의 단별 읽기는 쪽 가운데 세로선(쪽 너비의
  절반)에서 잘랐다. 쪽 여백이 한쪽으로 치우친 편집에서는 그 선이 한 단 안을
  지나가, 단별 읽기가 문장을 두 동강 냈다. 실측 — Katz et al. 2025 (Physiology
  40:185–202), 쪽 너비 612pt, 홀수 쪽 단 37–246 / 259–467, 짝수 쪽 단
  144–352 / 365–573. v0.9 는 306pt 에서 잘라 picks 59 건 전부 PARTIAL,
  두 환경 63/63 일치.

  v0.10 은 쪽마다 낱말 상자(pdfplumber extract_words)를 줄로 묶고, 줄 안에서
  낱말 사이가 GUTTER_MIN_GAP 이상 벌어진 자리를 x 좌표별로 센다. 쪽 너비의
  GUTTER_ZONE 안에서 가장 많이 벌어진 x 를 단 경계로 삼는다 (같은 최댓값이
  이어진 구간의 가운데). 최댓값의 GUTTER_SECOND 이상이고 MIN_GAP_LINES 줄
  이상인 다른 구간도 경계로 더한다 (세 단 참고문헌 쪽). 경계가 없으면
  (한 단 쪽) 그 쪽에는 새 haystack 을 만들지 않는다.

  새 haystack 은 v0.9 의 단별 haystack **뒤에** 덧붙인다 (쪽별 "<쪽>g",
  인접 두 쪽 "<쪽>-<쪽>g"). 판정 단계는 앞에서부터 보므로 v0.9 에서 1단계로
  찾아지던 문장의 판정은 바뀌지 않는다. v0.9 에서 FOUND 가 아니던 문장은
  새 haystack 에서 찾아지면 판정이 바뀔 수 있고, PARTIAL 의 diff 창도 바뀔
  수 있다 — 회귀 시험에서 바뀐 것을 모두 적는다.

  **바꾸지 않은 것** — 정규화, 판정 단계와 순서, 문턱값(창 8글자·0.60·0.08),
  꼬리 처리, 머리글·바닥글 걸러내기 규칙, 형식 깃발, 쪽 보정, 해시, v0.9 의
  가운데 자르기 haystack.

  **회귀 시험** — 앞선 공개 7기록(Cannon 1929 · Modell 2015 · Peters 2007 ·
  Carpenter 2004 · Egan & Sharples 2023 · Cramer et al. 2022 · Henstridge
  et al. 2016)에서 v0.9 와 v0.10 결과를 항목마다 견주어, 판정·해시·쪽·span·
  diff·깃발이 바뀐 것을 모두 적는다.

v0.8 → v0.9 에서 고친 것
  **두 단 편집 쪽을 단별로도 읽는다.** v0.8 은 쪽 전체를 extract_text() 한 번으로
  읽었다. 두 단 편집에서는 왼쪽 단과 오른쪽 단의 줄이 번갈아 섞여 나와, 작업자가
  바르게 옮긴 문장도 1·2단계에서 못 찾고 3단계(창 적중률)로 떨어져 PARTIAL 이
  됐다. 실측 — Modell 2015 (Adv Physiol Educ 39:259–266) picks 48 건 전부 PARTIAL,
  match_ratio 0.76–1.00, longest_block_ratio 0.23–0.93.

  v0.9 는 쪽 전체 haystack 을 **그대로 두고**, 그 **뒤에** 단별 haystack 을 덧붙인다.
  단별 haystack 은 쪽 가운데 세로선으로 자른 왼쪽 단 글자 + 오른쪽 단 글자를
  이어 붙인 것이다 (쪽별 "<쪽>c", 인접 두 쪽 "<쪽>-<쪽>c"). 판정 단계는 쪽 전체
  haystack 을 먼저 보므로, 쪽 전체에서 찾아지던 문장의 판정은 바뀌지 않는다.

  **바꾸지 않은 것** — 정규화, 판정 단계와 순서, 문턱값(창 8글자·0.60·0.08),
  꼬리 처리, 형식 깃발, 쪽 보정, 해시. 단별 읽기는 pdfplumber 에서만 하고,
  다른 추출기로 떨어지면 v0.8 과 똑같이 돈다.

  **회귀 시험** — 한 단 문서(Cannon 1929)에서 v0.8 결과와 판정·해시·쪽·diff·깃발이
  모두 같아야 한다.

v0.7 → v0.8 에서 고친 것
  1. **인용 괄호로 끝나는 문장을 TRUNCATED 로 잘못 찍지 않는다.** 2단계는
     알파벳 뼈대로 자리를 찾으므로 구간 끝이 마지막 알파벳에서 멈춘다.
     "…Kreglinger, 1909)." 는 끝이 r 에서 멈추고 다음 글자 "," 를 보고
     TRUNCATED 가 됐다. 실측 — lite03 c20·c27, 경량 c24·c26.
     v0.8 은 피킹 문장의 마지막 알파벳 뒤 꼬리(",1909).")가 원문에서도
     그대로 이어지고 그 꼬리에 문장 끝 부호(. ? !)가 있으면 문장이 끝난
     것으로 본다. 꼬리가 없거나 어긋나면 v0.7 처럼 원문의 다음 글자로 본다.
  2. **uncertain 도 대조한다.** 판정은 보고서의 `uncertain_results`,
     `uncertain_summary` 에 따로 담고, picks 집계에는 섞지 않는다.
  3. **글자 그대로 맞은 문장도 끊김을 본다.** v0.7 은 1단계에서 원문에 통째로
     있으면 바로 FOUND 를 냈다. 그래서 문장 중간에서 끊은 피킹("…called into
     service")도 원문의 일부이므로 FOUND 로 통과했다. v0.8 은 피킹이 문장 끝
     부호(. ? ! :)로 끝나지 않을 때 원문의 다음 글자를 보고 TRUNCATED 를 찍는다.
  4. **PARTIAL 의 diff 창을 가장 긴 일치 조각 기준으로 잡는다.** v0.7 은 쪽
     전체에서 흩어진 일치 조각의 처음과 끝으로 창을 잡아, 짧은 문장에서 diff 가
     쪽 절반을 끌고 왔다. 실측 — lite03 c34 (원인은 "The" 가 글자층에서
     "‘I- he" 로 깨진 것).

v0.6 → v0.7 에서 고친 것
  **입력 파일을 덮지 않는다.** v0.6 까지 `--mark` 는 피킹본에 판정을 박아
  같은 이름으로 덮어썼고, 원본은 `.bak` 한 장으로만 남았다. 그래서 폴더에
  놓인 파일만 보고는 피킹까지인지 설명·엣지까지 찬 것인지 분간이 안 됐다.
  실측 — `.bak` 을 보고 "아직 안 끝났다"고 보고했으나 본체는 이미 COMPLETE
  였다.

  v0.7 은 단계마다 다른 파일을 쓴다.

      ..._set_<worker>__picks.json       작업자 1차 제출 (손대지 않는다)
      ..._set_<worker>__verified.json    도구가 새로 쓴다. 판정이 박힌 레코드
      ..._set_<worker>__complete.json    작업자가 설명·엣지까지 채워 낸다
      ..._set_<worker>__verifyreport.json 도구 보고서 (레코드가 아니다)

  `.bak` 은 만들지 않는다 — 입력이 그대로 남으므로 백업이 필요 없다.
  `--mark` 는 이제 "레코드를 `__verified.json` 로 쓴다"는 뜻이다.

v0.5 → v0.6 에서 고친 것
  **문장 경계가 깨진 자리를 찍는다** (`format_flags`). PDF 글자층은 절 제목과
  항목 번호를 앞뒤 문장에 붙여 내보내는데, 그것을 그대로 담아도 글자층에는
  있으므로 FOUND 로 통과한다. 실측 — Cannon 1929 p.426 에서 끝에 다음 항목
  번호 " 6." 이 딸려 온 문장이 FOUND 1.0 으로 지나갔다. 같은 종류인 p.418 의
  절 제목 혼입은 PARTIAL 로 걸렸는데, 그것은 규칙이 걸러낸 것이 아니라
  글자 순서까지 어긋나 운이 좋았던 것이다.

  찍는 것 셋 — `SECTION_HEADING`(대문자 낱말이 셋 이상 이어지는 덩어리),
  `ITEM_NUMBER`(문장 앞이나 끝에 붙은 항목 번호), `SPLIT_WORD`(줄바꿈 분철이
  하이픈+공백으로 남은 자리).

  **판정(verdict)을 바꾸지 않는다.** 문장이 PDF 안에 있는가와 작업자가 문장
  경계를 바르게 끊었는가는 다른 물음이다. FOUND 인 채로 깃발만 달린다.
  깃발이 달린 pick 은 공개본에 그대로 실으면 안 되고 다시 긁어야 한다.

v0.4 → v0.5 에서 고친 것
  1. **page_offset 을 `source_work` 에서 읽는다.** v0.4 는 `source_doc` 만 봤다.
     서식 v0.8 에서 칸 이름이 `source_work` 로 바뀌었는데 코드가 안 따라가서
     offset 이 늘 0 이 됐고, 인쇄 쪽번호가 PDF 인덱스 그대로 나왔다
     (실측 — Cannon 1929 가 399~426 이 아니라 1~28 로 찍혔다).
     이제 `source_work` → `source_doc` → `--page-offset` 순으로 읽는다.
  2. **작업자가 적은 쪽번호를 대조한다.** v0.4 는 `pk["printed_page"]` 를
     아무 데서도 안 봤다. 쪽이 틀려도 FOUND 로 통과했다. v0.5 는 계산값과
     비교해 어긋나면 `page_mismatch` 에 담고 머리에 목록을 낸다.
     **이것은 판정(verdict)을 바꾸지 않는다** — 문장이 PDF 안에 있는가와
     작업자가 쪽을 바르게 적었는가는 다른 물음이다.

v0.3 → v0.4 에서 고친 것
  1. **NOT_FOUND 가 다시 나온다.** v0.3 은 겹침을 "흩어진 글자 조각의 합"으로
     셌다. 공백을 전부 지운 33쪽 문서에서는 두세 글자짜리 조각이 여기저기
     순서대로 맞아떨어져 그 합이 거의 늘 1 에 붙는다. 실측 — 원문에 없는 문장
     여섯 건이 전부 PARTIAL 0.926~1.000 으로 나왔고 NOT_FOUND 는 0 건이었다.
     문서가 길수록 안 걸린다(같은 문장이 3쪽짜리에서는 NOT_FOUND).
     v0.4 는 **연속 K글자 창이 원문에 실제로 있는 비율**로 센다. 지어낸 문장은
     연속이 안 맞으므로 떨어진다.
  2. **세트 서식(sets[].picks[])을 읽는다.** v0.3 은 평면 picks 만 읽어
     v0.4 서식을 주면 "picks 가 없습니다" 로 죽었다.
  3. **.bak 를 덮지 않는다.** v0.3 은 --mark 를 두 번 돌리면 1회차 결과가
     백업으로 들어가 원본이 사라졌다. v0.4 는 .bak 가 이미 있으면 건드리지 않는다.
  4. **아무도 안 집은 쪽을 찍는다** (coverage). 다만 이 값은 탐색 누락의 확정
     판정이 아니다 — 읽고 버린 것과 안 열어본 것을 코드는 가르지 못한다.
  5. TRUNCATED 를 문장부호에만 기대지 않고 원문의 다음 글자로 판정한다.

v0.2 → v0.3 에서 고친 것 (유지)
  분음부호를 벗겨서 뼈대를 맞춘다. v0.2 는 é·ö 를 글자째 지워 coördinated 를
  cordinated 로 만들었고, 종이 원본대로 바르게 적은 문장이 안 맞는다고 찍혔다.

판정
  FOUND       원문에 글자 그대로 있다
  FOUND_OCR   PDF 글자층 안에 있으나 구두점·분음부호가 어긋난다
              → 어긋난 글자를 diff 로 적어둔다
  TRUNCATED   원문에 있으나 작업자가 문장을 중간에서 끊었다
              → 원문이 이어지는 자리를 end_hint 로 알려준다
  PARTIAL     상당 부분 겹치나 위 셋 중 어느 것도 아니다. 사람이 봐야 한다
  NOT_FOUND   없다

  **FOUND 는 인용 허가가 아니다.** 알파벳 오자(suppties)는 FOUND 로 통과하고,
  반대로 종이대로 바르게 고쳐 적은 문장은 뼈대가 달라 PARTIAL 로 떨어진다.

사용법
  python philia_verify_v0_11.py --pdf cannon1929.pdf --pick set__picks.json --mark
"""

import argparse, json, re, sys, unicodedata, hashlib, difflib
from pathlib import Path

SHINGLE_K       = 8       # 연속 글자 창 길이
PARTIAL_SHINGLE = 0.60    # 창 적중률이 이 아래면 NOT_FOUND
OCR_NOISE_MAX   = 0.08    # 끼어든 잡음이 문장 길이의 이 비율 이하이면 OCR 잡음으로 본다

# v0.10 — 단 경계 찾기
GUTTER_MIN_GAP  = 8       # 줄 안에서 낱말 사이가 이만큼(pt) 벌어지면 단 사이 후보
GUTTER_ZONE     = (0.2, 0.85)  # 쪽 너비 중 단 경계를 찾는 범위
GUTTER_SECOND   = 0.5     # 최댓값의 이 비율 이상이면 다른 경계로 더한다
MIN_GAP_LINES   = 5       # 이 줄 수 미만이면 경계로 보지 않는다
LINE_TOL        = 2.5     # 같은 줄로 묶는 top 차이(pt)

# v0.11 — 글꼴 글자표로 번호 풀기
FONT_MAP_MIN_SHARE = 0.05  # 번호에서 알파벳으로 바뀐 글자가 이 비율 이상이면 켠다
# 이름만으로 풀리지 않는 Universal Pi 글꼴의 기호 (쪽 이미지로 확인한 것만)
PI_GLYPHS = {
    "H9262": "\u03bc", "H9251": "\u03b1", "H9252": "\u03b2",
    "H11021": "<", "H11001": "+", "H11002": "\u2212", "H11003": "\u00d7",
    "H11005": "=", "H11006": "\u00b1", "H11034": "\u00b0", "H11032": "\u2032",
    "H11011": "~", "H23041": "\u00ae", "H23042": "\u2122", "H17050": "\u00a9",
}
RE_CID = re.compile(r"\(cid:(\d+)\)")

FOOTER_PATTERNS = [
    r"Downloaded from .*",
    r"^\s*\d{1,4}\s+[A-Z][A-Z .]+$",          # "400 WALTER B. CANNON"
    r"^[A-Z][A-Z ]{8,}\s+\d{1,4}\s*$",        # "ORGANIZATION ... 401"
]

# 피킹 문장 끝 다음에 이것이 오면 문장이 온전히 끝난 것으로 본다
SENTENCE_END_NEXT = set('."\'”’)]}')
# 피킹 문장이 스스로 이렇게 끝나면 문장이 끝난 것으로 본다 (정규화 뒤 기준)
#   ". ? !" 뒤에 닫는 따옴표·괄호가 붙어도 된다. ":" 는 뒤에 목록이 오는 문장.
RE_PICK_END = re.compile(r"[.?!:][\"')\]]*$")

# ---- 문장 경계가 깨진 자리를 찍는 패턴 (판정과 별개) --------------------
# 대문자 낱말 셋 이상이 이어진 덩어리 — 절 제목이 문장에 붙어 나온 자리.
#   "HOMEOSTASIS BY REGULATING PROCESSES." 가 여기 걸린다.
#   약어 둘(ATP, DNA)은 안 걸리게 셋 이상으로 둔다.
RE_SECTION_HEADING = re.compile(r"\b[A-Z]{2,}(?:[ .]+[A-Z]{2,}){2,}\b")
# 문장이 끝난 뒤 붙은 항목 번호 — "...of the blood. 6."
RE_ITEM_NUMBER_TAIL = re.compile(r"[.?!]\s*\d{1,2}\.\s*$")
# 문장 앞에 붙은 항목 번호 — "6. The regulating system..."
RE_ITEM_NUMBER_HEAD = re.compile(r"^\s*\d{1,2}\.\s+[A-Z“\"]")
# 줄바꿈 분철이 그대로 남은 자리 — "con- stancy"
RE_SPLIT_WORD = re.compile(r"[A-Za-z]-\s+[a-z]")


def format_flags(text: str):
    """문장 경계가 깨진 자리를 찍는다. 판정을 바꾸지 않는다."""
    flags = []
    m = RE_SECTION_HEADING.search(text)
    if m:
        flags.append({"flag": "SECTION_HEADING", "found": m.group(0)})
    m = RE_ITEM_NUMBER_TAIL.search(text)
    if m:
        flags.append({"flag": "ITEM_NUMBER", "where": "tail", "found": m.group(0).strip()})
    m = RE_ITEM_NUMBER_HEAD.search(text)
    if m:
        flags.append({"flag": "ITEM_NUMBER", "where": "head", "found": m.group(0).strip()})
    m = RE_SPLIT_WORD.search(text)
    if m:
        flags.append({"flag": "SPLIT_WORD", "found": m.group(0)})
    return flags


def normalize(s: str) -> str:
    """공백을 전부 제거한다 — PDF 추출이 공백을 잃기 때문."""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("­", "")
    s = re.sub(r"-\s+(?=[a-z])", "", s)
    s = s.replace("‘", "'").replace("’", "'")
    s = s.replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace("−", "-")
    s = s.lower()
    s = re.sub(r"\s+", "", s)
    return s


def strip_marks(s: str) -> str:
    """분음부호를 벗긴다 — é→e, ö→o."""
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn")


def letters_only(s: str) -> str:
    return re.sub(r"[^a-z]", "", strip_marks(normalize(s)))


def letters_map(norm: str):
    letters, idx = [], []
    for i, ch in enumerate(norm):
        c = strip_marks(ch)
        if len(c) == 1 and "a" <= c <= "z":
            letters.append(c)
            idx.append(i)
    return "".join(letters), idx


def fingerprint(text: str) -> dict:
    n = normalize(text)
    w = text.split()
    return {"hash": hashlib.sha256(n.encode()).hexdigest()[:16],
            "len": len(n),
            "anchor_head": " ".join(w[:5]),
            "anchor_tail": " ".join(w[-5:])}


def strip_furniture(page_text: str) -> str:
    out = []
    for line in page_text.splitlines():
        if any(re.match(p, line.strip()) or re.search(p, line) for p in FOOTER_PATTERNS):
            continue
        out.append(line)
    return "\n".join(out)


def column_text(page) -> str:
    """쪽 가운데 세로선으로 잘라 왼쪽 단 글자 + 오른쪽 단 글자를 이어 붙인다.
    한 단 문서에서는 줄이 가운데서 잘린 글자가 나오지만, 이것은 쪽 전체
    haystack 뒤에 덧붙이는 것이라 쪽 전체에서 찾아지던 판정에는 끼어들지 않는다."""
    x0, top, x1, bottom = page.bbox
    mid = (x0 + x1) / 2
    left = page.crop((x0, top, mid, bottom)).extract_text() or ""
    right = page.crop((mid, top, x1, bottom)).extract_text() or ""
    return left + "\n" + right


def find_gutters(page):
    """v0.10 — 쪽의 단 경계 x 좌표 목록. 없으면 빈 목록 (한 단 쪽)."""
    words = page.extract_words()
    if not words:
        return []
    words.sort(key=lambda w: (w["top"], w["x0"]))
    rows = []
    for w in words:
        if rows and abs(rows[-1][0]["top"] - w["top"]) <= LINE_TOL:
            rows[-1].append(w)
        else:
            rows.append([w])
    x_lo, x_hi = page.bbox[0], page.bbox[2]
    W = int(x_hi - x_lo) + 1
    gap = [0] * (W + 1)
    for r in rows:
        r.sort(key=lambda w: w["x0"])
        for a, b in zip(r, r[1:]):
            if b["x0"] - a["x1"] >= GUTTER_MIN_GAP:
                for x in range(int(a["x1"] - x_lo) + 1, int(b["x0"] - x_lo)):
                    if 0 <= x <= W:
                        gap[x] += 1
    lo, hi = int(W * GUTTER_ZONE[0]), int(W * GUTTER_ZONE[1])
    m = max(gap[lo:hi + 1]) if hi > lo else 0
    if m < MIN_GAP_LINES:
        return []
    need = max(MIN_GAP_LINES, m * GUTTER_SECOND)
    cuts, run = [], []
    for x in range(lo, hi + 1):
        # 구간 안에서 그 구간의 최댓값을 가진 x 들의 가운데를 경계로 삼는다
        if gap[x] >= need:
            run.append(x)
        elif run:
            top = max(gap[i] for i in run)
            xs = [i for i in run if gap[i] == top]
            cuts.append(x_lo + (xs[0] + xs[-1]) / 2)
            run = []
    if run:
        top = max(gap[i] for i in run)
        xs = [i for i in run if gap[i] == top]
        cuts.append(x_lo + (xs[0] + xs[-1]) / 2)
    return cuts


def gutter_text(page, cuts) -> str:
    """v0.10 — 찾은 단 경계로 잘라 왼쪽부터 단 글자를 이어 붙인다."""
    x0, top, x1, bottom = page.bbox
    edges = [x0] + list(cuts) + [x1]
    parts = []
    for a, b in zip(edges, edges[1:]):
        parts.append(page.crop((a, top, b, bottom)).extract_text() or "")
    return "\n".join(parts)


def extract_pages(pdf_path: Path):
    """(쪽 목록, 추출기 이름, 단별 쪽 목록 또는 None, 단 경계 쪽 목록 또는 None,
    쪽별 단 경계) 를 돌려준다."""
    try:
        import pdfplumber
        with pdfplumber.open(str(pdf_path)) as pdf:
            pages = [(i + 1, p.extract_text() or "") for i, p in enumerate(pdf.pages)]
            cols = [(i + 1, column_text(p)) for i, p in enumerate(pdf.pages)]
            cutmap, gcols = {}, []
            for i, p in enumerate(pdf.pages):
                cuts = find_gutters(p)
                cutmap[i + 1] = [round(c, 1) for c in cuts]
                gcols.append((i + 1, gutter_text(p, cuts) if cuts else None))
            return pages, "pdfplumber", cols, gcols, cutmap
    except ImportError:
        pass
    try:
        from pypdf import PdfReader
        r = PdfReader(str(pdf_path))
        return [(i + 1, p.extract_text() or "") for i, p in enumerate(r.pages)], "pypdf", None, None, None
    except ImportError:
        pass
    import subprocess, tempfile
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as t:
        tmp = t.name
    subprocess.run(["pdftotext", "-layout", str(pdf_path), tmp], check=True)
    raw = Path(tmp).read_text(encoding="utf-8", errors="replace")
    return [(i + 1, pg) for i, pg in enumerate(raw.split("\f"))], "pdftotext", None, None, None


def font_code_map(font):
    """v0.11 — 글꼴 파일이 스스로 가진 글자표. {번호: 글자}. 풀 수 없으면 None."""
    from pdfminer.encodingdb import EncodingDB, name2unicode
    from pdfminer.pdftypes import resolve1
    f = resolve1(font)
    if not isinstance(f, dict) or "Encoding" in f or "ToUnicode" in f:
        return None
    fd = resolve1(f.get("FontDescriptor"))
    ff = resolve1(fd.get("FontFile")) if isinstance(fd, dict) else None
    if ff is None:
        return None
    data = ff.get_data()
    at = data.find(b"/Encoding")
    if at < 0:
        return None
    if re.match(rb"/Encoding\s+StandardEncoding\b", data[at:at + 60]):
        return dict(EncodingDB.std2unicode)
    out = {}
    for code, name in re.findall(rb"dup\s+(\d+)\s*/(\S+)\s+put", data[at:]):
        name = name.decode("latin-1")
        if name in PI_GLYPHS:
            out[int(code)] = PI_GLYPHS[name]
            continue
        try:
            out[int(code)] = name2unicode(name)
        except (KeyError, ValueError):
            pass
    return out or None


def font_mapped_pages(pdf_path: Path):
    """v0.11 — 번호로 나온 글자를 글꼴 글자표로 바꾸어 다시 읽는다.
    (쪽 목록, 단별, 단 경계, 사실) 를 돌려준다. 조건에 못 미치면 앞 셋은 None."""
    import pdfplumber
    from pdfminer.pdftypes import resolve1
    info = {"on": False, "min_share": FONT_MAP_MIN_SHARE}
    with pdfplumber.open(str(pdf_path)) as pdf:
        if not any(RE_CID.fullmatch(c["text"]) for p in pdf.pages for c in p.chars):
            return None, None, None, info
        total = letters = changed = left = 0
        used = {}
        for p in pdf.pages:
            fonts = resolve1((resolve1(p.page_obj.resources) or {}).get("Font")) or {}
            maps, clash = {}, set()
            for ref in fonts.values():
                f = resolve1(ref)
                base = resolve1(f.get("BaseFont")) if isinstance(f, dict) else None
                name = getattr(base, "name", None)
                name = name.decode("latin-1") if isinstance(name, bytes) else name
                if not name:
                    continue
                m = font_code_map(ref)
                if name in maps and maps[name] != m:
                    clash.add(name)      # 같은 이름에 다른 표면 건드리지 않는다
                maps[name] = m
            for c in p.chars:
                if c["text"].strip():
                    total += 1
                hit = RE_CID.fullmatch(c["text"])
                if not hit:
                    continue
                m = None if c["fontname"] in clash else maps.get(c["fontname"])
                new = (m or {}).get(int(hit.group(1)))
                if new is None:
                    left += 1
                    continue
                c["text"] = new
                changed += 1
                used[c["fontname"]] = used.get(c["fontname"], 0) + 1
                if len(new) == 1 and "a" <= new.lower() <= "z":
                    letters += 1
        share = letters / total if total else 0.0
        info.update({"letter_share": round(share, 4), "codes_mapped": changed,
                     "codes_left": left, "fonts": dict(sorted(used.items()))})
        if share < FONT_MAP_MIN_SHARE:
            return None, None, None, info
        info["on"] = True
        pages, cols, gcols, borrowed = [], [], [], {}
        found = [find_gutters(p) for p in pdf.pages]
        for i, p in enumerate(pdf.pages):
            pages.append((i + 1, p.extract_text() or ""))
            cols.append((i + 1, column_text(p)))
            cuts = found[i]
            if not cuts:   # 홀짝이 같은 가장 가까운 쪽의 경계를 빌린다
                near = [j for j in range(len(found)) if found[j] and (j - i) % 2 == 0]
                if near:
                    j = min(near, key=lambda j: (abs(j - i), j))
                    cuts, borrowed[i + 1] = found[j], j + 1
            gcols.append((i + 1, gutter_text(p, cuts) if cuts else None))
        info["gutters_borrowed"] = borrowed   # {PDF 쪽: 경계를 빌려 온 PDF 쪽}
        return pages, cols, gcols, info


def build_haystacks(pages, col_pages=None, gut_pages=None):
    """쪽별 + 인접 두 쪽 이어붙인 것. v0.9 — 그 뒤에 단별 읽기를 덧붙인다.
    끝에 전체 창 색인을 함께 돌려준다."""
    clean = [(no, strip_furniture(tx)) for no, tx in pages]
    hs = []

    def entry(name, page, raw):
        hn = normalize(raw)
        hl, hmap = letters_map(hn)
        return (name, page, hn, hl, hmap)

    for no, tx in clean:
        hs.append(entry(str(no), no, tx))
    for i in range(len(clean) - 1):
        (a_no, a_tx), (b_no, b_tx) = clean[i], clean[i + 1]
        hs.append(entry(f"{a_no}-{b_no}", a_no, a_tx + "\n" + b_tx))

    # v0.9 — 단별 읽기. 쪽 전체 haystack 뒤에 둔다 (판정은 앞에서부터 본다)
    if col_pages:
        cclean = [(no, strip_furniture(tx)) for no, tx in col_pages]
        for no, tx in cclean:
            hs.append(entry(f"{no}c", no, tx))
        for i in range(len(cclean) - 1):
            (a_no, a_tx), (b_no, b_tx) = cclean[i], cclean[i + 1]
            hs.append(entry(f"{a_no}-{b_no}c", a_no, a_tx + "\n" + b_tx))

    # v0.10 — 찾은 단 경계로 읽기. v0.9 단별 읽기 뒤에 둔다.
    #   경계가 없는 쪽(None)은 쪽별 haystack 을 만들지 않고, 인접 두 쪽에서는
    #   그 쪽의 쪽 전체 글자를 대신 쓴다 (한 단 쪽 → 두 단 쪽으로 넘어가는 문장).
    if gut_pages:
        gclean = [(no, strip_furniture(tx) if tx is not None else None) for no, tx in gut_pages]
        full = dict(clean)
        for no, tx in gclean:
            if tx is not None:
                hs.append(entry(f"{no}g", no, tx))
        for i in range(len(gclean) - 1):
            (a_no, a_tx), (b_no, b_tx) = gclean[i], gclean[i + 1]
            if a_tx is None and b_tx is None:
                continue
            a_use = a_tx if a_tx is not None else full[a_no]
            b_use = b_tx if b_tx is not None else full[b_no]
            hs.append(entry(f"{a_no}-{b_no}g", a_no, a_use + "\n" + b_use))

    # 창 색인 — 인접 쪽 이어붙인 것까지 포함해 한 번만 만든다
    shingles = set()
    for _, _, hn, _, _ in hs:
        for i in range(len(hn) - SHINGLE_K + 1):
            shingles.add(hn[i:i + SHINGLE_K])
    return hs, shingles


def shingle_cover(n: str, shingles) -> float:
    """피킹 문장의 연속 K글자 창 중 원문에 실제로 있는 비율.
    흩어진 조각의 합과 달리, 지어낸 문장은 연속이 안 맞아 떨어진다."""
    wins = [n[i:i + SHINGLE_K] for i in range(len(n) - SHINGLE_K + 1)]
    if not wins:
        return 0.0
    hit = sum(1 for w in wins if w in shingles)
    return hit / len(wins)


def short_cover(n: str, haystacks) -> float:
    """K글자보다 짧은 문장은 통째로 들어 있는지만 본다."""
    return 1.0 if any(n in hn for _, _, hn, _, _ in haystacks) else 0.0


def diff_window(needle: str, window: str, limit: int = 6):
    notes, changed = [], 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, needle, window,
                                                       autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        pick_s, src_s = needle[i1:i2], window[j1:j2]
        changed += max(len(pick_s), len(src_s))
        if len(notes) < limit:
            notes.append({"at": needle[max(0, i1 - 12):i1],
                          "in_pick": pick_s, "in_source": src_s})
    return notes, changed


def locate(nl: str, hn: str, hl: str, hmap):
    idx = hl.find(nl)
    if idx < 0:
        return None
    return hmap[idx], hmap[idx + len(nl) - 1] + 1


def judge(text: str, haystacks, shingles):
    n = normalize(text)
    nl = letters_only(text)
    if not n:
        return {"verdict": "NOT_FOUND", "match_ratio": 0.0, "cover": 0.0}

    # 1) 글자 그대로 — 피킹이 문장 끝 부호로 끝나지 않으면 원문 다음 글자로 끊김을 본다
    ends_itself = bool(RE_PICK_END.search(n))
    for name, page, hn, hl, hmap in haystacks:
        idx = hn.find(n)
        if idx < 0:
            continue
        e = idx + len(n)
        nxt = hn[e:e + 1]
        if not ends_itself and nxt and nxt not in SENTENCE_END_NEXT:
            return {"verdict": "TRUNCATED", "page": page, "span": name,
                    "match_ratio": 1.0, "cover": 1.0, "end_hint": hn[e:e + 90]}
        return {"verdict": "FOUND", "page": page, "span": name,
                "match_ratio": 1.0, "cover": 1.0}

    # 2) 알파벳 뼈대가 통째로 들어 있다 → 원문에 있다. 남은 차이가 무엇인지 가른다
    for name, page, hn, hl, hmap in haystacks:
        if not nl:
            break
        loc = locate(nl, hn, hl, hmap)
        if loc is None:
            continue
        s, e = loc
        # 마지막 알파벳 뒤 꼬리(숫자·괄호·구두점)가 원문에도 이어지면 끝을 민다
        m_tail = re.search(r"[^a-z]*$", strip_marks(n))
        tail = n[len(n) - len(m_tail.group(0)):] if m_tail and m_tail.group(0) else ""
        tail_ok = bool(tail) and hn[e:e + len(tail)] == tail
        if tail_ok:
            e += len(tail)
        # 꼬리가 원문과 같고 그 안에 문장 끝 부호가 있으면 문장이 끝난 것이다
        ended = tail_ok and bool(re.search(r"[.?!]", tail))
        window = hn[s:e]
        notes, changed = diff_window(n, window)
        noise = changed / max(len(n), 1)
        nxt = hn[e:e + 1]
        base = {"page": page, "span": name, "match_ratio": 1.0, "cover": 1.0,
                "noise_ratio": round(noise, 4), "diff": notes}

        # 원문이 이어지는데 피킹이 거기서 멈췄다 → 작업자가 끊은 것
        if not ended and nxt and nxt not in SENTENCE_END_NEXT:
            base["end_hint"] = hn[e:e + 90]
            base["verdict"] = "TRUNCATED"
            return base

        base["verdict"] = "FOUND_OCR" if noise <= OCR_NOISE_MAX else "PARTIAL"
        return base

    # 3) 연속 창 적중률 — v0.3 의 "흩어진 조각 합"을 대체한다
    cover = shingle_cover(n, shingles) if len(n) >= SHINGLE_K else short_cover(n, haystacks)
    if cover < PARTIAL_SHINGLE:
        return {"verdict": "NOT_FOUND", "match_ratio": round(cover, 3), "cover": round(cover, 3)}

    # 창은 대체로 맞는다 → 어느 쪽인지 찾아 어긋난 자리를 적는다
    best = (0.0, None, None, "")
    for name, page, hn, hl, hmap in haystacks:
        m = difflib.SequenceMatcher(None, n, hn, autojunk=False)
        longest = max((b.size for b in m.get_matching_blocks()), default=0)
        r = longest / len(n)
        if r > best[0]:
            best = (r, page, name, hn)
    r, page, name, hn = best
    window = ""
    if hn:
        lb = max(difflib.SequenceMatcher(None, n, hn, autojunk=False)
                 .get_matching_blocks(), key=lambda b: b.size)
        start = max(0, lb.b - lb.a - 5)
        window = hn[start: lb.b - lb.a + len(n) + 5]
    notes, _ = diff_window(n, window)
    return {"verdict": "PARTIAL", "page": page, "span": name,
            "match_ratio": round(cover, 3), "cover": round(cover, 3),
            "longest_block_ratio": round(r, 3), "diff": notes}


# ---------------------------------------------------------------- 레코드 읽기

def collect_picks(rec):
    """평면 picks 와 세트 서식(sets[].picks[]) 둘 다 읽는다."""
    if isinstance(rec, list):
        return list(rec), "list"
    if rec.get("picks"):
        return list(rec["picks"]), "picks"
    out = []
    for st in rec.get("sets", []) or []:
        for pk in st.get("picks", []) or []:
            pk.setdefault("_set", st.get("id"))
            out.append(pk)
    if out:
        return out, "sets"
    return [], None


def page_coverage(results, pages_total, offset):
    picked = sorted({r["printed_page"] for r in results if r.get("printed_page")})
    if not picked:
        return {"pages_picked": [], "pages_untouched": [], "note": "집힌 쪽 없음"}
    allp = [i + 1 + offset for i in range(pages_total)]
    return {"pages_picked": picked,
            "pages_untouched": [p for p in allp if p not in picked],
            "note": "아무도 안 집은 쪽이라는 뜻이고, 읽고 버린 것인지 "
                    "안 열어본 것인지는 코드가 가르지 못한다"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--pick", required=True)
    ap.add_argument("--page-offset", type=int, default=0,
                    help="PDF 쪽 + offset = 논문 인쇄 쪽번호")
    ap.add_argument("--out", default=None,
                    help="도구 보고서 경로. 기본은 <pick>__verifyreport.json")
    ap.add_argument("--mark", action="store_true",
                    help="판정이 박힌 레코드를 __verified.json 로 새로 쓴다 (입력은 안 건드린다)")
    a = ap.parse_args()

    pdf_path, pick_path = Path(a.pdf), Path(a.pick)
    for p in (pdf_path, pick_path):
        if not p.exists():
            sys.exit(f"없는 파일: {p}")

    pdf_sha = hashlib.sha256(pdf_path.read_bytes()).hexdigest()[:16]
    pages, engine, col_pages, gut_pages, cutmap = extract_pages(pdf_path)
    empty = sum(1 for _, tx in pages if len(tx) < 20)
    haystacks, shingles = build_haystacks(pages, col_pages, gut_pages)
    # v0.11 — 글꼴 글자표로 읽기. v0.10 haystack 뒤에 둔다.
    font_map = {"on": False}
    if engine == "pdfplumber":
        m_pages, m_cols, m_guts, font_map = font_mapped_pages(pdf_path)
        if font_map["on"]:
            more, more_sh = build_haystacks(m_pages, m_cols, m_guts)
            haystacks += [(h[0] + "m",) + tuple(h[1:]) for h in more]
            shingles |= more_sh

    rec = json.loads(pick_path.read_text(encoding="utf-8"))
    picks, shape = collect_picks(rec)
    if not picks:
        sys.exit("레코드에서 피킹 문장을 못 찾았습니다 (picks 도 sets[].picks 도 비었음)")
    offset = a.page_offset
    if isinstance(rec, dict):
        for key in ("source_work", "source_doc"):
            blk = rec.get(key) or {}
            if isinstance(blk, dict) and blk.get("page_offset") is not None:
                offset = blk["page_offset"]
                offset_from = key
                break
        else:
            offset_from = "--page-offset"
    else:
        offset_from = "--page-offset"

    results = []
    for i, pk in enumerate(picks, 1):
        text = pk.get("text", "")
        r = judge(text, haystacks, shingles)
        computed_page = (r["page"] + offset) if r.get("page") else None
        claimed_page = pk.get("printed_page")
        row = {"id": pk.get("id", f"#{i}"),
               "set": pk.get("_set"),
               "verdict": r["verdict"],
               "pdf_page": r.get("page"),
               "printed_page": computed_page,
               "page_claimed": claimed_page,
               "page_match": (None if (claimed_page is None or computed_page is None)
                              else claimed_page == computed_page),
               "span": r.get("span"),
               "match_ratio": r.get("match_ratio"),
               "locus_claimed": pk.get("locus"),
               "text": text}
        for k in ("cover", "longest_block_ratio", "noise_ratio", "diff", "end_hint"):
            if k in r:
                row[k] = r[k]
        fl = format_flags(text)
        if fl:
            row["format_flags"] = fl
        row.update(fingerprint(text))
        results.append(row)

    unc = rec.get("uncertain") if isinstance(rec, dict) else None
    unc = unc if isinstance(unc, list) else []
    unc_results = []
    for i, uk in enumerate(unc, 1):
        text = uk.get("text") or uk.get("source_text") or ""
        r = judge(text, haystacks, shingles)
        computed_page = (r["page"] + offset) if r.get("page") else None
        claimed_page = uk.get("printed_page")
        row = {"id": f"u{i:02d}", "verdict": r["verdict"], "pdf_page": r.get("page"),
               "printed_page": computed_page, "page_claimed": claimed_page,
               "page_match": (None if (claimed_page is None or computed_page is None)
                              else claimed_page == computed_page),
               "span": r.get("span"), "match_ratio": r.get("match_ratio"), "text": text}
        for k in ("cover", "longest_block_ratio", "noise_ratio", "diff", "end_hint"):
            if k in r:
                row[k] = r[k]
        fl = format_flags(text)
        if fl:
            row["format_flags"] = fl
        row.update(fingerprint(text))
        unc_results.append(row)

    order = ("FOUND", "FOUND_OCR", "TRUNCATED", "PARTIAL", "NOT_FOUND")
    mismatch = [{"id": r["id"], "claimed": r["page_claimed"], "computed": r["printed_page"]}
                for r in results if r["page_match"] is False]
    no_claim = [r["id"] for r in results if r["page_claimed"] is None]
    flagged = [{"id": r["id"], "flags": [f["flag"] for f in r["format_flags"]],
                "found": [f["found"] for f in r["format_flags"]]}
               for r in results if r.get("format_flags")]
    out = {"tool": "philia_verify_v0_11",
           "pdf": pdf_path.name,
           "pick_file": pick_path.name,
           "record_shape": shape,
           "extract_engine": engine,
           "column_haystacks": bool(col_pages),
           "gutter_haystacks": bool(gut_pages) and any(tx is not None for _, tx in gut_pages),
           "gutters_by_pdf_page": cutmap,
           "font_map": font_map,
           "pdf_sha256_16": pdf_sha,
           "pdf_pages": len(pages),
           "pages_with_no_text": empty,
           "page_offset": offset,
           "page_offset_from": offset_from,
           "page_mismatch": mismatch,
           "picks_without_printed_page": no_claim,
           "picks_with_format_flag": flagged,
           "thresholds": {"shingle_k": SHINGLE_K,
                          "partial_shingle": PARTIAL_SHINGLE,
                          "ocr_noise_max": OCR_NOISE_MAX,
                          "gutter_min_gap": GUTTER_MIN_GAP,
                          "gutter_zone": list(GUTTER_ZONE),
                          "gutter_second": GUTTER_SECOND,
                          "min_gap_lines": MIN_GAP_LINES,
                          "line_tol": LINE_TOL},
           "normalize_rule": "NFKC / soft-hyphen 제거 / 줄바꿈 하이픈 복원 / 따옴표·대시 통일 / 소문자화 / 공백 전부 제거",
           "in_pdf": [r["id"] for r in results if r["verdict"] in ("FOUND", "FOUND_OCR")],
           "not_in_pdf": [r["id"] for r in results if r["verdict"] in ("TRUNCATED", "PARTIAL", "NOT_FOUND")],
           "summary": {v: sum(1 for r in results if r["verdict"] == v) for v in order},
           "page_coverage": page_coverage(results, len(pages), offset),
           "results": results,
           "uncertain_summary": {v: sum(1 for r in unc_results if r["verdict"] == v) for v in order},
           "uncertain_results": unc_results}

    stem = pick_path.stem
    for suffix in ("__picks", "__verified", "__complete"):
        if stem.endswith(suffix):
            stem = stem[: -len(suffix)]
            break
    out_path = Path(a.out) if a.out else pick_path.with_name(stem + "__verifyreport.json")
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    if a.mark:
        import datetime
        stamp = {"tool": "philia_verify_v0_11", "pdf": pdf_path.name,
                 "pdf_sha256_16": pdf_sha, "extract_engine": engine,
                 "run_at": datetime.datetime.now().astimezone().isoformat(timespec="minutes")}
        by_id = {r["id"]: r for r in results}
        for i, pk in enumerate(picks, 1):
            r = by_id.get(pk.get("id", f"#{i}"))
            if not r:
                continue
            pk.pop("_set", None)
            pk["verify"] = {k: r[k] for k in
                            ("verdict", "pdf_page", "printed_page", "page_claimed",
                             "page_match", "span", "match_ratio",
                             "cover", "longest_block_ratio", "noise_ratio", "diff",
                             "end_hint", "format_flags",
                             "hash", "len", "anchor_head", "anchor_tail")
                            if k in r}
            pk["verify"]["by"] = stamp
        for uk, r in zip(unc, unc_results):
            uk["verify"] = {k: r[k] for k in
                            ("verdict", "pdf_page", "printed_page", "page_claimed",
                             "page_match", "span", "match_ratio",
                             "cover", "longest_block_ratio", "noise_ratio", "diff",
                             "end_hint", "format_flags",
                             "hash", "len", "anchor_head", "anchor_tail")
                            if k in r}
            uk["verify"]["by"] = stamp
        if isinstance(rec, dict):
            rec["verify_run"] = {**stamp, "summary": out["summary"],
                                 "uncertain_summary": out["uncertain_summary"],
                                 "page_offset": offset, "page_offset_from": offset_from,
                                 "page_mismatch": mismatch,
                                 "picks_without_printed_page": no_claim,
                                 "picks_with_format_flag": flagged,
                                 "page_coverage": out["page_coverage"]}
            if rec.get("stage") == "PICKS_ONLY":
                rec["stage"] = "VERIFIED"
                if isinstance(rec.get("checks"), dict):
                    rec["checks"]["stage"] = "VERIFIED"
                    rec["checks"]["page_mismatch"] = mismatch
                    rec["checks"]["picks_without_printed_page"] = no_claim
                    rec["checks"]["picks_with_format_flag"] = flagged
            rp = rec.get("record_path")
            if isinstance(rp, str) and rp.endswith("__picks.json"):
                rec["record_path"] = rp[: -len("__picks.json")] + "__verified.json"
        marked_path = pick_path.with_name(stem + "__verified.json")
        if marked_path.resolve() == pick_path.resolve():
            sys.exit("입력과 출력 이름이 같습니다. 피킹본은 __picks.json 으로 내주세요.")
        marked_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"판정 박은 레코드를 새로 썼습니다 → {marked_path.name} (입력 {pick_path.name} 은 그대로)")

    print(f"추출기 {engine}{' + 단별 읽기' if col_pages else ''}{' + 단 경계 읽기' if out['gutter_haystacks'] else ''}{' + 글꼴 글자표 읽기' if font_map['on'] else ''} · {len(pages)}쪽 · 텍스트 없는 쪽 {empty} · 서식 {shape}")
    if empty and empty >= len(pages) / 2:
        print("  ※ 텍스트가 거의 안 나옵니다. 스캔본이고 OCR 이 필요합니다.")
    print(f"쪽 보정 {offset:+d} ({offset_from})")
    print(f"{'id':<7}{'판정':<12}{'쪽':<7}{'쪽맞음':<8}{'경계':<6}{'적중':<7}앞 34자")
    for r in results:
        pg = r["printed_page"] or r["pdf_page"] or "-"
        pm = {True: "o", False: "X", None: "-"}[r["page_match"]]
        fm = "!" if r.get("format_flags") else " "
        print(f"{r['id']:<7}{r['verdict']:<12}{str(pg):<7}{pm:<8}{fm:<6}{str(r['match_ratio']):<7}{r['text'][:34]}")
    print(f"\n{out['summary']}")
    if unc_results:
        print(f"uncertain {len(unc_results)}건: {out['uncertain_summary']}")
        for r in unc_results:
            if r["verdict"] not in ("FOUND", "FOUND_OCR") or r["page_match"] is False:
                print(f"  {r['id']}: {r['verdict']} 쪽맞음={r['page_match']} {r['text'][:34]}")
    if flagged:
        print(f"문장 경계 깨짐 {len(flagged)}건 — 글자층에는 있으나 그대로 실으면 안 된다:")
        for f in flagged:
            print(f"  {f['id']}: {', '.join(f['flags'])} — {' / '.join(f['found'])}")
        print("  ※ 판정은 그대로다. 다시 긁어서 경계를 바로잡는다.")
    if mismatch:
        print(f"쪽번호 어긋남 {len(mismatch)}건 — 작업자가 적은 쪽과 계산값이 다르다:")
        for m in mismatch:
            print(f"  {m['id']}: 적음 {m['claimed']} · 계산 {m['computed']}")
        print("  ※ 판정은 그대로다. 문장이 PDF 안에 있는가와 쪽을 바르게 적었는가는 다른 물음이다.")
    if no_claim:
        print(f"쪽번호를 안 적은 pick {len(no_claim)}건: {no_claim[:20]}")
    cov = out["page_coverage"]
    print(f"집힌 쪽 {len(cov['pages_picked'])} · 아무도 안 집은 쪽 {len(cov['pages_untouched'])}: "
          f"{cov['pages_untouched'][:40]}")
    print(f"PDF 안에 있음 {len(out['in_pdf'])} · 아님 {len(out['not_in_pdf'])}  →  보고서 {out_path.name}")
    print("  ※ 이 판정은 '이 PDF 글자층 안에 있다'는 뜻이다. 철자가 책과 같은지는 말하지 않는다.")


if __name__ == "__main__":
    main()
