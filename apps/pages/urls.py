from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("starter/", views.starter, name="starter"),
    path("external-charts/", views.external_charts_view, name="external_charts"),
]
