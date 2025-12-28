from django.db import models
from django.contrib.auth.models import User 

class Cinema(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название площадки/кинотеатра")
    address = models.CharField(max_length=255, blank=True)
    def __str__(self): return self.name

class Movie(models.Model):
    CATEGORY_CHOICES = [
        ('movie', 'Кино'),
        ('concert', 'Концерт'),
        ('theater', 'Театр'),
        ('sport', 'Спорт'),
    ]
    title = models.CharField(max_length=255, verbose_name="Название")
    poster = models.ImageField(upload_to='posters/', verbose_name="Постер")
    description = models.TextField(verbose_name="Описание", blank=True, null=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='movie', verbose_name="Категория")
    age_limit = models.CharField(max_length=10, default="16+", verbose_name="Возрастной ценз")
    rating = models.FloatField(default=0.0, verbose_name="Рейтинг (только для кино)", blank=True, null=True)
    genres = models.CharField(max_length=255, verbose_name="Жанры (только для кино)", blank=True)
    def __str__(self): return self.title

class Session(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='sessions')
    cinema = models.ForeignKey(Cinema, on_delete=models.CASCADE, verbose_name="Где проводится")
    time = models.DateTimeField(verbose_name="Время начала")
    hall = models.CharField(max_length=100, verbose_name="Зал/Сектор", blank=True)
    price_adult = models.IntegerField(verbose_name="Цена билета (взрослый)")
    price_child = models.IntegerField(verbose_name="Цена детский", blank=True, null=True)
    price_student = models.IntegerField(verbose_name="Цена студент", blank=True, null=True)
    def __str__(self): return f"{self.movie.title} в {self.cinema.name} ({self.time})"

class Hall(models.Model):
    name = models.CharField(max_length=50, verbose_name="Название зала")
    def __str__(self): return self.name

class Seat(models.Model):
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name='seats')
    row = models.PositiveIntegerField(verbose_name="Ряд")
    number = models.PositiveIntegerField(verbose_name="Номер места")
    class Meta:
        unique_together = ('hall', 'row', 'number')
    def __str__(self): return f'{self.hall.name}: ряд {self.row}, место {self.number}'

class Ticket(models.Model):
    TICKET_TYPES = (
        ('adult', 'Взрослый'),
        ('child', 'Детский'),
        ('student', 'Студенческий'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='tickets')
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE)
    ticket_type = models.CharField(max_length=10, choices=TICKET_TYPES, default='adult')
    created_at = models.DateTimeField(auto_now_add=True)
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE)
    ticket_type = models.CharField(max_length=10, choices=TICKET_TYPES, default='adult')
    is_paid = models.BooleanField(default=False)  # ДОБАВИТЬ ЭТУ СТРОКУ
    class Meta:
        unique_together = ('session', 'seat') 

    @staticmethod
    def can_user_buy_more(user, session_id, additional_tickets_count):
        MAX_TICKETS_PER_USER = 5
        already_bought = Ticket.objects.filter(user=user, session_id=session_id).count()
        return (already_bought + additional_tickets_count) <= MAX_TICKETS_PER_USER
