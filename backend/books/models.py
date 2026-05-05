from django.db import models

class Genre(models.Model):
    name = models.CharField(max_length=250, unique=True)
    slug = models.SlugField(max_length=250, unique=True)

    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=250, verbose_name="Titre")
    author = models.CharField(max_length=250, verbose_name="Auteur")
    description = models.TextField(verbose_name="Description")
    stock = models.PositiveIntegerField(default=0, verbose_name="Stock")
    genre = models.ForeignKey(Genre, on_delete=models.SET_NULL, null=True, related_name='books')
    image = models.ImageField(null=True, upload_to='books/')

    def __str__(self):
        return self.title
# Create your models here.
