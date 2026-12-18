import csv
import sys

path = sys.argv[1]

issues = []
emails = {}
row_count = 0
fields = ["name", "email", "age", "country", "role"]

with open(path, encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)

    for line, row in enumerate(reader, start=2):
        row_count += 1

        for field in fields:
            if not (row.get(field) or "").strip():
                issues.append(f"Мөр {line}: {field} хоосон")

        email = row.get("email") or ""

        if email.strip():
            email_key = email.strip().lower()

            if email_key not in emails:
                emails[email_key] = []

            emails[email_key].append(line)

            if email.count("@") != 1 or len(email.split()) != 1 or email != email.strip():
                issues.append(f"Мөр {line}: {email} — буруу формат")
            else:
                name, domain = email.split("@")

                if name == "" or "." not in domain or domain.startswith(".") or domain.endswith("."):
                    issues.append(f"Мөр {line}: {email} — буруу формат")

        age = (row.get("age") or "").strip()

        if age:
            try:
                number = int(age)

                if not (0 < number < 120):
                    issues.append(f"Мөр {line}: age={age} — мужаас гадуур")
            except ValueError:
                issues.append(f"Мөр {line}: age={age} — тоо биш")

print(f"Өгөгдлийн мөрийн тоо: {row_count}")

if row_count != 20:
    issues.append(f"Мөрийн тоо {row_count} байна, 20 байх ёстой")

for email in emails:
    if len(emails[email]) > 1:
        line_numbers = []

        for number in emails[email]:
            line_numbers.append(str(number))

        lines = ", ".join(line_numbers)
        issues.append(f"Мөр {lines}: {email} давхардсан")

for issue in issues:
    print(issue)

print(f"Нийт: {len(issues)} асуудал")
