# posts/tests/test_views.py
# Каждый логический набор тестов — это класс, 
# который наследуется от базового класса TestCase
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django import forms

from posts.models import Post, Group

User = get_user_model()


class PostPagesTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.group = Group.objects.create(
            title='Тестовая группа',
            slug='test-slug',
            description='Тестовое описание',
        )
        cls.another_group = Group.objects.create(
            title='Чужая группа',
            slug='other-slug',
            description='Тестовое описание',
        )
        cls.post = Post.objects.create(
            text='Тестовый текст поста',
            author=User.objects.create_user(username='TestAuthor'),
            group=cls.group,
        )

    def setUp(self):
        # Создаём неавторизованный клиент
        self.guest_client = Client()
        # Создаём авторизованный клиент
        self.user = User.objects.get(username='TestAuthor')
        self.authorized_client = Client()
        self.authorized_client.force_login(self.user)

    def test_pages_uses_correct_template(self):
        """URL-адрес использует соответствующий шаблон."""
        # Собираем в словарь пары "имя_html_шаблона: reverse(name)"
        templates_page_names = {
            reverse('posts:index'): 'posts/index.html',
            reverse('posts:group_list', kwargs={'slug': 'test-slug'}): 'posts/group_list.html',
            reverse('posts:profile', kwargs={'username': self.user.username}): 'posts/profile.html',
            reverse('posts:post_detail', kwargs={'post_id': self.post.id}): 'posts/post_detail.html',
            reverse('posts:post_edit', kwargs={'post_id': self.post.id}): 'posts/create_post.html',
            reverse('posts:post_create'): 'posts/create_post.html',
        }
        # Проверяем, что при обращении к name
        # вызывается соответствующий HTML-шаблон
        for reverse_name, template in templates_page_names.items():
            with self.subTest(reverse_name=reverse_name):
                response = self.authorized_client.get(reverse_name)
                self.assertTemplateUsed(response, template)       


    def test_index_page_show_correct_context(self):
        # Проверим, что на странице index находится список постов
        """Шаблон index сформирован с правильным контекстом."""
        response = self.authorized_client.get(reverse('posts:index'))
        # Взяли первый элемент из списка и проверили, что его содержание
        # совпадает с ожидаемым
        first_object = response.context['page_obj'][0]
        self.assertEqual(first_object.text, self.post.text)
        self.assertEqual(first_object.author, self.post.author)
        self.assertEqual(first_object.group, self.post.group)

    def test_group_list_page_show_correct_context(self):
        # Проверим, что список постов, отфильтрованных по группе, 
        # правильный
        """Шаблон group_list сформирован с правильным контекстом."""
        response = self.authorized_client.get(
            reverse('posts:group_list', kwargs={'slug': self.group.slug})
            )
        first_object = response.context['page_obj'][0]        
        self.assertEqual(first_object.text, self.post.text)
        self.assertEqual(first_object.author, self.post.author)
        self.assertEqual(first_object.group, self.post.group)
        self.assertEqual(response.context['group'], self.group)

    def test_profile_page_show_correct_context(self):
        # Проверим, что список постов, отфильтрованных по пользователю, 
        # правильный
        """Шаблон profile сформирован с правильным контекстом."""
        response = self.authorized_client.get(
            reverse('posts:profile', kwargs={'username': self.user.username})
            )
        first_object = response.context['page_obj'][0]        
        self.assertEqual(first_object.text, self.post.text)
        self.assertEqual(first_object.author, self.post.author)
        self.assertEqual(first_object.group, self.post.group)
        self.assertEqual(response.context['author'], self.user)

    # Проверяем, что один пост, отфильтрованный по id
    # содержит ожидаемые значения
    def test_post_detail_pages_show_correct_context(self):
        """Шаблон post_detail сформирован с правильным контекстом."""
        response = self.authorized_client.get(
            reverse('posts:post_detail', kwargs={'post_id': self.post.id})
            )
        self.assertEqual(response.context['post'].author, self.post.author)
        self.assertEqual(response.context['post'].text, self.post.text)
        self.assertEqual(response.context['post'].group, self.post.group)

    def test_post_create_page_show_correct_context(self):
        """Шаблон post_create сформирован с правильным контекстом."""
        response = self.authorized_client.get(reverse('posts:post_create'))
        # Словарь ожидаемых типов полей формы:
        # указываем, объектами какого класса должны быть поля формы
        form_fields = {
            # При создании формы поля модели типа TextField
            # преобразуются в CharField с виджетом forms.Textarea
            'text': forms.fields.CharField,
            'group': forms.fields.ChoiceField,
        }
        # Проверяем, что типы полей формы в словаре context
        # соответствуют ожиданиям
        for value, expected in form_fields.items():
            with self.subTest(value=value):
                form_field = response.context['form'].fields[value]
                # Проверяет, что поле формы является экземпляром
                # указанного класса
                self.assertIsInstance(form_field, expected)

    def test_post_create_page_show_correct_context_edit_post(self):
        """Шаблон post_create сформирован с правильным контекстом (edit post)."""
        response = self.authorized_client.get(
            reverse('posts:post_edit', kwargs={'post_id': self.post.id})
            )
        # Словарь ожидаемых типов полей формы:
        # указываем, объектами какого класса должны быть поля формы
        form_fields = {
            # При создании формы поля модели типа TextField
            # преобразуются в CharField с виджетом forms.Textarea
            'text': forms.fields.CharField,
            'group': forms.fields.ChoiceField,
        }
        # Проверяем, что типы полей формы в словаре context
        # соответствуют ожиданиям
        for value, expected in form_fields.items():
            with self.subTest(value=value):
                form_field = response.context['form'].fields[value]
                # Проверяет, что поле формы является экземпляром
                # указанного класса
                self.assertIsInstance(form_field, expected)

    def test_post_create_page_show_correct_context_dop(self):
        """Шаблон post_create сформирован с правильным контекстом (доп)."""
        # Проверяем, что если при создании поста указать группу,
        # то этот пост появляется на главной странице сайта
        response = self.authorized_client.get(reverse('posts:index'))
        first_object = response.context['page_obj'][0]
        self.assertEqual(first_object, self.post)
        # Проверяем, что если при создании поста указать группу,
        # то этот пост не появляется в группе, для которой он 
        # не предназначен      
        response = self.authorized_client.get(
            reverse('posts:group_list', kwargs={'slug': self.another_group.slug})
            )
        self.assertEqual(len(response.context['page_obj']), 0)
        # Проверяем, что если при создании поста указать группу,
        # то этот пост появляется в группе, для которой он 
        # предназначен         
        response = self.authorized_client.get(
            reverse('posts:group_list', kwargs={'slug': self.group.slug})
            )
        first_object = response.context['page_obj'][0]
        self.assertEqual(first_object, self.post)
        # Проверяем, что этот пост появляется в профайле автора,
        # который его создал 
        response = self.authorized_client.get(
            reverse('posts:profile', kwargs={'username': self.user.username})
            )
        first_object = response.context['page_obj'][0]
        self.assertEqual(first_object, self.post)

    def test_signup_form_creates_user(self):
        """Валидная форма регистрации создает нового пользователя в базе."""
        # Замеряем количество пользователей зарегистрировано на сайте ДО отправки формы
        users_count = User.objects.count()
        # Собираем данные формы
        form_data = {
            'first_name': 'Ivan',
            'last_name': 'Ivanov',
            'username': 'NewUser',
            'email': 'new@user.com',
            'password1': 'VeryHardPassword123!',
            'password2': 'VeryHardPassword123!',
        }
        # Отправляем POST-запрос гостевым клиентом
        response = self.guest_client.post(
            reverse('users:signup'),
            data=form_data,
            follow=True
        )
        # Проверяем, что нас перенаправило на главную страницу
        self.assertRedirects(response, reverse('posts:index'))
        # Проверяем, что в базе стало на одного юзера больше
        self.assertEqual(User.objects.count(), users_count + 1)