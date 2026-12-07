# Data migration: seeds the Services hub's "Why Choose Us", "Our Therapy
# Process", and curated FAQ content straight from the approved SEO brief
# (servicepage-suggestion-ALC.pdf), so the hub sections render without
# requiring manual admin data entry first. All of this remains editable
# in admin afterwards (ServicesHubPage singleton, FAQ list).

from django.db import migrations

WHY_CHOOSE_INTRO = "Every session is grounded in real clinical training and genuine care."
WHY_CHOOSE_POINTS = "\n".join([
    "Experienced therapists",
    "Evidence-based approaches",
    "Safe & confidential space",
    "Online & offline sessions",
    "Personalized care",
])

PROCESS_STEPS = [
    ("Book Session", "Reach out via WhatsApp or the contact form to get started."),
    ("Initial Assessment", "We take time to understand what you're looking for support with."),
    ("Personalised Therapy Plan", "Your therapist tailors an approach around your goals."),
    ("Ongoing Support", "Continued care as you grow, at a pace that works for you."),
]

HUB_FAQS = [
    (
        "Which therapy is right for me?",
        "<p>Every person's needs are different, so we start with a conversation to understand "
        "what you're looking for and match you with the therapist and modality that fits best.</p>",
    ),
    (
        "Can I book online sessions?",
        "<p>Yes — all of our services are available online across India, in addition to "
        "in-person sessions in Mumbai.</p>",
    ),
    (
        "How do I choose the right therapist?",
        "<p>You can browse therapist profiles on our Meet the Team page, or simply reach out "
        "and we'll help you find the right fit based on what you're looking for.</p>",
    ),
    (
        "What happens during the first session?",
        "<p>Your first session is a space to share what's bringing you to therapy, ask questions, "
        "and get a feel for whether the therapist is the right fit for you — there's no pressure "
        "to have everything figured out.</p>",
    ),
]


def seed_hub_content(apps, schema_editor):
    ServicesHubPage = apps.get_model('main', 'ServicesHubPage')
    FAQ = apps.get_model('main', 'FAQ')

    hub, _ = ServicesHubPage.objects.get_or_create(pk=1)
    hub.why_choose_intro = WHY_CHOOSE_INTRO
    hub.why_choose_points = WHY_CHOOSE_POINTS
    for i, (title, detail) in enumerate(PROCESS_STEPS, start=1):
        setattr(hub, 'process_step{}_title'.format(i), title)
        setattr(hub, 'process_step{}_detail'.format(i), detail)
    hub.save()

    for question, answer in HUB_FAQS:
        FAQ.objects.get_or_create(
            site_id=1, question=question,
            defaults={'answer': answer, 'show_on_services_hub': True},
        )


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0018_auto_20260822_2259'),
    ]

    operations = [
        migrations.RunPython(seed_hub_content, noop_reverse),
    ]
