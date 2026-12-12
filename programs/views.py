from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.views.generic import DetailView, ListView

from .models import Domain, Formation, Program

LEVEL_ORDER = {value: i for i, value in enumerate(Formation.Level.values)}


class ProgramListView(LoginRequiredMixin, ListView):
    model = Program
    template_name = "programs/program_list.html"
    context_object_name = "programs"
    paginate_by = 12

    def get_queryset(self):
        params = self.request.GET
        qs = (
            Program.objects.select_related("domain")
            .prefetch_related("formations")
            .annotate(
                university_count=Count(
                    "formations__university",
                    filter=Q(formations__university__is_active=True),
                    distinct=True,
                )
            )
        )
        q = params.get("q", "").strip()
        if q:
            qs = qs.filter(name__icontains=q)
        domain = params.get("domain", "")
        if domain.isdigit():
            qs = qs.filter(domain_id=domain)
        level = params.get("level", "")
        if level in Formation.Level.values:
            qs = qs.filter(formations__level=level)
        return qs.order_by("name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page = context["page_obj"]

        for program in context["programs"]:
            codes = sorted({f.level for f in program.formations.all()}, key=LEVEL_ORDER.get)
            program.level_labels = [Formation.Level(c).label for c in codes]

        params = self.request.GET.copy()
        params.pop("page", None)
        selected = {k: self.request.GET.get(k, "") for k in ("q", "domain", "level")}

        context.update(
            {
                "total": page.paginator.count,
                "page_range": list(
                    page.paginator.get_elided_page_range(
                        page.number, on_each_side=1, on_ends=1
                    )
                ),
                "querystring": params.urlencode(),
                "selected": selected,
                "selected_domain": (
                    Domain.objects.filter(pk=selected["domain"]).first()
                    if selected["domain"].isdigit()
                    else None
                ),
                "domains": Domain.objects.annotate(program_count=Count("programs")).order_by("name"),
                "levels": Formation.Level.choices,
            }
        )
        return context


class ProgramDetailView(LoginRequiredMixin, DetailView):
    model = Program
    template_name = "programs/program_detail.html"
    context_object_name = "program"

    def get_queryset(self):
        return Program.objects.select_related("domain")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        formations = (
            self.object.formations.filter(university__is_active=True)
            .select_related("university__city__country", "language")
            .order_by("university__name", "level")
        )
        level = self.request.GET.get("level", "")
        if level in Formation.Level.values:
            formations = formations.filter(level=level)
        formations = list(formations)
        context.update(
            {
                "formations": formations,
                "university_count": len({f.university_id for f in formations}),
                "selected_level": level,
                "levels": Formation.Level.choices,
            }
        )
        return context