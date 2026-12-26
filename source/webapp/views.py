from django.urls import reverse
from django.views.generic import CreateView, TemplateView

from webapp.forms import FileForm
from webapp.models import File


class IndexView(TemplateView):
    template_name = 'index.html'


class FileCreateView(CreateView):
    model = File
    form_class = FileForm
    template_name = 'file_create.html'

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('webapp:index')
