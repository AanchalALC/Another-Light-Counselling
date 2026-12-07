from django.contrib import admin
from .models import (
    FAQ, Resource, Review, Contact, Member, Post, ContactDetails, Statistic,
    Service, ServiceFAQ, ServicesHubPage, DoIFeel, Policy, Committee, DynamicContent, PpcContact, Jd,
    OnboardingPlan, SpecializationTag, TeamPage,  MemberBlogPost, MediaFeature,
    GoogleReview, GoogleReviewStats
)


# @admin.register(PostType)
# class PostTypeAdmin(admin.ModelAdmin):
#     list_display = ('type_name',)
#     ordering = ('type_name',)
#     search_fields = ('type_name',)

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title',)
    ordering = ('title',)
    search_fields = ('title',)

@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    exclude = ('site',)
    list_display = ('title',)
    ordering = ('id',)
    search_fields = ('title',)

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    exclude = ('site',)
    list_display = ('question', 'show_on_services_hub')
    list_filter = ('show_on_services_hub',)
    list_editable = ('show_on_services_hub',)
    ordering = ('id',)
    search_fields = ('question',)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    exclude = ('site',)
    ordering = ('id',)
    search_fields = ('review',)

# --- NEW/UPDATED: Member admin ---
@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('name','pronouns','designation','availability','is_featured','order', "is_therapist")
    list_filter  = ('availability','is_featured','keywords',"is_therapist" )
    search_fields = ('name','designation','languages')
    filter_horizontal = ('keywords',)  # <-- nicer UI for ManyToMany
    prepopulated_fields = {"slug": ("name",)}
    ordering = ('order','name')
    
@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    exclude = ('site',)
    ordering = ('name', 'id', )
    search_fields = ('name', 'number', 'instahandle',)

@admin.register(PpcContact)
class PpcContactAdmin(admin.ModelAdmin):
    exclude = ('site',)
    ordering = ('name', 'id', )
    search_fields = ('name', 'email', 'contact',)

@admin.register(ContactDetails)
class ContactDetailsAdmin(admin.ModelAdmin):
    list_display = ('title', 'value',)
    ordering = ('title',)
    search_fields = ('title', 'value',)

@admin.register(Statistic)
class StatisticAdmin(admin.ModelAdmin):
    list_display = ('name', 'value',)
    ordering = ('name', 'value',)
    search_fields = ('name', )

class ServiceFAQInline(admin.TabularInline):
    model = ServiceFAQ
    extra = 1
    fields = ('question', 'answer', 'order')

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_published')
    list_filter = ('category', 'is_published')
    list_editable = ('is_published',)
    ordering = ('category', 'title')
    search_fields = ('title', )
    inlines = [ServiceFAQInline]
    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'category', 'is_published', 'image_file', 'img_alt_text'),
        }),
        ('Intro (existing content — unchanged)', {
            'fields': ('content',),
        }),
        ('Detail page sections (optional — leave blank to hide)', {
            'fields': (
                'hero_subtitle', 'short_summary', 'who_its_for', 'how_it_works',
                'session_looks_like', 'format_availability', 'credibility_blurb',
            ),
        }),
        ('Booking CTA', {
            'fields': ('cta_whatsapp_message',),
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
        }),
    )

@admin.register(ServicesHubPage)
class ServicesHubPageAdmin(admin.ModelAdmin):
    list_display = ('page_label', 'hub_heading', 'video_source')
    list_display_links = ('page_label',)
    fieldsets = (
        ('Hero', {
            'fields': ('hub_heading', 'hub_intro'),
        }),
        ('Why Choose Another Light Counselling? (leave points blank to hide the section)', {
            'fields': ('why_choose_intro', 'why_choose_points'),
        }),
        ('Our Therapy Process (leave a step title blank to stop before that step)', {
            'fields': (
                'process_step1_title', 'process_step1_detail',
                'process_step2_title', 'process_step2_detail',
                'process_step3_title', 'process_step3_detail',
                'process_step4_title', 'process_step4_detail',
            ),
        }),
        ('Video slot', {
            'fields': ('video_source', 'video_file', 'video_youtube_url', 'video_poster', 'video_caption'),
        }),
    )

    def page_label(self, obj):
        return 'Services Hub Page'
    page_label.short_description = 'PAGE'

    def has_add_permission(self, request):
        if ServicesHubPage.objects.exists():
            return False
        return super().has_add_permission(request)

@admin.register(DoIFeel)
class DoIFeelAdmin(admin.ModelAdmin):
    list_display = ('title',)
    ordering = ('title',)
    search_fields = ('title', )

@admin.register(Jd)
class JdAdmin(admin.ModelAdmin):
    list_display = ('title',)
    ordering = ('title',)
    search_fields = ('title', )

@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
    list_display = ('title',)
    ordering = ('title',)
    search_fields = ('title', )

@admin.register(Committee)
class CommitteeAdmin(admin.ModelAdmin):
    list_display = ('title',)
    ordering = ('title',)
    search_fields = ('title', )

@admin.register(DynamicContent)
class DynamicContentAdmin(admin.ModelAdmin):
    list_display = ('key', 'title',)
    ordering = ('key',)
    search_fields = ('key', 'title', )

# --- NEW: Specialization tags for filters/chips ---
@admin.register(SpecializationTag)
class SpecializationTagAdmin(admin.ModelAdmin):
    list_display = ('name', 'color')
    search_fields = ('name',)

