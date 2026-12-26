from datetime import timedelta
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from main.models import GoogleReview, GoogleReviewStats
from main.services.google_reviews import GoogleReviewsError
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
        page = '/reviews/'
        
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

        response = self.client.get('/reviews/')

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(
            [review.external_id for review in response.context['google_reviews']],
            [reviews[2].external_id, reviews[3].external_id],
        )

    def test_reviews_sort_options(self):
        now = timezone.now()
        for external_id, rating, comment, days_old in (
            ('new-rating-only', 5, '', 1),
            ('new-four-star', 4, 'Good', 2),
            ('old-detailed', 5, 'Really thoughtful and kind support ' * 15, 60),
        ):
            GoogleReview.objects.create(
                external_id=external_id,
                author_name=external_id,
                rating=rating,
                comment=comment,
                created_at_google=now - timedelta(days=days_old),
            )

        newest = ['new-rating-only', 'new-four-star', 'old-detailed']
        for query, expected in (
            ('', newest),
            ('?sort=newest', newest),
            ('?sort=not-a-sort', newest),
            ('?sort=highest', ['new-rating-only', 'old-detailed', 'new-four-star']),
            ('?sort=relevant', ['old-detailed', 'new-four-star', 'new-rating-only']),
            ('?stars=5&sort=relevant', ['old-detailed', 'new-rating-only']),
        ):
            with self.subTest(query=query):
                response = self.client.get('/reviews/' + query)
                self.assertEqual(
                    [r.external_id for r in response.context['google_reviews']],
                    expected,
                )

    def test_reviews_links_keep_the_active_sort_and_star_filter(self):
        GoogleReview.objects.bulk_create([
            GoogleReview(external_id=str(i), author_name=str(i), rating=5)
            for i in range(51)
        ])
        response = self.client.get('/reviews/?stars=5&sort=highest')
        self.assertContains(response, '?stars=5&amp;sort=highest&amp;page=2#review-wall')
        self.assertContains(response, '?stars=5&amp;sort=relevant#review-wall')
        self.assertContains(response, '?stars=4&amp;sort=highest#review-wall')

    def test_contact(self):
        print('Test Contact')
        page = '/contact'
        
        resp = self.client.get(page)
        self.assertEqual(resp.status_code, 200, msg=f"{page} not found...")
        self.assertFalse(self.has_missing_links(resp))

class GoogleReviewSyncFailureTests(TestCase):
    def test_failed_sync_does_not_move_the_last_updated_date(self):
        last_synced = timezone.now() - timedelta(days=19)
        GoogleReviewStats.objects.create(
            pk=1, last_synced=last_synced, last_status='OK')

        with patch('main.services.google_reviews.fetch_all_reviews',
                   side_effect=GoogleReviewsError('no access')):
            call_command('sync_google_reviews', stdout=StringIO(), stderr=StringIO())

        stats = GoogleReviewStats.objects.get(pk=1)
        self.assertEqual(stats.last_synced, last_synced)
        self.assertTrue(stats.last_status.startswith('FAILED'))
        self.assertIn('no access', stats.last_status)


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