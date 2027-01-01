from django.urls import path

from .views import CatalogueView, HomeView

app_name = 'core'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('catalogue/', CatalogueView.as_view(), name='catalogue'),
]