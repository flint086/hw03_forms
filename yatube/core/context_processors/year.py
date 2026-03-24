# yatube/core/context_processors

from datetime import datetime

def year(request):
    # Исправлено .no() на .now()
    current_year = datetime.now().year 
    return {
        'year': current_year
    }