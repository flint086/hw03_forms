from django.shortcuts import redirect

def authorized_only(func):
    # Функция-обёртка в декораторе может быть названа как угодно
    def check_user(request, *args, **kwargs):
        # В любую view-функцию первым аргументом передаётся объект request,
        # в котором есть булева переменная is_authenticated,
        # определяющая, авторизован ли пользователь.
        if request.user.is_authenticated:
            # Возвращает view-функцию, если пользователь авторизован.
            return func(request, *args, **kwargs)
        # Перенаправляем на имя маршрута. 
        # Допустим, в urls.py у вас написано path('login/', ..., name='login')
        return redirect('users:login')        
    return check_user