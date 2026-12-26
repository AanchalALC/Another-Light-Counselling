import os
import re
from urllib.parse import urlparse, parse_qs
from django.core.paginator import Paginator
from django.contrib.sites.models import Site
# from django.core.paginator import Paginator
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import redirect, render, get_object_or_404
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.db.models import Case, When, Value, IntegerField, Q

from .models import (
    Post, PostType, FAQ, Resource, Member, Statistic, ContactDetails,
    Service, ServicesHubPage, DoIFeel, Policy, Committee, DynamicContent, Jd, OnboardingPlan,
    # NEW models for Team module (add these in models.py)
    TeamPage, SpecializationTag,  Member,
    MemberBlogPost, MediaFeature,
    InstagramAccount, InstagramPost, GoogleReview, GoogleReviewStats
)
from .forms import ContactForm, PpcContactForm

# ------------------- HELPERS --------------------------
MEDIA_LOGO_OUTLET_ORDER = (
    ('TOI', ('TOI', 'Times of India')),
    ('Hindustan Times', ('Hindustan Times',)),
    ('TEDx', ('TEDx',)),
    ('Vogue', ('Vogue',)),
    ('GQ', ('GQ',)),
    ('Midday', ('Midday', 'Mid-Day')),
    ('Indian Express', ('Indian Express',)),
    ('India Today', ('India Today',)),
    ('MumbaiTimes', ('MumbaiTimes', 'Mumbai Times')),
    ('News 18', ('News 18', 'News18')),
    ('Dailypioneer', ('Dailypioneer', 'Daily Pioneer')),
    ('Forbes', ('Forbes',)),
    ('Outlook', ('Outlook',)),
    ('AsianTalks', ('AsianTalks', 'Asian Talks')),
    ('MadinAsia', ('MadinAsia', 'Mad in Asia', 'Made in Asia')),
    ('Shethepeople', ('Shethepeople', 'She The People')),
    ('HindustanSaga', ('HindustanSaga', 'Hindustan Saga')),
    ('Medicircle', ('Medicircle', 'MediCircle')),
)

MEDIA_LOGO_LINK_ORDER = (
    'timesofindia.indiatimes.com',
    'hindustantimes.com',
    'ted.com',
    'vogue.in',
    'gqindia.com',
    'mid-day.com',
    'indianexpress.com',
    'indiatoday.in',
    '',
    'news18.com',
    'dailypioneer.com',
    'forbes.com',
    'outlookindia.com',
    'asiantalks.com',
    'madinasia.com',
    'shethepeople.tv',
    'hindustansaga.com',
    'medicircle.in',
)


def order_media_logos(queryset):
    outlet_priorities = [
        When(outlet_name__icontains=alias, then=Value(priority))
        for priority, (_, aliases) in enumerate(MEDIA_LOGO_OUTLET_ORDER)
        for alias in aliases
    ]
    outlet_priorities.extend(
        When(link__icontains=domain, then=Value(priority))
        for priority, domain in enumerate(MEDIA_LOGO_LINK_ORDER)
        if domain
    )
    return queryset.annotate(
        _logo_display_order=Case(
            *outlet_priorities,
            default=Value(len(MEDIA_LOGO_OUTLET_ORDER)),
            output_field=IntegerField(),
        )
    ).order_by('_logo_display_order', 'order', 'id')


def get_paragraph_preview(content):
    preview = ''
    try:
        first_para = str(content).split('</p>')[0].split('<p>')[1]
        first_twenty = first_para.split(' ')[:35]
        # remove comma from last
        if first_twenty and first_twenty[-1] and first_twenty[-1][-1] == ',':
            first_twenty[-1] = first_twenty[-1][:-1]
        preview = '{}...'.format(' '.join(first_twenty), '...')
    except IndexError as ie:
        print(str(ie))
        preview = content
    return preview


def get_protocol():
    # be robust if DEBUG not set
    if str(os.environ.get('DEBUG', '')).lower() == 'true':
        return 'http'
    else:
        return 'https'