# --- NEW: Team Page singleton (hero/intro copy) ---
@admin.register(TeamPage)
class TeamPageAdmin(admin.ModelAdmin):
    list_display = ('hero_title',)
    # enforce single instance
    def has_add_permission(self, request):
        if TeamPage.objects.exists():
            return False
        return super().has_add_permission(request)

@admin.register(OnboardingPlan)
class OnboardingPlanAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("tagline",)}
    list_display = ("tagline", "slug")
    ordering = ("slug",)
    search_fields = ("tagline", "slug")

@admin.register(MemberBlogPost)
class MemberBlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "member", "is_published", "published_at")
    list_filter = ("is_published", "member")
    search_fields = ("title", "member__name", "excerpt")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("-published_at", "-id")
    
@admin.register(MediaFeature)
class MediaFeatureAdmin(admin.ModelAdmin):
    exclude = ('site',)
    list_display = ('outlet_name', 'feature_type', 'article_title', 'order', 'is_active')
    list_editable = ('feature_type', 'order', 'is_active')
    list_filter = ('feature_type', 'is_active')
    search_fields = ('outlet_name', 'article_title', 'kicker', 'description')
    ordering = ('feature_type', 'order', 'id')
    fieldsets = (
        (None, {
            'fields': ('feature_type', 'outlet_name', 'order', 'is_active'),
        }),
        ('Logo (for logo carousel & article cards)', {
            'fields': ('logo', 'logo_alt'),
        }),
        ('Article / More features', {
            'fields': ('kicker', 'article_title', 'description', 'link'),
        }),
        ('Video highlight', {
            'fields': ('video_url',),
        }),
    )
    

from .models import (
    FAQ, Resource, Review, Contact, Member, Post, ContactDetails, Statistic,
    Service, ServiceFAQ, ServicesHubPage, DoIFeel, Policy, Committee, DynamicContent, PpcContact, Jd,
    OnboardingPlan, SpecializationTag, TeamPage,  MemberBlogPost, MediaFeature,
    InstagramAccount, InstagramPost
)


# ===========================================================================
# EDIT 2 — paste everything below at the very END of admin.py.
#
# Style matches the existing file: @admin.register decorator plus
# exclude = ('site',), same as MediaFeatureAdmin.
# ===========================================================================


@admin.register(InstagramAccount)
class InstagramAccountAdmin(admin.ModelAdmin):
    exclude = ('site',)
    list_display = (
        'username', 'is_active', 'last_synced_at',
        'token_expires_at', 'last_sync_status',
    )
    readonly_fields = (
        'ig_user_id', 'display_name', 'biography', 'followers_count',
        'follows_count', 'avatar', 'token_expires_at', 'last_synced_at',
        'last_sync_status',
    )

    def has_add_permission(self, request):
        # One account only.
        return not InstagramAccount.objects.exists()


@admin.register(InstagramPost)
class InstagramPostAdmin(admin.ModelAdmin):
    exclude = ('site',)
    list_display = (
        'posted_at', 'media_type', 'caption_preview', 'is_demo', 'is_hidden',
    )
    list_editable = ('is_hidden',)
    list_filter = ('media_type', 'is_hidden', 'is_demo')
    search_fields = ('caption',)
    ordering = ('-posted_at', '-id')
    readonly_fields = (
        'media_id', 'media_type', 'media_product_type', 'permalink',
        'caption', 'thumbnail', 'remote_thumbnail_url', 'posted_at',
        'is_demo', 'created_at',
    )

    def has_add_permission(self, request):
        # Posts only ever arrive via the sync command.
        return False


@admin.register(GoogleReview)
class GoogleReviewAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'rating', 'short_comment', 'source',
                    'is_published', 'is_pinned', 'created_at_google')
    list_editable = ('is_published', 'is_pinned')
    list_filter = ('is_published', 'is_pinned', 'rating', 'source')
    search_fields = ('author_name', 'comment', 'reply_comment')
    ordering = ('-is_pinned', '-created_at_google', '-id')
    date_hierarchy = 'created_at_google'
    exclude = ('site',)
    actions = ('publish', 'unpublish')

    # Everything except the moderation toggles belongs to Google. Editing it by
    # hand just gets overwritten on the next sync, so it is locked.
    readonly_fields = (
        'source', 'external_id', 'author_name', 'author_photo_url', 'rating',
        'comment', 'review_url', 'created_at_google', 'updated_at_google',
        'reply_comment', 'reply_time', 'synced_at',
    )

    def short_comment(self, obj):
        text = (obj.comment or '').replace('\n', ' ')
        return (text[:80] + '...') if len(text) > 80 else (text or '(rating only)')
    short_comment.short_description = 'Review'

    def publish(self, request, queryset):
        self.message_user(request, '%d review(s) published.' % queryset.update(is_published=True))
    publish.short_description = 'Publish selected reviews'

    def unpublish(self, request, queryset):
        self.message_user(request, '%d review(s) hidden.' % queryset.update(is_published=False))
    unpublish.short_description = 'Hide selected reviews from the site'

    def has_add_permission(self, request):
        # Reviews arrive via sync_google_reviews / import_reviews_csv only.
        return False


@admin.register(GoogleReviewStats)
class GoogleReviewStatsAdmin(admin.ModelAdmin):
    list_display = ('average_rating', 'total_ratings', 'last_synced', 'last_status')
    readonly_fields = ('average_rating', 'total_ratings', 'reviews_url',
                       'write_review_url', 'last_synced', 'last_status')
    exclude = ('site',)

    def has_add_permission(self, request):
        return not GoogleReviewStats.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
