from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("start/<int:order_id>/", views.start, name="start"),
    path("callback/<int:order_id>/", views.callback, name="callback"),
    path("result/<int:order_id>/", views.result, name="result"),
]
