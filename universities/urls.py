
from django.urls import path

from .views import (
    CompareClearView,
    CompareToggleView,
    CompareView,
    UniversityDetailView,
    UniversityListView,
)

urlpatterns = [
    path("", UniversityListView.as_view(), name="university_list"),
    path("compare/", CompareView.as_view(), name="compare"),
    path("compare/toggle/<int:university_id>/", CompareToggleView.as_view(), name="compare_toggle"),
    path("compare/clear/", CompareClearView.as_view(), name="compare_clear"),
    path("<slug:slug>/", UniversityDetailView.as_view(), name="university_detail"),
]