from django.views.generic import TemplateView

from programs.models import Program
from universities.models import Country, University
from django.contrib.auth.mixins import LoginRequiredMixin


class HomeView(TemplateView):
    template_name = "pages/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        active = University.objects.filter(is_active=True)

        context["universities_count"] = active.count()
        context["countries_count"] = Country.objects.count()
        context["programs_count"] = Program.objects.count()
        context["destinations"] = (
            Country.objects.filter(image__isnull=False)
            .exclude(image="")
            .order_by("name")[:6]
        )
        context["featured_universities"] = (
            active.select_related("city__country").order_by("name")[:6]
        )
        return context




class AboutView(LoginRequiredMixin, TemplateView):
    template_name = "pages/about.html"