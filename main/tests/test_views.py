from datetime import timedelta
from types import SimpleNamespace

from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from main.models import GoogleReview
from main.views import deduplicate_google_reviews, sort_google_reviews

class ViewsTestCase(TestCase):

    def has_missing_links(self, response):
        # GET STRING
        raw_content = str(response.content)

        # REMOVE HTML WHERE '#' LINK IS INTENTIONAL
        content = raw_content.replace('<a href="#" id="closemenu">', '')
        content = content.replace('<a href="#">OK</a>', '')

        # CHECK PRESENCE OF UNHANDLED LINK
        has_empty_links = 'href="#"' in content

        # IF THERE IS AN EMPTY LINK, FIND THE LINE AND PRINT IT
        if has_empty_links:
            lines = content.split('\\n')
            # print(lines[1])

            for i in range(0, len(lines)):
                line = lines[i]
                if 'href="#"' in line:
                    msg = '{}: {}'.format(i, line)
                    print(msg)
        
        # RETURN
        return has_empty_links


    def test_home(self):
        print('Test home')
        resp = self.client.get('')
        
        # CHECK IF RECIEVED RESPONSE
        self.assertEqual(resp.status_code, 200)

        # CHECK THAT THERE ARE NO EMPTY LINKS
        self.assertFalse(self.has_missing_links(resp))

    def test_about(self):
        print('Test about')
        resp = self.client.get('/about')
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(self.has_missing_links(resp))

    def test_faqs(self):
        print('Test FAQS')
        resp = self.client.get('/faqs')
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(self.has_missing_links(resp))

    def test_resources(self):
        print('Test Resource')
        page = '/resources'
        
        resp = self.client.get(page)
        self.assertEqual(resp.status_code, 200, msg=f"{page} not found...")
        self.assertFalse(self.has_missing_links(resp))

    def test_reviews(self):
        print('Test Reviews')
        page = '/reviews'
        
        resp = self.client.get(page)
        self.assertEqual(resp.status_code, 200, msg=f"{page} not found...")
        self.assertFalse(self.has_missing_links(resp))

    def test_reviews_only_show_published_reviews_rated_three_stars_or_more(self):
        reviews = [
            GoogleReview.objects.create(
                external_id='one-star',
                author_name='One Star',
                rating=1,
                comment='A negative review',
            ),
            GoogleReview.objects.create(
                external_id='two-star',
                author_name='Two Star',
                rating=2,
                comment='Another negative review',
            ),
            GoogleReview.objects.create(
                external_id='three-star',
                author_name='Three Star',
                rating=3,
                comment='A three-star review',
            ),
            GoogleReview.objects.create(
                external_id='five-star',
                author_name='Five Star',
                rating=5,
                comment='A five-star review',
            ),
            GoogleReview.objects.create(
                external_id='unpublished-five-star',
                author_name='Hidden Five Star',
                rating=5,
                comment='A manually hidden review',
                is_published=False,
            ),
        ]

        response = self.client.get('/reviews')

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(
            [review.external_id for review in response.context['google_reviews']],
            [reviews[2].external_id, reviews[3].external_id],
        )

    def test_contact(self):
        print('Test Contact')
        page = '/contact'
        
        resp = self.client.get(page)
        self.assertEqual(resp.status_code, 200, msg=f"{page} not found...")
        self.assertFalse(self.has_missing_links(resp))

class GoogleReviewOrderingTests(SimpleTestCase):
    def test_duplicate_imports_keep_the_most_recently_synced_copy(self):
        now = timezone.now()
        takeout_copy = SimpleNamespace(
            id=1,
            external_id='takeout-copy',
            author_name='Reviewer',
            rating=5,
            comment='A helpful review',
            created_at_google=now,
            synced_at=now - timedelta(days=1),
        )
        api_copy = SimpleNamespace(
            id=2,
            external_id='api-copy',
            author_name=' reviewer ',
            rating=5,
            comment='A helpful   review',
            created_at_google=now,
            synced_at=now,
        )

        unique = deduplicate_google_reviews([takeout_copy, api_copy])

        self.assertEqual(len(unique), 1)
        self.assertEqual(unique[0].external_id, 'api-copy')

    def test_newest_reviews_come_first_regardless_of_pin_or_text(self):
        now = timezone.now()
        reviews = [
            SimpleNamespace(
                id=3,
                external_id='older-pinned',
                created_at_google=now - timedelta(days=5),
                is_pinned=True,
            ),
            SimpleNamespace(
                id=1,
                external_id='newest-rating-only',
                created_at_google=now,
                is_pinned=False,
            ),
            SimpleNamespace(
                id=2,
                external_id='middle-text',
                created_at_google=now - timedelta(days=1),
                is_pinned=False,
            ),
            SimpleNamespace(
                id=4,
                external_id='undated',
                created_at_google=None,
                is_pinned=True,
            ),
        ]
        ordered_ids = [
            review.external_id for review in sort_google_reviews(reviews)
        ]
        self.assertEqual(
            ordered_ids,
            ['newest-rating-only', 'middle-text', 'older-pinned', 'undated'],
        )