def get_full_url(ending):
    return '%s://%s%s' % (get_protocol(), Site.objects.get_current().domain, ending)


def get_header_contacts():
    contactdetails = ContactDetails.objects.all()
    h_contacts = {}
    for cd in contactdetails:
        h_contacts[cd.key] = cd
    return h_contacts

def get_common_template_context():
    contactdetails = ContactDetails.objects.all()

    return {
        'contactdetails': contactdetails,
        'h_contacts': {cd.key: cd for cd in contactdetails},
        'services': Service.objects.filter(is_published=True).order_by('id'),
        'doifeels': DoIFeel.objects.all().order_by('id'),
    }
# ---- Meet Our Team: YouTube helper ----
def get_youtube_embed_url(orig_url: str):
    """
    Return a valid YouTube embed URL with autoplay & mute, or '' if not parseable.
    Supports youtu.be/<id> and youtube.com/watch?v=<id>.
    """
    if not orig_url:
        return ''
    try:
        parsed = urlparse(orig_url)
        video_id = None
        # case 1: youtu.be/VIDEO_ID
        if 'youtu.be' in parsed.netloc:
            video_id = parsed.path.lstrip('/')
        # case 2: youtube.com/watch?v=VIDEO_ID
        elif 'youtube.com' in parsed.netloc:
            qs = parse_qs(parsed.query)
            video_id = qs.get('v', [None])[0]
        if not video_id:
            return ''
        # autoplay=1&mute=1 so browsers will actually play it
        return f"https://www.youtube.com/embed/{video_id}?autoplay=1&mute=1"
    except Exception as e:
        print(f"YouTube URL parse error: {e}")
        return ''


# ------------------- VIEWS --------------------------

def pctThankYou(request):
    return render(request, 'pct_thankyou.html')


def psychologicalCounsellingTherapy(request):
    if request.method == 'POST':
        cform = PpcContactForm(request.POST)
        if cform.is_valid():
            cform.save()
        return redirect('psychological-counselling-therapy-thankyou')
    else:
        form = PpcContactForm()
        whatsappnum = ContactDetails.objects.get(key='phone')
        context = {
            'form': form,
            'whatsappnum': whatsappnum,
        }
        return render(request, 'psychological_counselling_therapy.html', context=context)


def index(request):
    # GET STATS
    stats = Statistic.objects.all()

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    # GET DYANMIC CONTENT
    s1 = DynamicContent.objects.get(key='home_section_1')
    s2 = DynamicContent.objects.get(key='home_section_2')
    s3 = DynamicContent.objects.get(key='home_section_3')

    # set context
    # context = {
    #     'stats': stats,
    #     'contactdetails': contactdetails,
    #     'services': services,
    #     'doifeels': doifeels,
    #     'h_contacts': get_header_contacts(),
    #     's1': s1,
    #     's2': s2,
    #     's3': s3
    # }
    # GET MEDIA FEATURES (press logos)
    media_features = order_media_logos(
        MediaFeature.objects.filter(is_active=True, feature_type='logo').exclude(logo='')
    )

    # GET INSTAGRAM FEED (cached locally by the sync_instagram command)
    instagram_posts = InstagramPost.objects.filter(
        is_hidden=False
    ).exclude(
        thumbnail=''
    ).exclude(
        thumbnail__isnull=True
    ).order_by('-posted_at', '-id')[:8]
    instagram_account = InstagramAccount.objects.filter(is_active=True).first()

    context = {
        'stats': stats,
        'contactdetails': contactdetails,
        'services': services,
        'doifeels': doifeels,
        'h_contacts': get_header_contacts(),
        's1': s1,
        's2': s2,
        's3': s3,
        'media_features': media_features,
        'instagram_posts': instagram_posts,
        'instagram_account': instagram_account,
    }
    return render(request, 'index.html', context=context)

