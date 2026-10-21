# posts/tests/test_urls.py
from django.contrib.auth import get_user_model
from django.test import TestCase, Client

from posts.models import Post, Group

from http import HTTPStatus

User = get_user_model()

class StaticURLTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Создадим запись в БД для проверки доступности адреса group/test-slug/
        cls.group = Group.objects.create(
            title='Тестовый заголовок',
            description='Тестовый текст',
            slug='test-slug',
        )
        # 1. Создаем Автора
        cls.author = User.objects.create_user(username='PostAuthor')
        # 2. Создаем простого юзера (не автора)
        cls.user = User.objects.create_user(username='JustUser')
        # 3. Создаем пост и ОБЯЗАТЕЛЬНО назначаем автором первого юзера
        cls.post = Post.objects.create(
            author=cls.author,
            text='Тестовый текст',
        )

    def setUp(self):
        # Устанавливаем данные для тестирования
        # Создаём экземпляр клиента. Он неавторизован.
        self.guest_client = Client()
        # Авторизованный (но не автор!)
        self.authorized_client = Client()
        # Авторизуем пользователя
        self.authorized_client.force_login(self.user) # Это JustUser
        # Автор поста
        self.author_client = Client()
        # Авторизуем пользователя
        self.author_client.force_login(self.author) # Это PostAuthor

    def test_public_urls_at_desired_location(self):
        """Проверка доступности публичных страниц."""
        public_urls = (
            '/',
            f'/group/{self.group.slug}/',
            f'/profile/{self.user.username}/',
            f'/posts/{self.post.id}/',
        )
        for url in public_urls:
            with self.subTest(url=url):
                response = self.guest_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    # Проверяем доступность страниц для авторизованного пользователя
    def test_task_create_post_exists_at_desired_location(self):
        """Страница /create/ доступна авторизованному пользователю."""
        response = self.authorized_client.get('/create/')
        self.assertEqual(response.status_code, HTTPStatus.OK)    

    # Проверяем доступность удаления страниц для авторизованного пользователя
    def test_task_delete_alien_post_exists_at_desired_location(self):
        """Страница /posts/<post_id>/delete/ не доступна авторизованному пользователю."""
        response = self.authorized_client.get(f'/posts/{self.post.id}/delete/')
        self.assertEqual(response.status_code, HTTPStatus.FOUND) 

    # Проверяем доступность страниц для автора
    def test_task_edit_post_exists_at_desired_location(self):
        """Страница /posts/<post_id>/edit/ доступна автору."""
        response = self.author_client.get(f'/posts/{self.post.id}/edit/')
        self.assertEqual(response.status_code, HTTPStatus.OK)

    # Проверяем доступность удаления страниц для автора
    def test_task_delete_myself_post_exists_at_desired_location(self):
        """Страница /posts/<post_id>/delete/ доступна автору."""
        response = self.author_client.get(f'/posts/{self.post.id}/delete/')
        self.assertEqual(response.status_code, HTTPStatus.FOUND)        

    def test_redirects_for_anonymous(self):
        """Проверяем редиректы гостя одним циклом."""
        redirect_urls = {
            '/create/': '/auth/login/?next=/create/',
            f'/posts/{self.post.id}/edit/': f'/auth/login/?next=/posts/{self.post.id}/edit/',
        }
        for url, expected_redirect in redirect_urls.items():
            with self.subTest(url=url): # ВОТ ОНО!
                response = self.guest_client.get(url, follow=True)
                self.assertRedirects(response, expected_redirect)
        
    # Проверка вызываемых шаблонов для каждого адреса
    def test_urls_uses_correct_template(self):
        """URL-адрес использует соответствующий шаблон."""
        templates_url_names = {
            '/' : 'posts/index.html',
            f'/group/{self.group.slug}/' : 'posts/group_list.html',
            f'/profile/{self.user.username}/' : 'posts/profile.html',
            f'/posts/{self.post.id}/' : 'posts/post_detail.html',
            '/create/' : 'posts/create_post.html',
            f'/posts/{self.post.id}/edit/' : 'posts/create_post.html',
        }
        for url, template in templates_url_names.items():
            with self.subTest(url=url):
                response = self.author_client.get(url)
                self.assertTemplateUsed(response, template)

    def test_unexisting_page_returns_404(self):
        """Запрос к несуществующей странице вернёт ошибку 404."""
        response = self.guest_client.get(f'/unexisting_page/')
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)  