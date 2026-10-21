#about/tests/test_urls.py

from django.test import TestCase, Client
from django.urls import reverse
from http import HTTPStatus

class StaticURLTests(TestCase):

    def setUp(self):
        self.guest_client = Client()

    def test_public_urls_at_desired_location(self):
        """Проверка доступности публичных страниц."""
        public_urls = (
            reverse('about:tech'),
            reverse('about:author'),
        )
        for url in public_urls:
            with self.subTest(url=url):
                response = self.guest_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    # Проверка вызываемых шаблонов для каждого адреса
    def test_urls_uses_correct_template(self):
        """URL-адрес использует соответствующий шаблон."""
        templates_url_names = {
            reverse('about:author') : 'about/author.html',
            reverse('about:tech') : 'about/tech.html',
        }
        for url, template in templates_url_names.items():
            with self.subTest(url=url):
                response = self.guest_client.get(url)
                self.assertTemplateUsed(response, template)