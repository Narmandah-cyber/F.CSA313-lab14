#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ туслах
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
    "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер",
}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
STALE_BEFORE = date(2024, 9, 1)          # толь: updated_at < 2024-09-01 бол хуучирсан
CYRILLIC_NAME = re.compile(r"[А-Яа-яЁёӨөҮү]+(-[А-Яа-яЁёӨөҮү]+)*")
EMAIL = re.compile(r"[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def is_placeholder(value):
    """Толины «Дутуу утгын тохиролцоо»: хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй'.
    'байхгүй'-г гарнаас буруу үсгээр (латин v = кирилл ү) бичсэн хувилбарыг ч таньна."""
    v = value.strip().lower().replace("v", "ү")
    return v in ("", "-", "0", "мэдээлэл байхгүй")


def parse_date(value):
    """YYYY-MM-DD хэлбэртэй, бодит огноо бол date, эс бөгөөс None."""
    if not DATE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: бүх талбараараа өмнөх мөртэй ижил (доод мөр нь зөрчил).
    U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон (доод мөр нь зөрчил)."""
    found = []
    seen = set()
    owner = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        else:
            name = (r["lastname"].strip(), r["firstname"].strip())
            sid = r["staff_id"]
            if sid in owner and owner[sid][1] != name:
                found.append((n, f"U2 {sid} мөр {owner[sid][0]}-д өөр хүнд олгогдсон"))
            owner.setdefault(sid, (n, name))
        seen.add(key)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбар хоосон эсвэл орлуулагч утгатай.
    C2: заавал биш талбар (ext_phone, room) орлуулагч утгатай ('0', '-', зөвхөн зай,
        'мэдээлэл байхгүй'). Жинхэнэ хоосон утгыг ("") заавал биш талбарт зөвшөөрнө."""
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_placeholder(r[f]):
                found.append((n, f"C1 {f} хоосон/орлуулагч ({r[f]!r})"))
        for f in OPTIONAL:
            if r[f] != "" and is_placeholder(r[f]):
                found.append((n, f"C2 {f} орлуулагч утга ({r[f]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат/муж — утга байгаа (орлуулагч биш) үед л шалгана (Completeness-тэй давхардуулахгүй).
    V1 staff_id 'S'+5 орон; V2 email: нэг нүдэнд яг нэг хаяг; V3 email формат;
    V4 ext_phone яг 4 орон; V5 room 3 орон (+ нэг кирилл жижиг үсэг);
    V6 огноо YYYY-MM-DD бодит огноо биш; V7 hire_date as-of (2026-09-01)-ээс хойш."""
    found = []
    for n, r in rows:
        if not is_placeholder(r["staff_id"]) and not re.fullmatch(r"S\d{5}", r["staff_id"]):
            found.append((n, f"V1 staff_id формат ({r['staff_id']!r})"))
        email = r["email"]
        if not is_placeholder(email):
            if len(EMAIL.findall(email)) > 1 or re.search(r"[,;]|\S\s+\S", email.strip()):
                found.append((n, f"V2 нэг нүдэнд олон email ({email!r})"))
            elif not EMAIL.fullmatch(email):
                found.append((n, f"V3 email формат ({email!r})"))
        phone = r["ext_phone"]
        if phone != "" and not is_placeholder(phone) and not re.fullmatch(r"\d{4}", phone):
            found.append((n, f"V4 ext_phone 4 орон биш ({phone!r})"))
        room = r["room"]
        if room != "" and not is_placeholder(room) and not re.fullmatch(r"\d{3}[а-яөүё]?", room):
            found.append((n, f"V5 room формат ({room!r})"))
        for f in ("hire_date", "updated_at"):
            if is_placeholder(r[f]):
                continue
            d = parse_date(r[f])
            if d is None:
                found.append((n, f"V6 {f} YYYY-MM-DD бодит огноо биш ({r[f]!r})"))
            elif f == "hire_date" and d > AS_OF:
                found.append((n, f"V7 hire_date as-of-оос хойш ({r[f]})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """S1 овог/нэр зөвхөн кирилл (+ '-') биш — нүдэнд ижил харагдах латин үсэг (T, p, a ...);
    S2 овог/нэрийн эхэнд/төгсгөлд/дотор илүү зай;
    S3 job_title хяналттай жагсаалтаас гадуур; S4 education яг 'Бакалавр/Магистр/Доктор' биш."""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            v = r[f]
            if is_placeholder(v):
                continue
            if v != v.strip() or "  " in v:
                found.append((n, f"S2 {f} илүү зай ({v!r})"))
            if not CYRILLIC_NAME.fullmatch(v.strip()):
                latin = "".join(ch for ch in v if ch.isascii() and ch.isalpha())
                found.append((n, f"S1 {f} кирилл биш тэмдэгт {latin!r} ({v!r})"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"S3 job_title жагсаалтад байхгүй ({r['job_title']!r})"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"S4 education стандарт бус ({r['education']!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 unit_id units.csv-д байхгүй; A2 unit_name нь тухайн unit_id-ийн нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад байхгүй ({uid!r})"))
        elif not is_placeholder(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid} нь {units[uid]!r}, гэтэл {r['unit_name']!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 updated_at < 2024-09-01 (as-of-оос 2 жилээс илүү шинэчлэгдээгүй). Огноо хүчинтэй үед л."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at хуучирсан ({r['updated_at']})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combos = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[q] for q in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
