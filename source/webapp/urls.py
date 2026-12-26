from django.urls import path

from webapp.views import IndexView, AvailableFilesView, FileCreateView, FileDetailView, FileUpdateView, FileDeleteView, \
    FileDownloadView

app_name = 'webapp'

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('files/available/', AvailableFilesView.as_view(), name='file_available'),
    path('files/add/', FileCreateView.as_view(), name='file_create'),
    path('files/<int:pk>/', FileDetailView.as_view(), name='file_detail'),
    path('files/<int:pk>/update/', FileUpdateView.as_view(), name='file_update'),
    path('files/<int:pk>/delete/', FileDeleteView.as_view(), name='file_delete'),
    path('files/<int:pk>/download/', FileDownloadView.as_view(), name='file_download'),
]
