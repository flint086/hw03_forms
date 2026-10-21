# users/tests/test_views.py
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from users.forms import CreationForm

User = get_user_model()

class UserPagesTests(TestCase):
    def setUp(self):
        # Создаём неавторизованный клиент
        self.guest_client = Client()
        # Создаём авторизованный клиент
        self.user = User.objects.create_user(username='TestAuthor')
        self.authorized_client = Client()
        self.authorized_client.force_login(self.user)

    def test_pages_signup_used_correct_template_with_guest_client(self):
        """URL-адрес использует соответствующий шаблон."""
        templates_page_names = {
            reverse('users:signup'): 'users/signup.html',
            reverse('users:password_reset'): 'users/password_reset_form.html',
            reverse('users:password_reset_done'): 'users/password_reset_done.html',
            reverse(
                'users:password_reset_confirm', 
                kwargs={
                    'uidb64': 'Mg', 
                    'token': 'abc-123'
                    }
                ): 'users/password_reset_confirm.html',
            reverse('users:password_reset_complete'): 'users/password_reset_complete.html',
        }
        # Проверяем, что при обращении к name
        # вызывается соответствующий HTML-шаблон
        for reverse_name, template in templates_page_names.items():
            with self.subTest(reverse_name=reverse_name):
                response = self.guest_client.get(reverse_name)
                self.assertTemplateUsed(response, template) 

    def test_password_change_pages_use_correct_template_with_authorized_client(self):
        """URL-адрес использует соответствующий шаблон."""
        templates_page_names = {
            reverse('users:password_change'): 'users/password_change_form.html',
            reverse('users:password_change_done'): 'users/password_change_done.html',
        }
        # Проверяем, что при обращении к name
        # вызывается соответствующий HTML-шаблон
        for reverse_name, template in templates_page_names.items():
            with self.subTest(reverse_name=reverse_name):
                response = self.authorized_client.get(reverse_name)
                self.assertTemplateUsed(response, template) 

    def test_signup_page_show_correct_context(self):
        """на страницу reverse('users:signup') в контексте 
        передаётся форма для создания нового пользователя."""
        # Делаем GET-запрос гостевым клиентом на страницу 'users:signup'
        response = self.guest_client.get(reverse('users:signup'))
        # Забираем из контекста объект по ключу 'form'
        form_object = response.context['form']
        # Через assertIsInstance сверяем его с классом CreationForm
        self.assertIsInstance(form_object, CreationForm)