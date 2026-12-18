import pytest
import validators


# --- is_valid_email tests (written against SPECIFICATION, not implementation) ---
# Спецификацийн тодорхойгүй хэсгүүд:
# 1. "test.com домэйныг хүлээж авахгүй" гэдэг нь зөвхөн яг `test.com` домэйныг хэлж байна уу,
#    эсвэл `sub.test.com` зэрэг дэд домэйнуудыг мөн хамааруулах уу?
# 2. Домэйны хэсэгт `.`-ийн өмнө/хойно хоосон тэмдэгт байх эсэх (жнь: `a@.com`, `a@b.`),
#    мөн `None`, `int` зэрэг биш төрлийн оролтод exception гаргах уу эсвэл `False` буцаах уу?
# 3. Олон `@` үед "domain"-ийг сүүлийн `@`-аас хойш гэж үзэх үү, эхний `@`-аас хойш гэж үзэх үү?


@pytest.mark.parametrize(
    "email",
    [
        "a@b.co",
        "user.name+tag@example.org",
        "x@sub.domain.mn",
        "u@a.b",
    ],
)
def test_is_valid_email_valid(email):
    assert validators.is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        # Зааг утгууд ба 1-р шаардлага: '@' яг нэг байх
        "",
        "plainaddress",
        "a@@b.com",
        "a@b@c.com",
        "@",
        # 2-р шаардлага: '@'-ийн дараа дор хаяж нэг '.'
        "user@localhost",
        "user@testcom",
        "user@",
        # 3-р шаардлага: '@'-ийн өмнөх хэсэг хоосон биш
        "@domain.com",
        "@b.co",
        # 4-р шаардлага: test.com домэйныг хүлээж авахгүй
        "user@test.com",
        "ADMIN@TEST.COM",
    ],
)
def test_is_valid_email_invalid_per_spec(email):
    assert validators.is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        "user@sub.test.com",  # Спецификаци тодорхойгүй: дэд домэйны дүрэм тодорхойгүй
    ],
)
def test_is_valid_email_subdomain_of_test_com_ambiguous(email):
    # ЗАСВАР (Ажил 2c): спецификаци «test.com домэйныг» гэж яг тэр домэйныг нэрлэсэн тул
    # sub.test.com-ийг өөр домэйн гэж тайлбарлав (README, Ажил 2-ын хүснэгт) -> True.
    assert validators.is_valid_email(email) is True


# ЗАСВАР (Ажил 2c): ["a@b.com"] (жагсаалт) хасав — спецификаци оролтыг и-мэйлийн мөр гэж
# тодорхойлсон, жагсаалтад exception шидэх гэрээ байхгүй; AI-ийн зохиосон хүлээлт (тестийн алдаа).
@pytest.mark.parametrize("bad_input", [None, 123])
def test_is_valid_email_non_string_error_path(bad_input):
    # Спецификаци тодорхойгүй: TypeError гаргах уу эсвэл False буцаах уу?
    with pytest.raises((TypeError, AttributeError)):
        validators.is_valid_email(bad_input)


# --- password_strength tests ---
# Спецификацийн тодорхойгүй хэсэг:
# - Урт >= 8, тоо БА үсэгтэй үед тусгай тэмдэгт (punctuation/symbol) шаардах эсэх нь тодорхойгүй.
# - `None` эсвэл `int` оролтод ямар алдаа гаргах нь тодорхойгүй.


@pytest.mark.parametrize(
    "pw",
    [
        "",
        "a",
        "1",
        "1234567",     # урт 7 (зааг утга: < 8)
        "abcdefg",     # урт 7
        "a1b2c3d",     # урт 7, тоо + үсэгтэй ч урт < 8
    ],
)
def test_password_strength_weak_boundary(pw):
    assert validators.password_strength(pw) == "weak"


@pytest.mark.parametrize(
    "pw",
    [
        "aaaaaaaa",    # урт 8 (зааг утга: >= 8), тоо дутуу
        "12345678",    # урт 8, үсэг дутуу
        "        ",    # урт 8, тоо ч үсэг ч үгүй
        "!@#$%^&*",    # урт 8, зөвхөн тэмдэгт
    ],
)
def test_password_strength_medium_boundary(pw):
    assert validators.password_strength(pw) == "medium"


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefg1",    # урт 8 (зааг утга: >= 8), 1 тоо + үсэг
        "1abcdefg",    # урт 8, эхэндээ тоо
        "Pass1234",    # урт 8, том/жижиг үсэг + тоо
        "P@ssw0rd!",   # урт > 8, тусгай тэмдэгттэй (тодорхойгүй зааг)
    ],
)
def test_password_strength_strong_boundary(pw):
    assert validators.password_strength(pw) == "strong"


@pytest.mark.parametrize("bad_pw", [None, 12345678])
def test_password_strength_invalid_type_error_path(bad_pw):
    with pytest.raises(TypeError):
        validators.password_strength(bad_pw)
