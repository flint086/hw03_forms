from django.core.exceptions import ValidationError  # ПРАВИЛЬНЫЙ ИМПОРТ

def validate_not_empty(value):
    # Добавим .strip(), чтобы пробелы тоже считались пустотой
    if value is None or value.strip() == '':
        raise ValidationError(
            'А кто поле будет заполнять, Пушкин?',
            params={'value': value},
        )