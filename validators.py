"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    # Дүрэм 1: '@' яг НЭГ байх ёстой (өмнө нь зөвхөн байгаа эсэхийг шалгадаг байсан)
    if email.count("@") != 1:
        return False
    local, domain = email.split("@")
    # Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш
    if not local:
        return False
    # Дүрэм 2: '@'-ийн дараах хэсэгт дор хаяж нэг '.'
    if "." not in domain:
        return False
    # Дүрэм 4: test.com домэйн. Домэйн нэр том/жижиг үсгээс үл хамаардаг тул (RFC 1035 2.3.3)
    # TEST.COM-ийг ч хүлээж авахгүй; дэд домэйн (sub.test.com) нь өөр домэйн — README-г үз.
    if domain.lower() == "test.com":
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