def media_features(request):
    # Shared chrome (footer + nav dropdowns)
    contactdetails = ContactDetails.objects.all()
    services = Service.objects.filter(is_published=True).order_by('id')
    doifeels = DoIFeel.objects.all().order_by('id')

    base = MediaFeature.objects.filter(is_active=True).order_by('order', 'id')
    logos = order_media_logos(base.filter(feature_type='logo').exclude(logo=''))

    context = {
        'logos':         logos,
        'videos':        base.filter(feature_type='video'),
        'articles':      base.filter(feature_type='article'),
        'more_features': base.filter(feature_type='more'),
        'contactdetails': contactdetails,
        'services': services,
        'doifeels': doifeels,
        'h_contacts': get_header_contacts(),
    }
    return render(request, 'media_features.html', context=context)

def about(request):
    # members = Member.objects.all().order_by('order') // order by order id
    # members = Member.objects.all().order_by('name')
    members = Member.objects.annotate(
        designation_rank=Case(
            # --- THERAPIST HIERARCHY (Matches exactly what is in your DB) ---
            When(designation__icontains='Level 5: Head-Therapist', then=Value(1)),
            When(designation__icontains='Level 4: Senior Therapist', then=Value(2)),
            When(designation__icontains='Level 3: Junior Therapist', then=Value(3)),
            When(designation__icontains='Level 2: Therapist', then=Value(4)),
            When(designation__icontains='Level 1: Therapist', then=Value(5)),
            
            # --- NON-THERAPIST HIERARCHY ---
            When(designation__icontains='Chief Operating Officer', then=Value(1)),
            When(designation__icontains='COO', then=Value(1)),
            
            default=Value(99),
            output_field=IntegerField(),
        )
    ).order_by(
        "-is_therapist",    # 1. Therapists first, Non-therapists second
        "designation_rank", # 2. Sort by the Rank (Level 5 -> Level 1)
        "name"              # 3. Alphabetical fallback for anyone sharing the same rank
    )
    
    # GET CARD CONTENT
    cardcontent = DynamicContent.objects.get(key='about_card')

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    # PROCESSING
    for i in range(0, len(members)):
        memberobj = members[i]

        # SET LAYOUT POSITION
        if i == 0 or i % 2 == 0:
            memberobj.layout_position = 'right'
        else:
            memberobj.layout_position = 'left'

        # SET TOOLTIP HTMLS
        memberobj.generate_tooltip_markup()

    # CONTEXT
    context = {
        'members': members,
        'contactdetails': contactdetails,
        'services': services,
        'doifeels': doifeels,
        'cardcontent': cardcontent,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'about.html', context=context)


# ---------- NEW: Team directory & profile ----------

def team_list(request):
    """
    Meet Our Team directory page.
    Expects TeamPage (singleton) and Member entries.
    """
    team_page = TeamPage.objects.first()
    members = Member.objects.all().order_by('order', 'name')

    # Optional filtering by specialization tag (?tag=Trauma). Requires keywords M2M on Member.
    tag_name = request.GET.get('tag')
    if tag_name:
        members = members.filter(keywords__name__iexact=tag_name).distinct()

    context = {
        'team_page': team_page,
        'members': members,
        'h_contacts': get_header_contacts(),
        'services': Service.objects.filter(is_published=True).order_by('id'),
        'doifeels': DoIFeel.objects.all().order_by('id'),
    }
    return render(request, 'team_list.html', context)


def member_profile(request, slug):
    """
    Individual therapist profile page.
    """
    member = get_object_or_404(Member, slug=slug)
    embed_url = get_youtube_embed_url(getattr(member, 'intro_video_url', ''))

    context = get_common_template_context()
    context.update({
        'member': member,
        'embed_url': embed_url,
    })

    return render(request, 'member_profile.html', context)

def member_blog_list(request, slug):
    member = get_object_or_404(Member, slug=slug)

    posts = MemberBlogPost.objects.filter(
        member=member,
        is_published=True
    ).order_by("-published_at", "-created")

    paginator = Paginator(posts, 9)
    page_number = request.GET.get("page", 1)
    posts_page = paginator.get_page(page_number)

    context = get_common_template_context()
    context.update({
        "member": member,
        "posts": posts_page,
    })

    return render(request, "member_blog_list.html", context)


