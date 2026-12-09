from django.db import models


class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=3, unique=True)
    currency = models.CharField(max_length=50)
    image = models.ImageField(upload_to='country_images/', null=True, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Countries"



class City(models.Model):
    name = models.CharField(max_length= 100)
    country = models.ForeignKey(
        Country,on_delete= models.PROTECT, related_name= "cities"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["name", "country"],
                name="unique_city_per_country",
            )
        ]
        verbose_name_plural = "Cities"

    def __str__(self):
        return self.name


class Installation(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class University(models.Model):

    class UnivType(models.TextChoices):
        PUBLIC = "PUBLIC", "Public"
        PRIVATE = "PRIVATE", "Private"

    univ_type = models.CharField(
        max_length=10,
        choices=UnivType.choices,
        default=UnivType.PUBLIC,
    )

    name = models.CharField(max_length=200)
    acronym = models.CharField(max_length=20, blank=True)
    description = models.TextField()
    address = models.CharField(max_length= 250)
    web_site = models.URLField(max_length=300)
    slug = models.SlugField(max_length=220, unique=True)
    cover_image = models.ImageField(upload_to='university_cover/', null=True, blank=True)
    founded_year = models.IntegerField()
    accreditation = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    city=models.ForeignKey(
        City,on_delete=models.PROTECT, related_name="universities"
    )
    installations = models.ManyToManyField(
        Installation, blank=True, related_name="universities"
    )

    class Meta:
        constraints =[
            models.UniqueConstraint(
                fields = ['name', 'city'],
                name = 'unique_university_per_city'
            )
        ]
        verbose_name_plural = "Universities"

    def __str__(self):
        return self.name


    


class Photo(models.Model):
    image = models.ImageField(max_length=300, upload_to='photo/')
    caption = models.CharField(max_length=150, blank=True)
    university = models.ForeignKey(
        University, on_delete= models.CASCADE, related_name='photos'
    )
    def __str__(self):
        return f"{self.university.name} - {self.caption or 'photo'}"

