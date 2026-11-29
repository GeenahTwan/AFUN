from django.db import models

class Scholarship(models.Model):
    title = models.CharField(max_length=250)
    description = models.TextField()
    organism = models.CharField(max_length=200, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    level = models.CharField(max_length=100, blank=True)
    condition = models.TextField(blank=True)
    limit_date = models.DateField()
    link = models.URLField(max_length=300)
    slug = models.SlugField(max_length=220, unique=True)

    country = models.ForeignKey(
        "universities.Country", on_delete=models.PROTECT, related_name="scholarships"
    )

    def __str__(self):
        return self.title
    


