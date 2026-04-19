from django.db import migrations

CATEGORIES = [
    {"name": "Office Expenses",   "description": "Rent, lease, electricity, water, internet, maintenance, office supplies, transport, etc."},
    {"name": "Employee Expenses", "description": "Salaries, allowances, bonuses, PF/ESI, insurance, attendance bonus, other employee costs."},
    {"name": "Trainer Expenses",  "description": "Trainer salaries, training payments, training materials, travel/accommodation, trainer allowances, other trainer costs."},
    {"name": "Project Expenses",  "description": "Project materials, software/tools, travel, outsourcing costs, other project-related costs."},
    {"name": "Other Expenses",    "description": "Any other general business expenses not covered by the above categories."},
]

def seed_categories(apps, schema_editor):
    ExpenseCategory = apps.get_model("finance", "ExpenseCategory")
    for cat in CATEGORIES:
        ExpenseCategory.objects.get_or_create(name=cat["name"], defaults={"description": cat["description"]})

def reverse_seed(apps, schema_editor):
    ExpenseCategory = apps.get_model("finance", "ExpenseCategory")
    names = [c["name"] for c in CATEGORIES]
    ExpenseCategory.objects.filter(name__in=names).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("finance", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_categories, reverse_seed),
    ]
