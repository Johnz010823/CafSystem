from decimal import Decimal, ROUND_HALF_UP

from django.db import migrations, models

NUMERIC_GRADE_CHOICES = [
    (str(Decimal("1.0") + Decimal("0.1") * i), str(Decimal("1.0") + Decimal("0.1") * i))
    for i in range(41)  # 1.0, 1.1, 1.2, ... 5.0
]
GRADE_CHOICES = NUMERIC_GRADE_CHOICES + [
    ("INC", "INC — Incomplete"),
    ("DRP", "DRP — Dropped"),
    ("W", "W — Withdrawn"),
    ("NG", "NG — No Grade"),
]
NUMERIC_GRADE_VALUES = {code for code, _ in NUMERIC_GRADE_CHOICES}
LETTER_CODES = {"INC", "DRP", "W", "NG"}


def reformat_to_tenths(apps, schema_editor):
    """Convert any existing grade_value (e.g. '1.75', '2.00') to the nearest
    0.1-increment string (e.g. '1.8', '2.0'). Letter codes and blanks are untouched."""
    Grade = apps.get_model("academics", "Grade")
    for grade in Grade.objects.all():
        val = grade.grade_value
        if not val or val in LETTER_CODES:
            continue
        try:
            as_decimal = Decimal(val)
        except Exception:
            continue
        rounded = (as_decimal * 10).quantize(Decimal("1"), rounding=ROUND_HALF_UP) / 10
        new_val = str(rounded.quantize(Decimal("1.0")))
        if new_val != val:
            grade.grade_value = new_val
            grade.save(update_fields=["grade_value"])


def noop_reverse(apps, schema_editor):
    """No reliable reverse mapping back to the old .25-increment scale."""
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("academics", "0002_grade_choice_field"),
    ]

    operations = [
        migrations.RunPython(reformat_to_tenths, noop_reverse),
        migrations.AlterField(
            model_name="grade",
            name="grade_value",
            field=models.CharField(
                blank=True,
                choices=GRADE_CHOICES,
                help_text="Scale 1.0-5.0 in 0.1 increments, or INC/DRP/W/NG. Blank = ungraded.",
                max_length=5,
            ),
        ),
    ]