def member_blog_detail(request, slug, post_slug):
    member = get_object_or_404(Member, slug=slug)

    post = get_object_or_404(
        MemberBlogPost,
        member=member,
        slug=post_slug,
        is_published=True
    )

    context = get_common_template_context()
    context.update({
        "member": member,
        "post": post,
    })

    return render(request, "member_blog_detail.html", context)

def faqs(request):
    faqs = FAQ.objects.all().order_by('id')

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    # GENERATE ALL TOOLTIP HTMLS
    for obj in faqs:
        obj.generate_tooltip_markup()
        print(obj.tippy_answer)

    # SPLIT INTO COLUMNS
    faq1 = faqs[:int(len(faqs) / 2)]
    faq2 = faqs[int(len(faqs) / 2):]

    context = {
        'faqs': faqs,
        'faq1': faq1,
        'faq2': faq2,
        'contactdetails': contactdetails,
        'services': services,
        'doifeels': doifeels,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'faqs.html', context=context)


def resources(request):
    resources = Resource.objects.all().order_by('-id')

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    context = {
        'resources': resources,
        'doifeels': doifeels,
        'contactdetails': contactdetails,
        'services': services,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'resources.html', context=context)


def get_review_doodle_list(reviews):
    # CREATE NEEDED OBJECTS
    left_item = {
        'type': 'doodle',
        'position': 'left',
        'art': 'img/reviews/left_arrow1.png'
    }

    right_item_1 = {
        'type': 'doodle',
        'position': 'right',
        'art': 'img/reviews/right_arrow.png'
    }

    right_item_2 = {
        'type': 'doodle',
        'position': 'right',
        'art': 'img/reviews/left_arrow2.png'
    }

    review_item = {
        'type': 'review',
        'position': 'any',
        'obj': None
    }

    # INITIALISE LIST AND OTHER VARS
    review_list = []
    review_indices = []
    num_of_cells = len(reviews) * 2

    # DECIDE REVIEW INDICES
    for i in range(0, num_of_cells):
        curr = i
        nex = i + 1
        prev = i - 1

        if curr == 0:
            continue

        if (nex % 2 == 0) and (nex % 4 != 0):
            review_indices.append(curr)
            continue

        if (curr % 2 == 0) and (curr % 4 != 0):
            review_indices.append(curr)
            continue

    # NOW FILL IN THE POSITIONS
    review_head = 0

    for i in range(0, num_of_cells):

        # FIRST CELL OR IF THE CELL IS A MULTIPLE OF 4, IT'S A LEFT DOODLE
        # AND IS NOT SECOND LAST
        if (i == 0) or (i % 4 == 0):
            # SECOND LAST MUST BE EMPTY
            if (i + 1 < num_of_cells - 1):
                review_list.append({
                    'type': 'doodle',
                    'position': 'left',
                    'art': 'img/reviews/left_arrow1.png'
                })
            else:
                review_list.append({
                    'type': 'doodle',
                    'position': 'left',
                    'art': ''
                })

        # IF THE PLACE IS FOR A REVIEW, ADD A REVIEW
        if i in review_indices:
            review_list.append({
                'type': 'review',
                'position': 'left' if i % 2 == 0 else 'right',
                'obj': reviews[review_head]
            })
            review_head += 1
            continue

        # IF THE CELL IS ODD AND THE NEXT CELL IS A MULTIPLE OF 4, IT'S A RIGHT DOODLE
        # ONLY IF THIS ISN'T THE LAST ELEMENT
        if (i % 2 != 0) and ((i + 1) % 4 == 0) and (i < num_of_cells - 1):
            review_list.append(right_item_1)
            continue

    return review_list


