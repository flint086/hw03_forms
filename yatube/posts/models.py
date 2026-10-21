# posts/models.py
from django.db import models
from django.contrib.auth import get_user_model
from .validators import validate_not_empty

# Create your models here.
User = get_user_model() 

class Group(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()

    def __str__(self):
        return self.title

class Post(models.Model):
    text = models.TextField(
        verbose_name='Текст поста',  # Понятное имя
        help_text='Введите текст поста',  # Подсказка под полем
        validators=[validate_not_empty]  # Твоя проверка на пустоту
    )
    pub_date = models.DateTimeField(
        'Date published',
        auto_now_add=True
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts',  # Связь: Автор -> Посты
        verbose_name='Автор'   # Имя поля в админке
    )
    # Поле связи с группой:
    group = models.ForeignKey(
        'Group',
        related_name='group_posts',
        blank=True, 
        null=True, 
        on_delete=models.SET_NULL,
        verbose_name='Группа',
        help_text='Группа, к которой будет относиться пост'
    ) 
    class Meta:
        ordering = ['-pub_date'] # Все посты всегда будут сортироваться от новых к старым
        verbose_name = 'Пост'
        verbose_name_plural = 'Посты'
    def __str__(self):
        # выводим текст поста 
        return self.text[:15]     
    
class Contact(models.Model):
    # К полю name подключаем валидатор, проверяющий, что поле не пустое.
    name = models.CharField(max_length=100, validators=[validate_not_empty])
    email = models.EmailField()
    subject = models.CharField(max_length=100)
    # К полю body тоже подключаем валидатор, проверяющий, что поле не пустое.
    body = models.TextField(validators=[validate_not_empty])
    is_answered = models.BooleanField(default=False) 
    text = models.TextField(
        validators=[validate_not_empty], # Здесь НЕ должно быть кавычек, только имя функции
        blank=True # ВАЖНО: добавь это временно, чтобы Django пропустил проверку до валидатора
    )
    def __str__(self):
        return self.name
    # в models.py внутри класса Contact
    def clean(self):
        super().clean()
        # Принудительно вызываем валидатор для поля text
        validate_not_empty(self.text)
        