from django.urls import path

from .views import ProgramDetailView, ProgramListView

urlpatterns = [
    path("", ProgramListView.as_view(), name="program_list"),
    path("<slug:slug>/", ProgramDetailView.as_view(), name="program_detail"),
]