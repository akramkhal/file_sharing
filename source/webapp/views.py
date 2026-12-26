from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db.models import F, Q
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView, DetailView, UpdateView, DeleteView

from webapp.forms import FileForm
from webapp.models import File, Access
from webapp.permissions import can_edit, can_delete, can_view


class FileListMixin:
    paginate_by = 10
    context_object_name = 'files'

    def get_search(self):
        return self.request.GET.get('q', '').strip()

    def get_order(self):
        if self.request.GET.get('order') == 'asc':
            return 'asc'
        return 'desc'

    def search_and_sort(self, queryset):
        search = self.get_search()
        if search:
            queryset = queryset.filter(Q(caption__icontains=search) | Q(file__icontains=search))
        if self.get_order() == 'asc':
            return queryset.order_by('created_at', 'pk')
        return queryset.order_by('-created_at', '-pk')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.get_search()
        context['order'] = self.get_order()
        return context


class IndexView(FileListMixin, ListView):
    model = File
    template_name = 'index.html'

    def get_queryset(self):
        return self.search_and_sort(File.objects.filter(access=Access.PUBLIC))


class AvailableFilesView(LoginRequiredMixin, FileListMixin, ListView):
    model = File
    template_name = 'file_available.html'

    def get_queryset(self):
        user = self.request.user
        if user.has_perm('webapp.view_file'):
            return self.search_and_sort(File.objects.all())
        queryset = File.objects.filter(
            Q(access=Access.PUBLIC) | Q(author=user) | Q(access=Access.PRIVATE, private_users=user)
        ).distinct()
        return self.search_and_sort(queryset)


class FileDetailView(DetailView):
    model = File
    template_name = 'file_detail.html'
    context_object_name = 'file'

    def get_object(self, queryset=None):
        file = super().get_object(queryset)
        if not can_view(self.request.user, file):
            raise PermissionDenied
        return file

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_edit'] = can_edit(self.request.user, self.object)
        context['can_delete'] = can_delete(self.request.user, self.object)
        return context


class FileCreateView(CreateView):
    model = File
    form_class = FileForm
    template_name = 'file_create.html'

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.is_authenticated:
            del form.fields['access']
        return form

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.author = self.request.user
        else:
            form.instance.access = Access.PUBLIC
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('webapp:file_detail', kwargs={'pk': self.object.pk})


class FileUpdateView(UserPassesTestMixin, UpdateView):
    model = File
    form_class = FileForm
    template_name = 'file_update.html'
    context_object_name = 'file'

    def test_func(self):
        return can_edit(self.request.user, self.get_object())

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if self.object.author is None:
            del form.fields['access']
        return form

    def get_success_url(self):
        return reverse('webapp:file_detail', kwargs={'pk': self.object.pk})


class FileDeleteView(UserPassesTestMixin, DeleteView):
    model = File
    template_name = 'file_delete.html'
    context_object_name = 'file'
    success_url = reverse_lazy('webapp:index')

    def test_func(self):
        return can_delete(self.request.user, self.get_object())

    def form_valid(self, form):
        self.object.file.delete(save=False)
        return super().form_valid(form)


class FileDownloadView(View):
    def get(self, request, *args, **kwargs):
        file = get_object_or_404(File, pk=kwargs['pk'])
        if not can_view(request.user, file):
            raise PermissionDenied
        File.objects.filter(pk=file.pk).update(downloads=F('downloads') + 1)
        return FileResponse(file.file.open('rb'), as_attachment=True, filename=file.filename)
