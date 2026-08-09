# posts/tests/test_forms.py
# Каждый логический набор тестов — это класс, 
# который наследуется от базового класса TestCase
from posts.forms import PostForm
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from posts.models import Post, Group
from django.urls import reverse

User = get_user_model()


class PostCreateFormTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Создавем пользователя 'TestAuthor'
        cls.user = User.objects.create_user(username='TestAuthor')
        # Создаем тестовую группу
        cls.group = Group.objects.create(
            title='Тестовый заголовок',
            slug='first',
            description='Тестовый текст',
        )  
        # Создаем тестовый пост
        cls.post = Post.objects.create(
            text='Старый текст',
            author=cls.user
        )

    def setUp(self):
        # Берём созданного в setUpClass автора и логиним клиент
        self.authorized_client = Client()
        self.authorized_client.force_login(self.user)

    def test_create_post(self):
        """Валидная форма создает запись в Post."""
        # 1. Замеряем количество постов в базе ДО отправки
        post_count = Post.objects.count()        
        # 2. Собираем данные формы
        form_data = {'text': 'Тестовый текст'}        
        # 3. Отправляем POST-запрос авторизованным клиентом
        response = self.authorized_client.post(
            reverse('posts:post_create'),
            data=form_data,
            follow=True
        )        
        # 4. Проверяем, что нас перенаправило в профайл автора
        self.assertRedirects(
            response, reverse('posts:profile', kwargs={'username': self.user.username})
            )       
        # 5. Проверяем, что в базе стало на один пост больше
        self.assertEqual(Post.objects.count(), post_count + 1)

    def test_edit_post(self):
        """Валидная форма редактирует запись в Post."""
        # Замеряем количество постов в базе ДО отправки
        post_count = Post.objects.count()
        # Собираем новые данные формы
        form_data = {'text': 'Новый текст поста'}
        # Отправляем POST-запрос на страницу редактирования
        response = self.authorized_client.post(
            reverse('posts:post_edit', args=(self.post.id,)),
            data=form_data,
            follow=True            
        )
        # Проверка редиректа
        self.assertRedirects(response, reverse('posts:post_detail', args=(self.post.id,)))
        # Проверяем, что общее количество постов не изменилось
        self.assertEqual(Post.objects.count(), post_count)
        # Проверяем, что текст поста в базе действительно обновился
        edited_post = Post.objects.get(id=self.post.id)
        self.assertEqual(edited_post.text, 'Новый текст поста')