from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .forms import EmailLoginForm
from .views import SignUpView, ToggleFavoriteView, FavoritePanelView


urlpatterns = [
    path("signup/", SignUpView.as_view(), name="signup"),
    path(
        "login/",
        LoginView.as_view(
            template_name="accounts/login.html",
            authentication_form=EmailLoginForm,
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path(
            "favorites/toggle/<int:university_id>/",
            ToggleFavoriteView.as_view(),
            name="favorite_toggle",
        ),

    path("favorites/panel/", FavoritePanelView.as_view(), name="favorite_panel"),
]




    