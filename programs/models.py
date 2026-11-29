from django.db import models



class Domain(models.Model):
    name = models.CharField(max_length=250, unique=True)

    def __str__(self):
        return self.name


class Program(models.Model):
    name = models.CharField(max_length=250, unique=True)
    slug = models.SlugField(max_length=220,unique=True)

    domain = models.ForeignKey(
        Domain, on_delete=models.PROTECT, related_name='programs'
        )

    def __str__(self):
        return self.name


class Language(models.Model):
    name = models.CharField(max_length=250, unique=True)

    def __str__(self):
        return self.name


class Formation(models.Model):

    class Level(models.TextChoices):
        DIPLOMA = "DIPLOMA", "Diploma"
        BACHELOR = "BACHELOR","Bachelor"
        MASTER = "MASTER", "Master"
        PHD = "PHD",  "PhD"

    level = models.CharField(
        max_length = 10,
        choices = Level.choices,
        default = Level.DIPLOMA
    )

    duration_years = models.IntegerField()
    annual_fee = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    reference_year =models.IntegerField()

    university = models.ForeignKey(
        "universities.University", on_delete=models.CASCADE, related_name='formations'
    )

    program = models.ForeignKey(
        Program, on_delete=models.PROTECT, related_name = 'formations'
    )

    language = models.ForeignKey(
        Language,on_delete=models.PROTECT, related_name='formations'
        )

    class Meta:
        constraints =[
            models.UniqueConstraint(
                fields=['university', 'program','level'],
                name = 'unique_formation_per_university_program_level'
            )
        ]

    def __str__(self):
        return f"{self.university.name} - {self.program.name} ({self.get_level_display()})"



