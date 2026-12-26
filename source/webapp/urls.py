from django.urls import path

from webapp.views import IndexView, FileCreateView

app_name = 'webapp'

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('files/add/', FileCreateView.as_view(), name='file_create'),
]