def deduplicate_google_reviews(reviews):
    unique_reviews = {}
    for review in reviews:
        identity = (
            ' '.join((review.author_name or '').split()).casefold(),
            review.rating,
            ' '.join((review.comment or '').split()).casefold(),
            review.created_at_google.date() if review.created_at_google else None,
        )
        current = unique_reviews.get(identity)
        if current is None or (
            review.synced_at.timestamp() if review.synced_at else 0,
            review.id or 0,
        ) > (
            current.synced_at.timestamp() if current.synced_at else 0,
            current.id or 0,
        ):
            unique_reviews[identity] = review
    return list(unique_reviews.values())


REVIEW_SORT_NEWEST = 'newest'
REVIEW_SORT_HIGHEST = 'highest'
REVIEW_SORT_RELEVANT = 'relevant'
REVIEW_SORT_OPTIONS = (
    (REVIEW_SORT_NEWEST, 'Newest'),
    (REVIEW_SORT_HIGHEST, 'Highest rating'),
    (REVIEW_SORT_RELEVANT, 'Most relevant'),
)


def _review_recency_key(review):
    # Newest first; pinned status breaks ties, and undated reviews come last.
    return (
        review.created_at_google is not None,
        review.created_at_google.timestamp() if review.created_at_google else 0,
        review.is_pinned,
        review.id,
    )


def _review_relevance_score(review, now):
    """Google doesn't expose its own "most relevant" ranking through the API,
    so this approximates it: detailed, recent, highly rated reviews score best.
    Each part is worth at most 1 point."""
    detail = min(len((review.comment or '').split()), 60) / 60
    freshness = 0
    if review.created_at_google:
        age_in_years = max((now - review.created_at_google).days, 0) / 365
        freshness = 1 / (1 + age_in_years)
    return detail + freshness + (review.rating or 0) / 5


def sort_google_reviews(reviews, sort=REVIEW_SORT_NEWEST):
    if sort == REVIEW_SORT_HIGHEST:
        def key(review):
            return (review.rating,) + _review_recency_key(review)
    elif sort == REVIEW_SORT_RELEVANT:
        now = timezone.now()

        def key(review):
            # Pinned reviews lead, and star-only ratings follow written ones.
            return (
                review.is_pinned,
                bool((review.comment or '').strip()),
                _review_relevance_score(review, now),
            ) + _review_recency_key(review)
    else:
        key = _review_recency_key
    return sorted(reviews, key=key, reverse=True)


def reviews(request):
    google_reviews = GoogleReview.objects.filter(
        is_published=True,
        rating__gte=3,
    )

    # /reviews/?stars=5  or  ?stars=4
    stars = request.GET.get('stars', '')
    if stars in ('3', '4', '5'):
        google_reviews = google_reviews.filter(rating__gte=int(stars))
    else:
        stars = ''

    # /reviews/?sort=newest (default), ?sort=highest  or  ?sort=relevant
    sort = request.GET.get('sort', '')
    if sort not in dict(REVIEW_SORT_OPTIONS):
        sort = REVIEW_SORT_NEWEST

    # Collapse Takeout/API copies with distinct IDs before paging.
    google_reviews = deduplicate_google_reviews(google_reviews)
    google_reviews = sort_google_reviews(google_reviews, sort)
    review_page = Paginator(google_reviews, 50).get_page(
        request.GET.get('page', 1))

    stats = GoogleReviewStats.objects.first()

    context = get_common_template_context()
    context.update({
        'google_reviews': review_page,
        'review_page': review_page,
        'google_review_count': len(google_reviews),
        'stats': stats,
        'active_star_filter': stars,
        'active_sort': sort,
        'sort_options': REVIEW_SORT_OPTIONS,
    })
    return render(request, 'reviews.html', context=context)


