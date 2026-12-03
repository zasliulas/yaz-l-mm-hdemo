from django.urls import path

from . import views

urlpatterns = [
    path("reserve/", views.reserve, name="reserve"),
    path("mine/", views.my_reservations, name="my_reservations"),
    path("<int:pk>/cancel/", views.cancel, name="cancel"),
    path("<int:pk>/checkin/", views.checkin, name="checkin"),
    path("dashboard/", views.dashboard, name="staff_dashboard"),
]
