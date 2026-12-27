from django.contrib.auth.models import User
from django.core import mail
from django.test import override_settings
from django.test import TestCase
from django.urls import reverse
from django.conf import settings

from apps.admin_panel.models import (
    AnnualReport, DirectoryEntry, Event, News, NoticeBoard, Quotation, RecruitmentPost,
    SitePage, Tender,
)


class AuthFlowTests(TestCase):
    def test_admin_can_change_username_and_login_with_new_username(self):
        user = User.objects.create_user(
            username='old-admin-username',
            password='Pass1234!',
            is_staff=True,
        )
        self.client.force_login(user)

        response = self.client.post(reverse('admin_panel:change_username'), {
            'username': 'new-admin-username',
        })

        user.refresh_from_db()
        self.assertRedirects(response, reverse('admin_panel:dashboard'))
        self.assertEqual(user.username, 'new-admin-username')

        self.client.logout()
        login_response = self.client.post(reverse('admin_panel:login'), {
            'username': 'new-admin-username',
            'password': 'Pass1234!',
        })
        self.assertRedirects(login_response, reverse('admin_panel:dashboard'))

    def test_admin_can_change_password_without_being_logged_out(self):
        user = User.objects.create_user(
            username='password-admin@example.com',
            password='OldPass123!',
            is_staff=True,
        )
        self.client.force_login(user)

        response = self.client.post(reverse('admin_panel:change_password'), {
            'old_password': 'OldPass123!',
            'new_password1': 'NewPass123!',
            'new_password2': 'NewPass123!',
        })

        user.refresh_from_db()
        self.assertRedirects(response, reverse('admin_panel:dashboard'))
        self.assertTrue(user.check_password('NewPass123!'))
        self.assertEqual(response.wsgi_request.user.pk, user.pk)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_contact_confirmation_reaches_submitter_and_foundation(self):
        response = self.client.post(reverse('contact_submit'), {
            'name': 'Asha Patil',
            'email': 'asha@example.com',
            'phone': '9876543210',
            'subject': 'General Inquiry',
            'message': 'Please share more information.',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(mail.outbox[-1].to, ['asha@example.com', settings.EMAIL_HOST_USER])

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_feedback_confirmation_reaches_submitter_and_foundation(self):
        response = self.client.post(reverse('Feedback'), {
            'feedbackCategory': 'Comments',
            'feedbackText': 'The website is helpful.',
            'inputFirstName': 'Asha',
            'inputLastName': 'Patil',
            'inputEmail': 'asha@example.com',
            'phone': '9876543210',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(mail.outbox[-1].to, ['asha@example.com', settings.EMAIL_HOST_USER])

    def test_google_authentication_is_configured_for_verified_email_accounts(self):
        google_settings = settings.SOCIALACCOUNT_PROVIDERS['google']

        self.assertTrue(google_settings['EMAIL_AUTHENTICATION'])
        self.assertTrue(google_settings['EMAIL_AUTHENTICATION_AUTO_CONNECT'])
        self.assertTrue(google_settings['VERIFIED_EMAIL'])

    def test_admin_login_does_not_appear_as_website_login(self):
        admin_user = User.objects.create_user(
            username='admin@example.com',
            email='admin@example.com',
            password='Pass1234!',
            is_staff=True,
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-en="Login"')
        self.assertNotContains(response, 'data-en="My Account"')

    def test_admin_credentials_are_rejected_by_website_login(self):
        User.objects.create_user(
            username='admin-login@example.com',
            password='Pass1234!',
            is_staff=True,
        )

        response = self.client.post(reverse('login'), {
            'email': 'admin-login@example.com',
            'password': 'Pass1234!',
        })

        self.assertEqual(response.status_code, 302)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_password_reset_requires_verified_otp(self):
        user = User.objects.create_user(
            username='otp-required@example.com',
            email='otp-required@example.com',
            password='OldPass123!',
        )
        session = self.client.session
        session['pending_reset_user'] = user.email
        session['reset_user_id'] = user.id
        session.save()

        response = self.client.post(reverse('reset_password'), {
            'new_password': 'NewPass123!',
            'confirm_password': 'NewPass123!',
        })

        user.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(user.check_password('OldPass123!'))

    def test_login_with_valid_credentials(self):
        User.objects.create_user(
            username='test@example.com',
            email='test@example.com',
            password='Pass1234!'
        )

        response = self.client.post(reverse('login'), {
            'email': 'test@example.com',
            'password': 'Pass1234!'
        })

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('home'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_register_creates_user(self):
        response = self.client.post(reverse('register'), {
            'first_name': 'Asha',
            'last_name': 'Patil',
            'email': 'asha@example.com',
            'phone': '9876543210',
            'password': 'Pass1234!',
            'confirm_password': 'Pass1234!'
        })

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(email='asha@example.com').exists())

    def test_forgot_password_starts_reset_flow(self):
        User.objects.create_user(
            username='reset@example.com',
            email='reset@example.com',
            password='Pass1234!'
        )

        response = self.client.post(reverse('forgot_password'), {
            'email_or_phone': 'reset@example.com'
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Account verified')
        self.assertEqual(self.client.session.get('pending_reset_user'), 'reset@example.com')

    def test_reset_password_updates_user_password(self):
        user = User.objects.create_user(
            username='reset2@example.com',
            email='reset2@example.com',
            password='OldPass123!'
        )
        session = self.client.session
        session['pending_reset_user'] = user.email
        session['otp_verified'] = True
        session.save()

        response = self.client.post(reverse('reset_password'), {
            'new_password': 'NewPass123!',
            'confirm_password': 'NewPass123!'
        })

        user.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(user.check_password('NewPass123!'))


class LanguageSwitcherTests(TestCase):
    def test_home_page_contains_language_switcher_markup(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-language-switcher')

    def test_home_page_contains_chatbot_widget(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="chat-icon"')
        self.assertContains(response, 'id="chatbox"')
        self.assertContains(response, "fetch('/chatbot/'")

    def test_home_page_includes_dynamic_footer_stats(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Last Updated')
        self.assertContains(response, 'Visitors')
        self.assertIn('footer_last_updated', response.context)
        self.assertIn('visitor_count', response.context)

class SearchNewsFilterTests(TestCase):
    def test_news_search_filters_results(self):
        News.objects.create(
            title_en="Health Camp Nashik",
            content_en="Community health support",
            published_date="2026-08-01",
            is_published=True,
        )
        News.objects.create(
            title_en="Education Workshop",
            content_en="Learning support",
            published_date="2026-08-02",
            is_published=True,
        )

        response = self.client.get(reverse('news'), {'q': 'health'})

        self.assertContains(response, 'Health Camp Nashik')
        self.assertNotContains(response, 'Education Workshop')
        self.assertContains(response, 'value="health"')

    def test_listing_search_matches_marathi_text(self):
        listings = (
            (AnnualReport, 'annual_report', {'title_en': 'Annual Marathi', 'title_mr': 'वार्षिक अहवाल', 'description_en': '', 'description_mr': '', 'document': 'report.pdf', 'published_date': '2026-08-01'}),
            (RecruitmentPost, 'recruitment', {'position_en': 'Marathi Recruitment', 'position_mr': 'भरती पद', 'description_en': '', 'description_mr': '', 'last_date': '2026-08-31'}),
            (NoticeBoard, 'notice_board', {'title_en': 'Marathi Notice', 'title_mr': 'सूचना फलक', 'description_en': '', 'description_mr': 'महत्त्वाची सूचना', 'published_date': '2026-08-01'}),
            (Tender, 'tenders', {'title_en': 'Marathi Tender', 'title_mr': 'निविदा', 'description_en': '', 'description_mr': '', 'published_date': '2026-08-01'}),
            (Quotation, 'invitation_quotation', {'title_en': 'Marathi Quotation', 'title_mr': 'दरपत्रक', 'description_en': '', 'description_mr': '', 'published_date': '2026-08-01'}),
            (News, 'news', {'title_en': 'Marathi News', 'title_mr': 'ताज्या बातम्या', 'content_en': '', 'content_mr': '', 'published_date': '2026-08-01'}),
        )

        for model, url_name, fields in listings:
            model.objects.create(**fields)
            response = self.client.get(reverse(url_name), {'q': fields.get('title_mr') or fields.get('position_mr')})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, fields.get('title_en') or fields.get('position_en'))


class PublicListingPaginationTests(TestCase):
    def test_requested_list_pages_have_ten_items_and_working_links(self):
        models_and_urls = (
            (AnnualReport, 'annual_report', {'document': 'report.pdf', 'published_date': '2026-08-01'}),
            (DirectoryEntry, 'directory', {'document': 'directory.pdf'}),
            (RecruitmentPost, 'recruitment', {'last_date': '2026-08-31'}),
            (NoticeBoard, 'notice_board', {'published_date': '2026-08-01'}),
            (Tender, 'tenders', {'published_date': '2026-08-01'}),
            (Quotation, 'invitation_quotation', {'published_date': '2026-08-01'}),
            (News, 'news', {'published_date': '2026-08-01'}),
        )

        for model, url_name, extra_fields in models_and_urls:
            for index in range(11):
                fields = {'title_en': f'Listing {index}', 'title_mr': ''}
                if model is RecruitmentPost:
                    fields = {'position_en': f'Listing {index}', 'position_mr': ''}
                if model is News:
                    fields['content_en'] = ''
                    fields['content_mr'] = ''
                elif model not in (DirectoryEntry, AnnualReport):
                    fields['description_en'] = ''
                    fields['description_mr'] = ''
                fields.update(extra_fields)
                model.objects.create(**fields)

            first_page = self.client.get(reverse(url_name), {'q': 'listing', 'page': 1})
            second_page = self.client.get(reverse(url_name), {'q': 'listing', 'page': 2})

            self.assertEqual(first_page.context['page_obj'].paginator.per_page, 10)
            self.assertEqual(len(first_page.context['page_obj'].object_list), 10)
            self.assertEqual(len(second_page.context['page_obj'].object_list), 1)
            query_suffix = '&amp;q=listing' if model is not DirectoryEntry else ''
            self.assertContains(first_page, f'page=2{query_suffix}')
            self.assertContains(second_page, f'page=1{query_suffix}')


class SearchTests(TestCase):
    def test_navbar_search_finds_marathi_news(self):
        News.objects.create(
            title_en="Marathi News",
            title_mr="ताज्या बातम्या",
            content_en="",
            content_mr="",
            published_date="2026-08-01",
            is_published=True,
        )

        response = self.client.get(reverse('site_search'), {'q': 'ताज्या बातम्या'})

        self.assertRedirects(response, '/news/?q=%E0%A4%A4%E0%A4%BE%E0%A4%9C%E0%A5%8D%E0%A4%AF%E0%A4%BE+%E0%A4%AC%E0%A4%BE%E0%A4%A4%E0%A4%AE%E0%A5%8D%E0%A4%AF%E0%A4%BE')

    def test_navbar_search_returns_matching_news(self):
        News.objects.create(
            title_en="Nutrition Awareness",
            content_en="Healthy habits",
            published_date="2026-08-01",
            is_published=True,
        )

        response = self.client.get(reverse('site_search'), {'q': 'nutrition'})

        self.assertRedirects(response, '/news/?q=nutrition')

    def test_navbar_search_includes_static_pages_and_events(self):
        SitePage.objects.create(
            slug="health",
            title_en="Health Services",
            content_en="Medical care and support",
        )
        Event.objects.create(
            title_en="Community Health Camp",
            description_en="Free screening event",
            event_date="2026-08-10",
        )

        response = self.client.get(reverse('site_search'), {'q': 'health'})

        self.assertContains(response, 'Health Services')
        self.assertContains(response, '/health/?q=health')
        self.assertContains(response, 'Community Health Camp')
        self.assertContains(response, '/events/?q=health')

    def test_navbar_search_finds_static_donation_page(self):
        response = self.client.get(reverse('site_search'), {'q': 'donation'})

        self.assertRedirects(response, '/donate/?q=donation')
