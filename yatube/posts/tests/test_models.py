# posts/tests/test_models.py
from django.contrib.auth import get_user_model
from django.test import TestCase

from ..models import Group, Post

User = get_user_model()


class PostModelTest(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(username='auth')
        cls.group = Group.objects.create(
            title='Тестовая группа',
            slug='Тестовый слаг',
            description='Тестовое описание',
        )
        cls.post = Post.objects.create(
            author=cls.user,
            text='Тестовый пост',
        )


    def test_models_have_correct_object_names(self):
        """Проверяем, что у моделей корректно работает __str__."""
        post = self.post  # Обращаемся к посту, созданному в setUpClass
        group = self.group # Обращаемся к группе

        # Словарь: ключ — объект, значение — ожидаемый результат str(объект)
        field_str_values = {
            post: post.text[:15],
            group: group.title,
        }

        for model_object, expected_value in field_str_values.items():
            with self.subTest(model_object=model_object):
                self.assertEqual(
                    str(model_object), expected_value,
                    f'Метод __str__ неверно работает для {model_object.__class__.__name__}'
                )

    def test_verbose_name(self):
        """verbose_name в полях совпадает с ожидаемым."""
        field_verboses = {
            'text': 'Текст поста',
            'author': 'Автор',
            'group': 'Группа',
        }
        for field, expected_value in field_verboses.items():
            with self.subTest(field=field):
                # 1. Идем в _meta, берем поле по имени и достаем его verbose_name
                response = self.post._meta.get_field(field).verbose_name       
                # 2. Сравниваем реальное имя с тем, что мы ожидаем
                self.assertEqual(response, expected_value)
    
    def test_help_text(self):
        """help_text в полях совпадает с ожидаемым."""
        field_help_texts = {
            'text': 'Введите текст поста',
            'group': 'Группа, к которой будет относиться пост',
        }
        for field, expected_value in field_help_texts.items():
            with self.subTest(field=field):
                # 1. Идем в _meta, берем поле по имени и достаем его help_text
                response = self.post._meta.get_field(field).help_text       
                # 2. Сравниваем реальное имя с тем, что мы ожидаем
                self.assertEqual(response, expected_value)