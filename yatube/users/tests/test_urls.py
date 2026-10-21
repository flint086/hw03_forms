#users/tests/test_urls.py

from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse
from http import HTTPStatus

User = get_user_model()

class UsersURLTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 1. Создаем простого юзера (не автора)
        cls.user = User.objects.create_user(username='JustUser')


    def setUp(self):
        # Устанавливаем данные для тестирования
        # Создаём экземпляр клиента. Он неавторизован.
        self.guest_client = Client()
        # Авторизованный (но не автор!)
        self.authorized_client = Client()
        # Авторизуем пользователя
        self.authorized_client.force_login(self.user) # Это JustUser


    def test_public_urls_at_desired_location(self):
        """Проверка доступности публичных страниц."""
        public_urls = (
            reverse('users:signup'),
            reverse('users:login'),
            reverse('users:logout'),
            reverse('users:password_reset'),
            reverse('users:password_reset_done'),
            reverse('users:password_reset_complete'),
        )
        for url in public_urls:
            with self.subTest(url=url):
                response = self.guest_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)


    def test_unpublic_urls_at_desired_location(self):
        """Проверка доступности непубличных страниц."""
        unpublic_urls = (
            reverse('users:password_change'),
            reverse('users:password_change_done'), 
        )
        for url in unpublic_urls:
            with self.subTest(url=url):
                response = self.authorized_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)


    def test_password_change_redirect_anonymous(self):
        """Проверяем редиректы для гостя на защищенные страницы."""
        # Собираем хвост для редиректа заранее
        login_url = reverse('users:login')
        redirect_urls = {
            # Ключ: куда заходим | Значение: куда нас должны выкинуть
            reverse('users:password_change'): f'{login_url}?next={reverse("users:password_change")}',
            reverse('users:password_change_done'): f'{login_url}?next={reverse("users:password_change_done")}',
        }
        for url, expected_redirect in redirect_urls.items():
            with self.subTest(url=url):
                response = self.guest_client.get(url)
                self.assertRedirects(response, expected_redirect)


    # Проверка вызываемых шаблонов для каждого адреса
    def test_urls_uses_correct_template(self):
        """URL-адрес использует соответствующий шаблон."""
        templates_url_names = {
            reverse('users:signup') : 'users/signup.html',
            reverse('users:login') : 'users/login.html',
            reverse('users:password_change') : 'users/password_change_form.html',
            reverse('users:password_change_done') : 'users/password_change_done.html',
            reverse('users:password_reset') : 'users/password_reset_form.html',
            reverse('users:password_reset_done') : 'users/password_reset_done.html',
            reverse('users:password_reset_complete') : 'users/password_reset_complete.html',     
            reverse('users:logout') : 'users/logged_out.html',       
        }
        for address, template in templates_url_names.items():
            with self.subTest(address=address):
                response = self.authorized_client.get(address)
                print(f'URL: {address}, STATUS: {response.status_code}')
                self.assertTemplateUsed(response, template)        