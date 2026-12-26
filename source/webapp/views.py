import json

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db.models import F, Q
from django.contrib.auth import get_user_model
from django.http import FileResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView, DetailView, UpdateView, DeleteView

from webapp.forms import FileForm
from webapp.models import File, Access
from webapp.permissions import can_edit, can_delete, can_view, can_view_all, is_owner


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
        if can_view_all(user):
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
        context['private_users'] = self.object.private_users.order_by('username')
        if self.object.access == Access.LINK and is_owner(self.request.user, self.object):
            context['share_link'] = self.request.build_absolute_uri(
                reverse('webapp:file_link', kwargs={'token': self.object.token}))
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
        form.instance.make_token()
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

    def form_valid(self, form):
        form.instance.make_token()
        return super().form_valid(form)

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


def download(file):
    File.objects.filter(pk=file.pk).update(downloads=F('downloads') + 1)
    return FileResponse(file.file.open('rb'), as_attachment=True, filename=file.filename)


class FileDownloadView(View):
    def get(self, request, *args, **kwargs):
        file = get_object_or_404(File, pk=kwargs['pk'])
        if not can_view(request.user, file):
            raise PermissionDenied
        return download(file)


class FileLinkView(FileDetailView):
    def get_object(self, queryset=None):
        return get_object_or_404(File, token=self.kwargs['token'], access=Access.LINK)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['download_url'] = reverse('webapp:file_link_download', kwargs={'token': self.object.token})
        return context


class FileLinkDownloadView(View):
    def get(self, request, *args, **kwargs):
        file = get_object_or_404(File, token=kwargs['token'], access=Access.LINK)
        return download(file)


class PrivateAccessMixin:
    def dispatch(self, request, *args, **kwargs):
        self.file = get_object_or_404(File, pk=kwargs['pk'])
        if not can_edit(request.user, self.file):
            return JsonResponse({'error': 'Нет прав на изменение доступа'}, status=403)
        return super().dispatch(request, *args, **kwargs)


class PrivateUserAddView(PrivateAccessMixin, View):
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            data = {}
        username = str(data.get('username', '')).strip()
        if not username:
            return JsonResponse({'error': 'Введите имя пользователя'}, status=400)
        user = get_user_model().objects.filter(username=username).first()
        if user is None:
            return JsonResponse({'error': f'Пользователь «{username}» не найден'}, status=400)
        if user == self.file.author:
            return JsonResponse({'error': 'Автор и так имеет доступ к файлу'}, status=400)
        if self.file.private_users.filter(pk=user.pk).exists():
            return JsonResponse({'error': f'Пользователь «{username}» уже добавлен'}, status=400)
        self.file.private_users.add(user)
        return JsonResponse({
            'id': user.pk,
            'username': user.username,
            'profile_url': reverse('accounts:profile', kwargs={'pk': user.pk}),
            'remove_url': reverse('webapp:private_user_remove', kwargs={'pk': self.file.pk, 'user_pk': user.pk}),
        }, status=201)


class PrivateUserRemoveView(PrivateAccessMixin, View):
    def post(self, request, *args, **kwargs):
        user = get_object_or_404(self.file.private_users, pk=kwargs['user_pk'])
        self.file.private_users.remove(user)
        return JsonResponse({'id': user.pk})
