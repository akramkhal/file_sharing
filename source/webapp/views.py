from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, TemplateView, DetailView, UpdateView, DeleteView

from webapp.forms import FileForm
from webapp.models import File


class IndexView(TemplateView):
    template_name = 'index.html'


class FileDetailView(DetailView):
    model = File
    template_name = 'file_detail.html'
    context_object_name = 'file'


class FileCreateView(CreateView):
    model = File
    form_class = FileForm
    template_name = 'file_create.html'

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('webapp:file_detail', kwargs={'pk': self.object.pk})


class FileUpdateView(UpdateView):
    model = File
    form_class = FileForm
    template_name = 'file_update.html'
    context_object_name = 'file'

    def get_success_url(self):
        return reverse('webapp:file_detail', kwargs={'pk': self.object.pk})


class FileDeleteView(DeleteView):
    model = File
    template_name = 'file_delete.html'
    context_object_name = 'file'
    success_url = reverse_lazy('webapp:index')

    def form_valid(self, form):
        self.object.file.delete(save=False)
        return super().form_valid(form)


class FileDownloadView(View):
    def get(self, request, *args, **kwargs):
        file = get_object_or_404(File, pk=kwargs['pk'])
        return FileResponse(file.file.open('rb'), as_attachment=True, filename=file.filename)
