from django.contrib import admin
from .models import Cinema, Movie, Session, Hall, Seat, Ticket

# Регистрация стандартных моделей
admin.site.register(Cinema)
admin.site.register(Movie)
admin.site.register(Session)

# Регистрация новых моделей для выбора мест
admin.site.register(Hall)
admin.site.register(Seat)
admin.site.register(Ticket)
