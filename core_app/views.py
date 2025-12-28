from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import render,redirect

from .models import Movie, Session, Seat, Ticket


def movie_list(request):
    movies = Movie.objects.all()
    return render(request, 'core_app/movies.html', {'movies': movies})


def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    sessions = movie.sessions.all().order_by('time')
    return render(request, 'core_app/movie_detail.html', {
        'movie': movie,
        'sessions': sessions
    })

def signup(request):
    if request.method=='POST':
        form=UserCreationForm(request.POST)
        if form.is_valid():
            user=form.save()
            login(request,user)
            return redirect('movie_list')
    else:
        form=UserCreationForm()
    return render(request,'core_app/signup.html',{'form':form})
@login_required
def hall_view(request, session_id):
    session = get_object_or_404(Session, id=session_id)
    seats = Seat.objects.filter(hall__name=session.hall).order_by('row', 'number')
    taken = Ticket.objects.filter(session=session).values_list('seat_id', flat=True)

    seats_by_row = {}
    for seat in seats:
        seat.is_taken = seat.id in taken
        seats_by_row.setdefault(seat.row, []).append(seat)

    return render(request, 'core_app/hall.html', {
        'session': session,
        'seats_by_row': seats_by_row
    })


@login_required
def reserve_ticket(request, session_id):
    if request.method != 'POST':
        return redirect('hall', session_id=session_id)

    seat_ids = request.POST.getlist('seat_id')
    if not seat_ids:
        messages.error(request, 'Выберите места')
        return redirect('hall', session_id=session_id)

    try:
        with transaction.atomic():
            for seat_id in seat_ids:
                Ticket.objects.create(
                    user=request.user,
                    session_id=session_id,
                    seat_id=seat_id,
                    ticket_type=request.POST.get(f'ticket_type_{seat_id}', 'adult')
                )
        return redirect('checkout_page', session_id=session_id)
    except:
        messages.error(request, 'Ошибка бронирования')
        return redirect('hall', session_id=session_id)


@login_required
def checkout_view(request, session_id):
    session = get_object_or_404(Session, id=session_id)
    tickets = Ticket.objects.filter(user=request.user, session=session)

    total_price = 0
    for t in tickets:
        if t.ticket_type == 'adult':
            total_price += session.price_adult
        elif t.ticket_type == 'child':
            total_price += session.price_child or 0
        elif t.ticket_type == 'student':
            total_price += session.price_student or 0

    return render(request, 'core_app/payment_page.html', {
        'session': session,
        'user_email': request.user.email or 'email@example.com',
        'total_tickets': tickets.count(),
        'total_price': total_price
    })

@login_required
def process_payment(request, session_id):
    if request.method == 'POST':
        tickets = Ticket.objects.filter(user=request.user, session_id=session_id)
        if tickets.exists():
            tickets.update(is_paid=True)
            return JsonResponse({'status': 'success'})
        return JsonResponse({'status': 'error', 'message': 'Билеты не найдены'})
    return JsonResponse({'status': 'error', 'message': 'Метод не разрешен'})

@login_required
def profile_view(request):
    # Фильтруем билеты только текущего пользователя
    tickets = Ticket.objects.filter(user=request.user, is_paid=True)
    return render(request, 'core_app/profile.html', {'tickets': tickets})

from .models import Ticket

@login_required
def refund_ticket(request, ticket_id):
    # Находим билет, который принадлежит именно текущему пользователю
    ticket = get_object_or_404(Ticket, id=ticket_id, user=request.user)
    
    if request.method == 'POST':
        ticket.delete()
    
    return redirect('profile')

