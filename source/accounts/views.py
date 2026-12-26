from django.contrib.auth import get_user_model, login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import CreateView, ListView, UpdateView

from accounts.forms import RegisterForm, UserChangeForm, ProfileForm
from accounts.models import Profile
from webapp.models import Access


class RegisterView(CreateView):
    model = get_user_model()
    form_class = RegisterForm
    template_name = 'user_create.html'

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect('webapp:index')


class UserDetailView(ListView):
    template_name = 'user_detail.html'
    context_object_name = 'files'
    paginate_by = 10

    def dispatch(self, request, *args, **kwargs):
        self.user_obj = get_object_or_404(get_user_model(), pk=kwargs['pk'])
        Profile.objects.get_or_create(user=self.user_obj)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        files = self.user_obj.files.order_by('-created_at', '-pk')
        if self.request.user != self.user_obj:
            files = files.filter(access=Access.PUBLIC)
        return files

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_obj'] = self.user_obj
        return context


class UserChangeView(LoginRequiredMixin, UpdateView):
    model = get_user_model()
    form_class = UserChangeForm
    template_name = 'user_change.html'
    context_object_name = 'user_obj'

    def get_object(self, queryset=None):
        return self.request.user

    def get_profile_form(self):
        profile, created = Profile.objects.get_or_create(user=self.request.user)
        if self.request.method == 'POST':
            return ProfileForm(self.request.POST, self.request.FILES, instance=profile)
        return ProfileForm(instance=profile)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault('profile_form', self.get_profile_form())
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        profile_form = self.get_profile_form()
        if form.is_valid() and profile_form.is_valid():
            form.save()
            profile_form.save()
            return redirect(self.get_success_url())
        return self.render_to_response(self.get_context_data(form=form, profile_form=profile_form))

    def get_success_url(self):
        return reverse('accounts:profile', kwargs={'pk': self.request.user.pk})
