from django.urls import path

from webapp.views import IndexView, AvailableFilesView, FileCreateView, FileDetailView, FileUpdateView, \
    FileDeleteView, FileDownloadView, PrivateUserAddView, PrivateUserRemoveView, FileLinkView, FileLinkDownloadView

app_name = 'webapp'

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('files/available/', AvailableFilesView.as_view(), name='file_available'),
    path('files/add/', FileCreateView.as_view(), name='file_create'),
    path('files/<int:pk>/', FileDetailView.as_view(), name='file_detail'),
    path('files/<int:pk>/update/', FileUpdateView.as_view(), name='file_update'),
    path('files/<int:pk>/delete/', FileDeleteView.as_view(), name='file_delete'),
    path('files/<int:pk>/download/', FileDownloadView.as_view(), name='file_download'),
    path('files/link/<str:token>/', FileLinkView.as_view(), name='file_link'),
    path('files/link/<str:token>/download/', FileLinkDownloadView.as_view(), name='file_link_download'),
    path('files/<int:pk>/access/add/', PrivateUserAddView.as_view(), name='private_user_add'),
    path('files/<int:pk>/access/<int:user_pk>/remove/', PrivateUserRemoveView.as_view(),
         name='private_user_remove'),
]
