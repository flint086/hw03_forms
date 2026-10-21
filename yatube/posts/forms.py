# posts/forms.py
from django import forms
from .models import Contact, Post


class ContactForm(forms.ModelForm):
    class Meta:
        # На основе какой модели создаётся класс формы
        model = Contact
        # Укажем, какие поля будут в форме
        fields = ('name', 'email', 'subject', 'body') 

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('group', 'text') # Поля, которые увидит юзер
        # Можно добавить красивые подсказки (labels)
        labels = {
            'group': 'Группа',
            'text': 'Текст поста',
        }
        error_messages = {
            'text': {
                'required': 'А кто поле будет заполнять, Пушкин?',
            },
        }