def services(request):
    """Services hub: modalities grouped by category (same grouping as the nav dropdown)."""
    services = Service.objects.filter(is_published=True).order_by('id')
    display_order = (
        ('trauma',),
        ('queer',),
        ('couple',),
        ('emdr',),
        ('ifs', 'internal family systems'),
        ('depression',),
        ('panic attack',),
        ('compassionate inquiry',),
        ('somatic',),
        ('brainspotting',),
        ('addiction', 'addictions'),
        ('anxiety',),
        ('eating disorder', 'eating disorders'),
        ('kink',),
        ('link poly', 'link and poly', 'poly', 'polyamory', 'non monogamy'),
    )

    def service_priority(service):
        service_text = re.sub(
            r'[^a-z0-9]+', ' ', f'{service.title} {service.slug}'.lower()
        )
        for priority, keywords in enumerate(display_order):
            if any(f' {keyword} ' in f' {service_text} ' for keyword in keywords):
                return priority
        return len(display_order)

    services = sorted(services, key=service_priority)

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    hub_page = ServicesHubPage.objects.first()
    hub_faqs = FAQ.objects.filter(show_on_services_hub=True).order_by('id')

    context = {
        'doifeels': doifeels,
        'services': services,
        'hub_page': hub_page,
        'hub_faqs': hub_faqs,
        'contactdetails': contactdetails,
        'h_contacts': get_header_contacts()
        # 'service_categories' comes from main.context_processors.service_categories
    }
    return render(request, 'services.html', context=context)


def service(request, slug):
    # FETCH OBJ — 404s (not 500s) on a bad slug, and hides unpublished services
    service_obj = get_object_or_404(Service, slug=str(slug), is_published=True)

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    # CREATE CONTEXT
    context = {
        'service': service_obj,
        'related_services': service_obj.related_services(),
        'contactdetails': contactdetails,
        'services': services,
        'doifeels': doifeels,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'service.html', context=context)


def doifeels(request):
    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    context = {
        'doifeels': doifeels,
        'services': services,
        'contactdetails': contactdetails,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'doifeels.html', context=context)


def doifeel(request, slug):
    # FETCH OBJ
    doifeel_obj = DoIFeel.objects.get(slug=str(slug))

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    # CREATE CONTEXT
    context = {
        'doifeel': doifeel_obj,
        'contactdetails': contactdetails,
        'services': services,
        'doifeels': doifeels,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'doifeel.html', context=context)


def careers(request):
    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    # GET careers
    careers = Jd.objects.all().order_by('id')

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    context = {
        'doifeels': doifeels,
        'careers': careers,
        'services': services,
        'contactdetails': contactdetails,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'careers.html', context=context)


def jd(request, slug):
    # FETCH OBJ
    jd_obj = Jd.objects.get(slug=str(slug))

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    # CREATE CONTEXT
    context = {
        'jd': jd_obj,
        'contactdetails': contactdetails,
        'services': services,
        'doifeels': doifeels,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'jd.html', context=context)


def contact(request):
    if request.method == 'POST':
        cform = ContactForm(request.POST)
        if cform.is_valid():
            cform.save()
        return HttpResponseRedirect(reverse('contact') + '#promptoverlay')
    else:
        contactdetails = ContactDetails.objects.all()
        form = ContactForm()

        # GET SERVICES FOR FOOTER
        services = Service.objects.filter(is_published=True).order_by('id')

        # GET DO I FEEL
        doifeels = DoIFeel.objects.all().order_by('id')

        context = {
            'form': form,
            'contactdetails': contactdetails,
            'services': services,
            'doifeels': doifeels,
            'h_contacts': get_header_contacts()
        }
        return render(request, 'contact.html', context=context)


def post(request, slug):
    # FETCH OBJ
    post_obj = Post.objects.get(slug=str(slug))

    # HUMAN FRIENDLY DATE
    hfr_date = post_obj.created.strftime('%e %b %Y')
    post_obj.hfr_date = hfr_date

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    # INTELLIGENT META TITLE
    metatitle = post_obj.meta_title
    if str(metatitle) == '':
        metatitle = post_obj.title

    # INTELLIGENT META DESCRIPTION
    metadescription = post_obj.meta_description
    if str(metadescription) == '':
        metadescription = get_paragraph_preview(str(post_obj.content))

    # CREATE CONTEXT
    context = {
        'title': post_obj.title,
        'metatitle': metatitle,
        'description': metadescription,
        'canon_url': get_full_url(reverse('post', args=[slug])),
        'full_header_url': get_full_url(post_obj.image_file.url),
        'post': post_obj,
        'contactdetails': contactdetails,
        'services': services,
        'doifeels': doifeels,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'post.html', context=context)


