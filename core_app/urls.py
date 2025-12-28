from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns=[
path('',views.movie_list,name='movie_list'),
path('movie/<int:pk>/',views.movie_detail,name='movie_detail'),
path('login/',auth_views.LoginView.as_view(template_name='core_app/login.html'),name='login'),
path('logout/',auth_views.LogoutView.as_view(),name='logout'),
path('session/<int:session_id>/hall/',views.hall_view,name='hall'),
path('session/<int:session_id>/reserve/',views.reserve_ticket,name='reserve_ticket'),
path('session/<int:session_id>/checkout/',views.checkout_view,name='checkout_page'),
path('session/<int:session_id>/checkout/process/',views.process_payment,name='process_payment'),
path('signup/',views.signup,name='signup'),
path('session/<int:session_id>/checkout/process/', views.process_payment, name='process_payment'),
path('profile/', views.profile_view, name='profile'),
path('refund/<int:ticket_id>/', views.refund_ticket, name='refund_ticket'),
]
