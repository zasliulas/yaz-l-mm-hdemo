from django.urls import path

from . import views

urlpatterns = [
    path("", views.room_list, name="room_list"),
    path("<int:pk>/", views.room_detail, name="room_detail"),
    path("manage/", views.manage_list, name="room_manage"),
    path("manage/new/", views.manage_form, name="room_create"),
    path("manage/<int:pk>/edit/", views.manage_form, name="room_edit"),
    path("manage/<int:pk>/delete/", views.manage_delete, name="room_delete"),
]
