from django.urls import path

from extraction import views

urlpatterns = [
    path("api/sante", views.sante),
    path("api/extraire", views.extraire),
]
