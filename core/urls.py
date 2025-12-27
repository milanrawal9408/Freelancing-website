from django.urls import path
from . import views

urlpatterns = [
    path('home/',views.home, name='home'),
    path('login/',views.show_login, name='show_login'),
    path('signup/',views.show_signup, name='show_signup'),
    path('logout/',views.logout,name="logout"),
    path('client-home/', views.client_home,name="client_home"),
    path('freelancer-home/', views.freelancer_home,name="freelancer_home"),
    path('post-job/', views.post_job,name="post_job"),
    path('browse-jobs/', views.browse_jobs),
    path('apply-job/<int:job_id>/', views.apply_job,name="apply_job"),
]