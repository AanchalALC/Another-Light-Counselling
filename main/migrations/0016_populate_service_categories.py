# Data migration: assigns the approved category taxonomy to the 13 existing
# Service rows by exact slug match. Additive/data-only — no schema changes,
# no slug renames. New rows (e.g. ISP, Brainspotting) are categorized directly
# via admin when created, so they're not listed here.
#
# Taxonomy per the "Modalities" nav-structure slide: all 13 existing services
# are modality-type therapies, so this is the real hub/nav grouping.
#   Trauma Therapy
#   Identity Affirming & Sex-Positive Therapy (incl. Poly/non-monogamous)
#   Addiction & Recovery
#   Anxiety, Depression & Mood Support
#   Relationship & Couples Therapy

from django.db import migrations

SLUG_TO_CATEGORY = {
    'trauma-therapy': 'trauma-therapy',
    'EMDR-therapy': 'trauma-therapy',
    'Internal-Family-Systems-Therapy': 'trauma-therapy',
    'Compassionate-Inquiry-Therapy': 'trauma-therapy',
    'Eating-Disorder': 'trauma-therapy',

    'queer-affirmative-therapy': 'identity-affirming',
    'kink-affirmative-therapy': 'identity-affirming',
    'poly-relationships-counselling': 'identity-affirming',

    'addictions-therapy': 'addiction-recovery',

    'Anxiety-Therapy': 'anxiety-depression-mood',
    'Depression-Counselling': 'anxiety-depression-mood',
    'Panic-Attack': 'anxiety-depression-mood',

    'couple-therapy': 'relationship-couples',
}


def populate_categories(apps, schema_editor):
    Service = apps.get_model('main', 'Service')
    for slug, category in SLUG_TO_CATEGORY.items():
        Service.objects.filter(slug=slug).update(category=category)


def noop_reverse(apps, schema_editor):
    # Reversible as a no-op: category is additive and blank-by-default,
    # clearing it back out isn't a meaningful "undo" worth performing.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0015_service_restructure'),
    ]

    operations = [
        migrations.RunPython(populate_categories, noop_reverse),
    ]
