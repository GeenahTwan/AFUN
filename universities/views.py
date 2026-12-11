from decimal import Decimal, InvalidOperation

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import F, Max, Min, Q
from django.views.generic import DetailView, ListView

from programs.models import Formation, Language, Program

from .models import Country, University


class UniversityListView(LoginRequiredMixin, ListView):
    model = University
    template_name = "universities/university_list.html"
    context_object_name = "universities"
    paginate_by = 9

    def get_queryset(self):
        params = self.request.GET
        qs = (
            University.objects.filter(is_active=True)
            .select_related("city__country")
            .prefetch_related("formations__program__domain")
        )

        q = params.get("q", "").strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(acronym__icontains=q))

        country = params.get("country", "")
        if country.isdigit():
            qs = qs.filter(city__country_id=country)

        univ_type = params.get("type", "")
        if univ_type in University.UnivType.values:
            qs = qs.filter(univ_type=univ_type)

        # All formation filters go in ONE filter() call, so they apply
        # to the same formation (same program, level, language and fee).
        formation = {}
        program = params.get("program", "")
        if program.isdigit():
            formation["formations__program_id"] = program
        level = params.get("level", "")
        if level in Formation.Level.values:
            formation["formations__level"] = level
        language = params.get("language", "")
        if language.isdigit():
            formation["formations__language_id"] = language
        max_fee = params.get("max_fee", "").strip()
        if max_fee:
            try:
                formation["formations__annual_fee__lte"] = Decimal(max_fee)
            except InvalidOperation:
                pass
        if formation:
            qs = qs.filter(**formation)

        qs = qs.annotate(
            fee_min=Min("formations__annual_fee"),
            fee_max=Max("formations__annual_fee"),
        )

        if params.get("sort") == "fee":
            return qs.order_by(F("fee_min").asc(nulls_last=True), "name")
        return qs.order_by("name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page = context["page_obj"]

        for university in context["universities"]:
            university.domain_tags = sorted(
                {f.program.domain.name for f in university.formations.all()}
            )[:3]

        params = self.request.GET.copy()
        params.pop("page", None)

        keys = ("q", "country", "program", "level", "language", "type", "max_fee", "sort")
        context.update(
            {
                "total": page.paginator.count,
                "page_range": list(
                    page.paginator.get_elided_page_range(
                        page.number, on_each_side=1, on_ends=1
                    )
                ),
                "querystring": params.urlencode(),
                "selected": {k: self.request.GET.get(k, "") for k in keys},
                "countries": Country.objects.order_by("name"),
                "programs": Program.objects.order_by("name"),
                "languages": Language.objects.order_by("name"),
                "levels": Formation.Level.choices,
                "types": University.UnivType.choices,
            }
        )
        context["favorite_ids"] = set(
            self.request.user.favorites.values_list("university_id", flat=True)
)
        return context
    


class UniversityDetailView(LoginRequiredMixin, DetailView):
    model = University
    template_name = "universities/university_detail.html"
    context_object_name = "university"

    def get_queryset(self):
        return (
            University.objects.filter(is_active=True)
            .select_related("city__country")
            .prefetch_related("photos", "installations")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["formations"] = (
            self.object.formations.select_related("program", "language")
            .order_by("program__name", "level")
        )
        context["is_favorite"] = self.request.user.favorites.filter(
            university=self.object
        ).exists()
        return context