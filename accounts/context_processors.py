def favorites(request):
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {}
    items = list(
        user.favorites.filter(university__is_active=True)
        .select_related("university__city__country")
        .order_by("-created_at")
    )
    return {"nav_favorites": items, "nav_favorites_count": len(items)}