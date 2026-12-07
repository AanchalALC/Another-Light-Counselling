# Data migration: creates the Integral Somatic Psychology (ISP) and
# Brainspotting Therapy service rows from the approved copy docs
# (ISP-ALC.pdf, BSP-ALC.pdf). Both ship with is_published=False — the
# URLs 404 and stay out of nav/hub/sitemap until slugs get SEO sign-off
# and someone flips Published on in admin.

from django.db import migrations

ISP = {
    'slug': 'integral-somatic-psychology',
    'title': 'Integral Somatic Psychology (ISP) Therapy',
    'category': 'trauma-therapy',
    'meta_title': 'Integral Somatic Psychology Therapy | Another Light Counselling',
    'meta_description': (
        'Explore Integral Somatic Psychology (ISP) therapy at Another Light Counselling. '
        'A trauma-informed mind-body therapy for anxiety, trauma, and emotional healing.'
    ),
    'hero_subtitle': 'A trauma-informed mind-body therapy for anxiety, trauma, and emotional healing.',
    'content': """
<p>Sometimes, you've done the talking. You've understood the patterns. You've gained insight. Yet your body still feels anxious, disconnected, overwhelmed, or constantly on edge.</p>
<p>That's because healing doesn't always happen through thoughts alone. It also happens through the body.</p>
<p>At Another Light Counselling, we integrate Integral Somatic Psychology (ISP) as part of our trauma-informed therapeutic approach. As a body-based therapy and mind-body therapy, ISP recognizes that our emotions, relationships, beliefs, and nervous system are deeply interconnected. By gently working with both psychological experiences and bodily awareness, Somatic Psychology supports healing that feels more complete, embodied, and sustainable.</p>
<p>Whether you're experiencing trauma, anxiety, burnout, relationship challenges, or simply feeling disconnected from yourself, ISP therapy can help you reconnect with your body, regulate your nervous system, and build lasting emotional resilience.</p>
<h2>What is ISP Therapy?</h2>
<p>ISP Therapy is an evidence-informed therapy that combines contemporary psychology, neuroscience, attachment theory, mindfulness, and somatic awareness to support emotional healing.</p>
<p>Unlike therapies that focus only on thoughts or behaviours, somatic therapy acknowledges that our bodies also carry the impact of life's experiences. Stress, trauma, attachment wounds, and overwhelming emotions can become reflected in breathing patterns, muscle tension, posture, movement, and nervous system responses.</p>
<p>When life feels overwhelming, your mind and body naturally find ways to cope. The thoughts, emotions, behaviours, and physical responses you experience today may have once helped you manage stress, trauma, or difficult life experiences.</p>
<p>Integral Somatic Psychology invites us to understand these coping patterns with compassion, asking not, "What's wrong with you?" but "What have your mind and body learned in order to protect you?"</p>
""".strip(),
    'who_its_for': """
<p>Body-based, somatic therapy may be beneficial for individuals experiencing:</p>
<ul>
<li>Trauma and complex trauma (CPTSD)</li>
<li>Anxiety and panic</li>
<li>Chronic stress and burnout</li>
<li>Emotional numbness</li>
<li>Attachment wounds</li>
<li>Relationship difficulties</li>
<li>Grief and loss</li>
<li>Childhood emotional neglect</li>
<li>Low self-worth</li>
<li>Difficulty regulating emotions</li>
<li>Persistent feelings of being "stuck"</li>
<li>Nervous system dysregulation</li>
</ul>
<p>Somatic therapy for depression can help people reconnect with physical and emotional experiences that may feel difficult to access through conversation alone. Feelings such as heaviness, numbness, fatigue, or disconnection can be explored through gentle body awareness.</p>
<p>Somatic therapy for attachment issues explores these responses alongside thoughts, emotions, and relationship patterns.</p>
<p>Many clients who have tried traditional talk therapy also find ISP therapy helpful because it works with both emotional insight and embodied healing.</p>
""".strip(),
    'how_it_works': """
<p>Every session is collaborative and tailored to your unique needs.</p>
<p>Alongside conversation, your therapist may invite awareness of your body's natural responses, including:</p>
<ul>
<li>Breathing patterns</li>
<li>Muscle tension</li>
<li>Posture and movement</li>
<li>Physical sensations</li>
<li>Emotional shifts</li>
<li>Nervous system activation</li>
<li>Moments of ease, safety, or regulation</li>
</ul>
<p>Unlike approaches that encourage emotional catharsis or pushing through difficult experiences, mind-body therapy respects your nervous system's pace. The goal isn't simply to revisit painful memories. It is to help your body experience new patterns of safety, regulation, and connection.</p>
<p>This makes ISP therapy a gentle yet powerful approach for people who feel intellectually aware of their challenges but continue to experience them physically.</p>
""".strip(),
    'session_looks_like': '',
    'format_availability': '',
    'credibility_blurb': """
<p>At Another Light Counselling, we believe healing happens when the mind, body, and nervous system are all included in the therapeutic process. Rather than relying on a single modality, we thoughtfully integrate Integral Somatic Psychology with other evidence-based approaches such as EMDR, Internal Family Systems (IFS), Compassionate Inquiry, attachment-informed therapy, and trauma-informed psychotherapy depending on what best supports your goals.</p>
<p>Our therapists are trained to work with both emotional experiences and the body's wisdom in a way that is compassionate, collaborative, and evidence-informed. When you choose somatic therapy at Another Light Counselling, you can expect:</p>
<ul>
<li>A trauma-informed and queer-affirmative approach</li>
<li>Therapy that supports nervous system regulation</li>
<li>A safe and non-judgemental therapeutic relationship</li>
<li>Integration of body awareness with emotional processing</li>
<li>Personalized treatment based on your unique needs</li>
<li>An evidence-informed mind-body therapy approach</li>
</ul>
<p>We don't believe healing is about "fixing" you. We believe it's about helping your mind and body reconnect in ways that foster resilience, self-compassion, and lasting change.</p>
""".strip(),
}

