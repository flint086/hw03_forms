# about/tests/test_views.py
from django.test import TestCase, Client
from django.urls import reverse

class AboutPagesTests(TestCase):
    def setUp(self):
        # Создаём неавторизованный клиент
        self.guest_client = Client()

    def test_aboute_pages_use_correct_template(self):
        """URL-адрес использует соответствующий шаблон."""
        templates_page_names = {
            reverse('about:author'): 'about/author.html',
            reverse('about:tech'): 'about/tech.html',
        }
        # Проверяем, что при обращении к name
        # вызывается соответствующий HTML-шаблон
        for reverse_name, template in templates_page_names.items():
            with self.subTest(reverse_name=reverse_name):
                response = self.guest_client.get(reverse_name)
                self.assertTemplateUsed(response, template) 