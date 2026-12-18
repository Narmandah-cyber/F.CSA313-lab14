# Ажил 2 — Код → нэгжийн тест (зөрүү илрүүлэлт)

| | |
|---|---|
| AI | Google Gemini (gemini.google.com), горим **Auto** |
| Огноо | 2026-12-18, ≈ 15:55–16:05 (Asia/Ulaanbaatar) |
| Чат | Хоёр тусдаа ШИНЭ чат: А — зөвхөн код (docstring-гүй), Б — бүтэн файл (спецификацитай) |

## Чат А — зөвхөн код (туршилт) → `tests_ai_code_only/test_validators.py`

### Prompt

````
Доорх Python модульд pytest тестүүд бич. Тестүүдийг нэг файлд бич, модулийг "import validators" гэж импортло, parametrize ашигла. Зөвхөн Python кодыг гарга.

```python
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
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
```
````

### AI-ийн гаралт

Өөрчлөлтгүйгээр `tests_ai_code_only/test_validators.py`-д хадгалсан (17 тест: и-мэйл 8, нууц үг 9).

## Чат Б — бүтэн файл → `tests_ai/test_validators.py`

### Prompt

```
Доорх Python модулийн docstring нь СПЕЦИФИКАЦИ, функцүүд нь хэрэгжүүлэлт. Энэ модульд pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Хэрэв код спецификациас зөрвөл тестийг КОДЫН биш, СПЕЦИФИКАЦИЙН дагуу бич. Спецификаци тодорхойгүй газрыг тайлбар (comment) болгон тэмдэглэ. Тестүүдийг нэг файлд бич, модулийг "import validators" гэж импортло. Зөвхөн Python кодыг гарга.
```

Дараа нь `validators.py`-ийн бүтэн агуулгыг (docstring + код) хуулж өгсөн.

### AI-ийн гаралт

Анхны хувилбарыг өөрчлөлтгүйгээр `tests_ai/test_validators.py`-д хадгалж «Ажил 2a» commit-д
оруулсан (36 тест). Gemini тестийн файл дотроо спецификацийн тодорхойгүй 3 газрыг тайлбар
болгон тэмдэглэсэн (дэд домэйн `sub.test.com`, `a@.com` / `a@b.` хэлбэр ба мөр биш төрөл,
олон `@`-тай үеийн домэйн). Хожмын засвар (Ажил 2c) файл дотор `ЗАСВАР (Ажил 2c)` гэж
тэмдэглэгдсэн; анхны хувилбарыг git түүхээс харж болно.