BRAINSPOTTING = {
    'slug': 'brainspotting-therapy',
    'title': 'Brainspotting Therapy',
    'category': 'trauma-therapy',
    'meta_title': 'Certified Therapist for Brainspotting | Another Light Counselling',
    'meta_description': (
        'Heal with a certified Brainspotting therapist at Another Light Counselling. '
        'Online therapy for anxiety, childhood trauma, PTSD, and emotional healing.'
    ),
    'hero_subtitle': 'A gentle, brain-based and body-based therapy that helps your brain process experiences beyond words.',
    'content': """
<p>You don't have to remember everything to heal. And you don't have to explain everything for your pain to be real.</p>
<p>Perhaps you've spent years trying to understand why your anxiety keeps returning. Why does your body still freeze in certain situations? Why do you overthink, shut down, people-please, or feel emotionally overwhelmed even when life seems "fine"?</p>
<p>The truth is, your brain and body are incredibly intelligent. Every response that helped you cope with stress, trauma, or painful life experiences was once your mind's way of protecting you. But when those coping patterns continue long after the danger has passed, they can begin to affect your relationships, emotions, confidence, and everyday life.</p>
<p>Brainspotting therapy is a gentle, brain-based and body-based therapy that helps your brain process experiences beyond words. Rather than repeatedly asking you to explain what happened, it works with your brain and nervous system's natural capacity to heal.</p>
<p>At Another Light Counselling, our certified Brainspotting therapists integrate this powerful modality within a trauma-informed, queer-affirmative, and attachment-focused framework, helping you move beyond survival and towards lasting emotional healing.</p>
""".strip(),
    'who_its_for': """
<p>Whether you're looking for Brainspotting for anxiety, Brainspotting for childhood trauma, or support with emotional healing, this approach may help if you're experiencing:</p>
<ul>
<li>Anxiety, panic attacks, or constant overthinking</li>
<li>Childhood trauma and developmental trauma</li>
<li>PTSD or Complex PTSD</li>
<li>Chronic stress and burnout</li>
<li>Emotional overwhelm or emotional numbness</li>
<li>Grief and unresolved loss</li>
<li>Relationship and attachment difficulties</li>
<li>Shame, guilt, or low self-worth</li>
<li>Performance anxiety</li>
<li>Feeling emotionally "stuck" despite previous therapy</li>
</ul>
<p>Every person's journey is different. Brainspotting approach for adults is tailored to your unique experiences rather than following a one-size-fits-all approach.</p>
""".strip(),
    'how_it_works': """
<p>Brainspotting is based on the understanding that where you look can influence how your brain accesses unresolved experiences. By identifying a specific eye position, known as a brainspot, your therapist helps your brain process emotional experiences that may be difficult to access through talking alone.</p>
<p>During a Brainspotting session, your therapist may support you in:</p>
<ul>
<li>Identifying a brainspot connected to your experience</li>
<li>Becoming aware of physical sensations and emotional responses</li>
<li>Working with your nervous system at a pace that feels safe</li>
<li>Processing difficult experiences without needing to verbalize every detail</li>
<li>Building greater emotional regulation and resilience</li>
<li>Allowing your brain's natural healing process to unfold</li>
</ul>
<p>The goal isn't to force emotional release. It's to create the conditions where healing can happen naturally.</p>
""".strip(),
    'session_looks_like': """
<p>Many people say, <em>"I understand why I feel this way, but I still can't seem to change it."</em></p>
<p>Insight is valuable, but healing often requires more than understanding. Brainspotting therapy works directly with the brain and nervous system, making it particularly beneficial for people who:</p>
<ul>
<li>Feel stuck despite years of self-awareness</li>
<li>Experience physical symptoms of anxiety or trauma</li>
<li>Find it difficult to express emotions through words</li>
<li>Continue to react strongly to certain situations</li>
<li>Want a therapy approach that works with both the mind and the body</li>
</ul>
<p>For many individuals, Brainspotting for emotional healing offers a deeper way of processing experiences that continue to influence their lives.</p>
""".strip(),
    'format_availability': """
<p>Healing should be accessible, wherever you are.</p>
<p>In addition to our in-person therapy services at Andheri, Mumbai, we offer Brainspotting therapy online for adults across India and internationally. Whether you're seeking Brainspotting for anxiety, Brainspotting for childhood trauma, Brainspotting for PTSD, or support with emotional healing, our online sessions provide the same depth, safety, and therapeutic presence as in-person therapy.</p>
""".strip(),
    'credibility_blurb': """
<p>At Another Light Counselling, Brainspotting is never used as a standalone technique. It is thoughtfully integrated into our trauma-informed, evidence-based therapeutic approach to ensure that every client receives care that is both compassionate and clinically grounded.</p>
<p>When you work with a certified Brainspotting therapist at Another Light Counselling, you can expect:</p>
<ul>
<li>Trauma-informed and evidence-based therapy</li>
<li>A queer-affirmative and inclusive therapeutic space</li>
<li>Therapy tailored to your individual experiences</li>
<li>Integration with EMDR, Internal Family Systems (IFS), Compassionate Inquiry, and other evidence-informed modalities where appropriate</li>
<li>A collaborative approach that prioritizes long-term healing over symptom management</li>
</ul>
<p>Our focus is not simply to help you cope better. It is to help you understand yourself more deeply, strengthen your nervous system, and experience meaningful, lasting change.</p>
""".strip(),
}


def add_services(apps, schema_editor):
    Service = apps.get_model('main', 'Service')
    for data in (ISP, BRAINSPOTTING):
        Service.objects.get_or_create(
            slug=data['slug'],
            defaults=dict(data, is_published=False),
        )


def remove_services(apps, schema_editor):
    Service = apps.get_model('main', 'Service')
    Service.objects.filter(slug__in=[ISP['slug'], BRAINSPOTTING['slug']]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0019_seed_hub_content'),
    ]

    operations = [
        migrations.RunPython(add_services, remove_services),
    ]
