from django.contrib import admin
# Из модуля models импортируем модель Post
from .models import Post, Group, Contact

class PostAdmin(admin.ModelAdmin):
    # Перечисляем поля, которые должны отображаться в админке
    list_display = ('pk', 'text', 'pub_date', 'author', 'group') 
    # Чтобы можно было менять группу прямо из списка:
    list_editable = ('group',)
    # Добавляем интерфейс для поиска по тексту постов
    search_fields = ('text',) 
    # Добавляем возможность фильтрации по дате
    list_filter = ('pub_date',) 
    # Это свойство сработает для всех колонок: где пусто — там будет эта строка 
    empty_value_display = '-пусто-'

class ContactAdmin(admin.ModelAdmin):
    # Поля, которые будут видны в общем списке всех контактов
    list_display = ('pk', 'name', 'email', 'subject', 'text') 
    
    # Поля, которые можно будет редактировать внутри формы
    # Убедись, что 'text' есть в этом списке!
    fields = ('name', 'email', 'subject', 'body', 'text', 'is_answered')

# При регистрации модели Post источником конфигурации для неё назначаем
# класс PostAdmin
admin.site.register(Post, PostAdmin) 

# Регистрируем Группы (просто модель)
admin.site.register(Group)

# Регистрация модели
admin.site.register(Contact, ContactAdmin)