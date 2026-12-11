from decimal import Decimal, InvalidOperation
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import F, Max, Min, Q
from django.views.generic import DetailView, ListView, TemplateView
from programs.models import Formation, Language, Program
from .models import Country, University
from django.db.models import Count, F, Max, Min, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views import View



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

MAX_COMPARE = 3


class CompareToggleView(LoginRequiredMixin, View):
    def post(self, request, university_id):
        university = get_object_or_404(University, pk=university_id, is_active=True)
        ids = list(request.session.get("compare_ids", []))
        if university.pk in ids:
            ids.remove(university.pk)
            selected = False
        elif len(ids) >= MAX_COMPARE:
            return JsonResponse({"error": "full", "ids": ids, "count": len(ids)}, status=409)
        else:
            ids.append(university.pk)
            selected = True
        request.session["compare_ids"] = ids
        return JsonResponse({"selected": selected, "ids": ids, "count": len(ids)})


class CompareClearView(LoginRequiredMixin, View):
    def post(self, request):
        request.session["compare_ids"] = []
        return JsonResponse({"ids": [], "count": 0})


class CompareView(LoginRequiredMixin, TemplateView):
    template_name = "universities/compare.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        ids = self.request.session.get("compare_ids", [])
        qs = (
            University.objects.filter(pk__in=ids, is_active=True)
            .select_related("city__country")
            .prefetch_related("installations", "formations__program", "formations__language")
            .annotate(
                fee_min=Min("formations__annual_fee"),
                fee_max=Max("formations__annual_fee"),
                programs_count=Count("formations__program", distinct=True),
            )
        )
        by_id = {u.pk: u for u in qs}
        universities = [by_id[i] for i in ids if i in by_id]

        program_id = self.request.GET.get("program", "")
        has_program = program_id.isdigit()
        for u in universities:
            formations = list(u.formations.all())
            u.language_names = sorted({f.language.name for f in formations})
            if has_program:
                u.program_formations = [
                    f for f in formations if str(f.program_id) == program_id
                ]

        context.update(
            {
                "universities": universities,
                "programs": Program.objects.filter(formations__university__in=universities)
                .distinct()
                .order_by("name"),
                "selected_program": program_id,
                "has_program": has_program,
                "max_compare": MAX_COMPARE,
            }
        )
        return context