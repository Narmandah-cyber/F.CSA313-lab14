"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, is_placeholder, k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []



# ------------------------------------------------------------------ Uniqueness (U2)
def test_u2_same_id_other_person_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert [(n, why[:2]) for n, why in check_uniqueness(rows)] == [(3, "U2")]


def test_u2_same_id_same_person_other_field_is_not_u2():
    # Ижил хүн (ижил овог, нэр) өөр утастай — U2 биш, яг ижил мөр ч биш
    rows = rows_of(row(), row(ext_phone="5678"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
def test_c1_required_email_empty_is_found():
    assert [n for n, _ in check_completeness(rows_of(row(email="")))] == [2]


@pytest.mark.parametrize("value", ["-", "0", " ", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c2_optional_placeholder_is_found(value):
    # 'байхгvй' — кирилл «ү»-ийн оронд латин «v» (нүдэнд ижил харагдана)
    assert [why[:2] for _, why in check_completeness(rows_of(row(room=value)))] == ["C2"]


def test_completeness_clean_and_truly_empty_optional_is_not_counted():
    assert check_completeness(rows_of(row(), row(staff_id="S10002", room="", ext_phone=""))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("email,code", [
    ("a.b@example", "V3"), ("a@@example.edu", "V3"), ("a.bexample.edu", "V3"),
    ("a@example.edu.", "V3"), ("a@example.edu; b@example.edu", "V2"),
    ("a@example.edu, b@example.edu", "V2"), ("a@example.edu b@example.edu", "V2"),
])
def test_validity_email_errors_are_found(email, code):
    assert [why[:2] for _, why in check_validity(rows_of(row(email=email)))] == [code]


@pytest.mark.parametrize("hire", ["2019/03/15", "15.03.2019", "2026-13-01"])
def test_v6_bad_date_format_is_found(hire):
    assert [why[:2] for _, why in check_validity(rows_of(row(hire_date=hire)))] == ["V6"]


def test_v7_hire_date_boundary():
    # as-of = 2026-09-01: тэр өдөр өөрөө хүчинтэй, дараагийн өдөр — зөрчил
    rows = rows_of(row(hire_date="2026-09-01"), row(staff_id="S10002", hire_date="2026-09-02"))
    assert [(n, why[:2]) for n, why in check_validity(rows)] == [(3, "V7")]


def test_validity_clean_row_and_placeholder_email_not_double_counted():
    # Хоосон email нь Completeness-ийн зөрчил — Validity-д давхар тоолохгүй
    assert check_validity(rows_of(row(), row(staff_id="S10002", email="", room="321а"))) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("name", ["Tэмүүлэн", "Эpдэнэ", "Жaргал"])
def test_s1_latin_lookalike_letter_is_found(name):
    # T (U+0054), p (U+0070), a (U+0061) — кирилл Т, р, а-тай нүдэнд ижил
    assert [why[:2] for _, why in check_consistency(rows_of(row(firstname=name)))] == ["S1"]


@pytest.mark.parametrize("name", [" Сүх", "Номин ", "Нямдорж  "])
def test_s2_extra_spaces_are_found(name):
    assert [why[:2] for _, why in check_consistency(rows_of(row(lastname=name)))] == ["S2"]


@pytest.mark.parametrize("edu", ["MSc", "Master", "магистр", "Магистр ", "Бакалавр.", "Доктор (Ph.D)"])
def test_s4_non_standard_education_is_found(edu):
    assert [why[:2] for _, why in check_consistency(rows_of(row(education=edu)))] == ["S4"]


def test_consistency_clean_rows_and_hyphen_name_not_counted():
    rows = rows_of(row(), row(staff_id="S10002", lastname="Бат-Эрдэнэ", education="Доктор"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a2_unit_name_mismatch_is_found():
    rows = rows_of(row(unit_id="U02", unit_name="Компьютерийн ухааны тэнхим"))
    assert [why[:2] for _, why in check_accuracy(rows, UNITS)] == ["A2"]


def test_a1_unknown_unit_is_found_and_clean_row_is_not():
    rows = rows_of(row(), row(staff_id="S10002", unit_id="U99"))
    assert [(n, why[:2]) for n, why in check_accuracy(rows, UNITS)] == [(3, "A1")]


# ------------------------------------------------------------------ Timeliness
def test_t1_boundary_2024_09_01():
    # Толь: «< 2024-09-01» бол хуучирсан. 2024-09-01 өөрөө хуучираагүй, 2024-08-31 — хуучирсан
    rows = rows_of(row(updated_at="2024-09-01"), row(staff_id="S10002", updated_at="2024-08-31"))
    assert [n for n, _ in check_timeliness(rows)] == [3]


def test_timeliness_invalid_date_is_not_double_counted():
    # Буруу форматтай огноо нь Validity — Timeliness-д тоолохгүй
    assert check_timeliness(rows_of(row(updated_at="2019/01/01"))) == []


# ------------------------------------------------------------------ туслах ба k-anonymity
def test_placeholder_helper():
    assert is_placeholder("  ") and is_placeholder("Мэдээлэл байхгүй") and not is_placeholder("304")


def test_k_anonymity_finds_unique_combination_only():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", job_title="Профессор"))
    assert k_anonymity(rows) == [4]
