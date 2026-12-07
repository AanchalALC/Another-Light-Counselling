# Data + choices fix: the taxonomy landed in 0016/0018 (Trauma Therapy /
# Identity Affirming & Sex-Positive Therapy / Addiction & Recovery / Anxiety,
# Depression & Mood Support / Relationship & Couples Therapy) drifted from the
# approved services-page brief (servicepage-suggestion-ALC.pdf), which specifies
# exactly these 4 categories:
#   Trauma Recovery & Healing Therapies
#   Individual Mental Health & Emotional Wellbeing
#   Relationship & Couples Counselling
#   Gender, Sexuality & Identity Affirming Therapy
# This migration restores that taxonomy and reassigns every service (including
# Eating Disorder, Addictions and Poly Relationships, which had drifted into
# the wrong group) to match the brief.

from django.db import migrations, models

SLUG_TO_CATEGORY = {
    'trauma-therapy': 'trauma-recovery',
    'EMDR-therapy': 'trauma-recovery',
    'Internal-Family-Systems-Therapy': 'trauma-recovery',
    'Compassionate-Inquiry-Therapy': 'trauma-recovery',
    'integral-somatic-psychology': 'trauma-recovery',
    'brainspotting-therapy': 'trauma-recovery',

    'Eating-Disorder': 'mental-health-wellbeing',
    'Anxiety-Therapy': 'mental-health-wellbeing',
    'Depression-Counselling': 'mental-health-wellbeing',
    'Panic-Attack': 'mental-health-wellbeing',
    'addictions-therapy': 'mental-health-wellbeing',

    'couple-therapy': 'relationship-couples',
    'poly-relationships-counselling': 'relationship-couples',

    'queer-affirmative-therapy': 'gender-identity',
    'kink-affirmative-therapy': 'gender-identity',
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
        ('main', '0020_add_isp_brainspotting'),
    ]

    operations = [
        migrations.AlterField(
            model_name='service',
            name='category',
            field=models.CharField(
                blank=True,
                choices=[
                    ('trauma-recovery', 'Trauma Recovery & Healing Therapies'),
                    ('mental-health-wellbeing', 'Individual Mental Health & Emotional Wellbeing'),
                    ('relationship-couples', 'Relationship & Couples Counselling'),
                    ('gender-identity', 'Gender, Sexuality & Identity Affirming Therapy'),
                ],
                default='',
                help_text='Which group this service appears under on the Services hub and nav dropdown.',
                max_length=30,
            ),
        ),
        migrations.RunPython(populate_categories, noop_reverse),
    ]
