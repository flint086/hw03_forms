# posts/views.py
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
# Импортируем модель, чтобы обратиться к ней
from .models import Post, Group
# Точка перед именем файла означает "ищи в текущей папке"
from .forms import PostForm
from django.contrib.auth import get_user_model
from posts.forms import ContactForm


User = get_user_model()

def index(request):
    post_list = Post.objects.all()
    # Если порядок сортировки определен в классе Meta модели,
    # запрос будет выглядеть так:
    # post_list = Post.objects.all()
    # Показывать по 10 записей на странице.
    paginator = Paginator(post_list, 10) 
    # Из URL извлекаем номер запрошенной страницы - это значение параметра page
    page_number = request.GET.get('page')
    # Получаем набор записей для страницы с запрошенным номером
    page_obj = paginator.get_page(page_number)
    # Отдаем в словаре контекста
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'posts/index.html', context)

# Новая функция для групп
def group_posts(request, slug):
    group = get_object_or_404(Group, slug=slug)
    post_list = group.group_posts.all() # Получаем все посты группы
    
    # Создаем паджинатор: 10 постов на одну страницу
    paginator = Paginator(post_list, 10) 
    
    # Получаем номер страницы из параметров запроса
    page_number = request.GET.get('page')
    
    # Получаем объект страницы
    page_obj = paginator.get_page(page_number)
    
    context = {
        'group': group,
        'page_obj': page_obj,  # ВАЖНО: Тест ищет именно этот ключ
    }
    return render(request, 'posts/group_list.html', context)

def user_contact(request):
    # Проверяем, получен POST-запрос или какой-то другой:
    if request.method == 'POST':
        # Создаём объект формы класса ContactForm
        # и передаём в него полученные данные
        form = ContactForm(request.POST)

        # Если все данные формы валидны - работаем с "очищенными данными" формы
        if form.is_valid():
            # Берём валидированные данные формы из словаря form.cleaned_data
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['body']
            # При необходимости обрабатываем данные
            # ...
            # сохраняем объект в базу
            form.save()
            
            # Функция redirect перенаправляет пользователя 
            # на другую страницу сайта, чтобы защититься 
            # от повторного заполнения формы
            return redirect('/thank-you/')

        # Если условие if form.is_valid() ложно и данные не прошли валидацию - 
        # передадим полученный объект в шаблон,
        # чтобы показать пользователю информацию об ошибке

        # Заодно заполним все поля формы данными, прошедшими валидацию, 
        # чтобы не заставлять пользователя вносить их повторно
        return render(request, 'contact.html', {'form': form})

    # Если пришёл не POST-запрос - создаём и передаём в шаблон пустую форму
    # пусть пользователь напишет что-нибудь
    form = ContactForm()
    return render(request, 'contact.html', {'form': form}) 

@login_required
def post_create(request):
    # Если пришли данные (POST) — берем их, если просто зашли на страницу — форма пустая
    form = PostForm(request.POST or None)
    
    if form.is_valid():
        # commit=False значит "подготовь объект, но в базу пока не клади"
        post = form.save(commit=False)
        post.author = request.user # Назначаем автора — текущего юзера
        post.save() # А теперь сохраняем!
        return redirect('posts:profile', username=request.user.username)
    
    return render(request, 'posts/post_create.html', {'form': form})

@login_required
def post_delete(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    # Проверка: только автор может удалить пост
    if post.author == request.user:
        post.delete()
    return redirect('posts:profile', username=request.user.username)

def profile(request, username):
    author = get_object_or_404(User, username=username)
    post_list = author.posts.all()
    paginator = Paginator(post_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'author': author,
        'page_obj': page_obj,
    }
    return render(request, 'posts/profile.html', context)


def post_detail(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    # Находим самый свежий пост именно этого автора
    latest_post = Post.objects.filter(author=post.author).latest('pub_date')
    context = {
        'post': post,
        # Если ID текущего поста совпадает с ID самого свежего поста автора
        'is_author_latest': post.id == latest_post.id,
    }
    return render(request, 'posts/post_detail.html', context)

@login_required
def post_edit(request, post_id):
    post = get_object_or_404(Post, pk=post_id) 
    # Проверка: если зашел не автор — отправляем его на страницу поста
    if post.author != request.user:
        return redirect('posts:post_detail', post_id=post_id)
    # Передаем instance=post, чтобы форма заполнилась текущим текстом
    form = PostForm(request.POST or None, instance=post)  
    if form.is_valid():
        form.save()
        return redirect('posts:post_detail', post_id=post_id)  
    context = {
        'post': post,
        'form': form,
        'is_edit': True, # Флаг для шаблона, чтобы менять заголовок
    }
    return render(request, 'posts/post_create.html', context)