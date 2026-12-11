from django.contrib.auth import login
from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import SignUpForm


from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View

from universities.models import University

from .models import Favorite

class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = "accounts/signup.html"
    success_url = reverse_lazy("home")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response

    



class ToggleFavoriteView(LoginRequiredMixin, View):
    def post(self, request, university_id):
        university = get_object_or_404(University, pk=university_id, is_active=True)
        favorite, created = Favorite.objects.get_or_create(
            user=request.user, university=university
        )
        if not created:
            favorite.delete()
        return JsonResponse(
            {"saved": created, "count": request.user.favorites.filter(university__is_active=True).count()}
        )

class FavoritePanelView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, "accounts/_favorites_panel.html")