def blog(request, pageno=1):
    # FETCH ALL POSTS
    posts = Post.objects.all().order_by('-created', 'title')

    # FILTER BY SEARCH QUERY
    query = request.GET.get('q', '').strip()
    if query:
        posts = posts.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        )

    # GET CONTACTS FOR FOOTER
    contactdetails = ContactDetails.objects.all()

    # GET SERVICES FOR FOOTER
    services = Service.objects.filter(is_published=True).order_by('id')

    # GET DO I FEEL
    doifeels = DoIFeel.objects.all().order_by('id')

    context = {
        'posts': posts,
        'query': query,
        'contactdetails': contactdetails,
        'services': services,
        'doifeels': doifeels,
        'h_contacts': get_header_contacts()
    }
    return render(request, 'posts.html', context=context)


def policy(request, slug):
    # FETCH OBJ
    policy_obj = Policy.objects.get(slug=str(slug))

    context = get_common_template_context()
    context.update({
        'policy': policy_obj,
    })

    return render(request, 'policy.html', context=context)


def committee(request, slug):
    # FETCH OBJ
    committee_obj = Committee.objects.get(slug=str(slug))
    context = {'committee': committee_obj}
    return render(request, 'committee.html', context=context)


def onboarding_plan(request):
    plan = OnboardingPlan.objects.first()
    if not plan:
        context = get_common_template_context()
        context.update({
            "plan": None,
        })
        return render(request, "onboarding_plan.html", context)

    # Prepare steps list for template
    steps = [
        {
            "order": 1,
            "icon": plan.step1_icon.url if plan.step1_icon else "",
            "title": plan.step1_title,
            "detail": plan.step1_detail,
        },
        {
            "order": 2,
            "icon": plan.step2_icon.url if plan.step2_icon else "",
            "title": plan.step2_title,
            "detail": plan.step2_detail,
        },
        {
            "order": 3,
            "icon": plan.step3_icon.url if plan.step3_icon else "",
            "title": plan.step3_title,
            "detail": plan.step3_detail,
        },
    ]

    # Prepare plans list for template.
    # Only the two core onboarding options (Individual, Couple) are offered —
    # EMDR/IFS add-ons (plan3/plan4) and all combo plans (plan5-8) are discontinued.
    plans = [
        {
            "name": plan.plan1_name,
            "price": plan.plan1_price,
            "features": [f for f in plan.plan1_features.splitlines() if f.strip()],
            "prerequisites": plan.plan1_prerequisites,
            "is_combo": plan.plan1_is_combo,
        },
        {
            "name": plan.plan2_name,
            "price": plan.plan2_price,
            "features": [f for f in plan.plan2_features.splitlines() if f.strip()],
            "prerequisites": plan.plan2_prerequisites,
            "is_combo": plan.plan2_is_combo,
        },
    ]

    # Prepare renewals list for template
    renewals = [
        {
            "name": plan.renewal1_name,
            "price": plan.renewal1_price,
            "description": plan.renewal1_description,
        },
        {
            "name": plan.renewal2_name,
            "price": plan.renewal2_price,
            "description": plan.renewal2_description,
        },
    ]
    context = get_common_template_context()
    context.update({
        "plan": plan,
        "steps": steps,
        "plans": plans,
        "renewals": renewals,
    })

    return render(request, "onboarding_plan.html", context)



def onboarding_plan_unavailable(request):
    # Onboarding content is being finalized. Serve a friendly "under construction"
    # notice with a genuine 503 so search engines treat the page as temporarily down
    # (not broken) and come back later. Swap the URL back to the real view when ready.
    context = get_common_template_context()
    response = render(request, 'under_construction.html', context=context, status=503)
    response['Retry-After'] = '604800'  # optional hint to crawlers: ~7 days, in seconds
    return response