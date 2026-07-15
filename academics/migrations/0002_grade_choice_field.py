from django.db import migrations, models
import django.utils.timezone


def decimal_to_choice_string(apps, schema_editor):
    """Convert existing Decimal grade values (e.g. Decimal('1.75')) to the
    matching fixed-choice string ('1.75'). Ungraded (null) rows become ''."""
    Grade = apps.get_model("academics", "Grade")
    for grade in Grade.objects.all():
        raw = grade.grade_value
        if raw is None:
            grade.grade_value_new = ""
        else:
            # format Decimal consistently as e.g. "1.75" or "5.00"
            grade.grade_value_new = format(raw, ".2f")
        grade.save(update_fields=["grade_value_new"])


def choice_string_to_decimal(apps, schema_editor):
    """Reverse: best-effort conversion back to Decimal (letter codes become null)."""
    Grade = apps.get_model("academics", "Grade")
    numeric_values = {"1.00", "1.25", "1.50", "1.75", "2.00", "2.25",
                       "2.50", "2.75", "3.00", "4.00", "5.00"}
    for grade in Grade.objects.all():
        val = grade.grade_value_new
        grade.grade_value = val if val in numeric_values else None
        grade.save(update_fields=["grade_value"])


class Migration(migrations.Migration):

    dependencies = [
        ("academics", "0001_initial"),
    ]

    operations = [
        # 1. Add a temporary new-format column
        migrations.AddField(
            model_name="grade",
            name="grade_value_new",
            field=models.CharField(max_length=5, blank=True, default=""),
        ),
        # 2. Populate it from the old Decimal column
        migrations.RunPython(decimal_to_choice_string, choice_string_to_decimal),
        # 3. Drop the old Decimal column
        migrations.RemoveField(
            model_name="grade",
            name="grade_value",
        ),
        # 4. Rename the new column into place with the final field definition
        migrations.RenameField(
            model_name="grade",
            old_name="grade_value_new",
            new_name="grade_value",
        ),
        migrations.AlterField(
            model_name="grade",
            name="grade_value",
            field=models.CharField(
                blank=True,
                choices=[
                    ("1.00", "1.00"), ("1.25", "1.25"), ("1.50", "1.50"), ("1.75", "1.75"),
                    ("2.00", "2.00"), ("2.25", "2.25"), ("2.50", "2.50"), ("2.75", "2.75"),
                    ("3.00", "3.00"), ("4.00", "4.00"), ("5.00", "5.00"),
                    ("INC", "INC — Incomplete"), ("DRP", "DRP — Dropped"),
                    ("W", "W — Withdrawn"), ("NG", "NG — No Grade"),
                ],
                help_text="Philippine scale 1.00-5.00, or INC/DRP/W/NG. Blank = ungraded.",
                max_length=5,
            ),
        ),
        # 5. Update remarks help text
        migrations.AlterField(
            model_name="grade",
            name="remarks",
            field=models.CharField(blank=True, help_text="Optional free-text note", max_length=100),
        ),
        # 6. Add audit timestamps
        migrations.AddField(
            model_name="grade",
            name="date_encoded",
            field=models.DateTimeField(auto_now_add=True, default=django.utils.timezone.now),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="grade",
            name="date_updated",
            field=models.DateTimeField(auto_now=True),
        ),
    ]
