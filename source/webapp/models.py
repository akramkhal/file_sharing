from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.storage import FileSystemStorage
from django.db import models


def get_private_storage():
    return FileSystemStorage(location=settings.PRIVATE_FILES_ROOT)


class File(models.Model):
    file = models.FileField(upload_to='files', storage=get_private_storage, verbose_name='Файл')
    caption = models.CharField(max_length=200, verbose_name='Подпись')
    author = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='files', verbose_name='Автор')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    downloads = models.PositiveIntegerField(default=0, verbose_name='Скачиваний')

    def __str__(self):
        return f'{self.pk}. {self.caption}'

    @property
    def filename(self):
        return self.file.name.split('/')[-1]

    class Meta:
        verbose_name = 'Файл'
        verbose_name_plural = 'Файлы'
