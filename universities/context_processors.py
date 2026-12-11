def compare(request):
    ids = request.session.get("compare_ids", []) if hasattr(request, "session") else []
    return {"compare_ids": ids, "compare_count": len(ids)}