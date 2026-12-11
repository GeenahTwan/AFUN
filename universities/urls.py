from django.urls import path

from .views import UniversityDetailView, UniversityListView

urlpatterns = [
    path("", UniversityListView.as_view(), name="university_list"),
    path("<slug:slug>/", UniversityDetailView.as_view(), name="university_detail"),
]