import os
import sys

from datetime import datetime
from pathlib import Path
from random import choice
from django.utils.text import slugify

from PIL import Image, ImageDraw
from django.core.files.base import ContentFile
from django.utils.text import slugify
import io



import django
from django.conf import settings

DJANGO_BASE_DIR = Path(__file__).parent.parent
NUMBER_OF_OBJECTS = 10

sys.path.append(str(DJANGO_BASE_DIR))
os.environ['DJANGO_SETTINGS_MODULE'] = 'project.settings'
settings.USE_TZ = False

django.setup()
from django.contrib.auth.models import User


def generate_fake_image(text):
    # Cria uma imagem 400x200 com fundo azul
    img = Image.new('RGB', (400, 200), color=(0, 0, 255))
    d = ImageDraw.Draw(img)

    # Escreve o texto no centro
    d.text((10, 80), text, fill=(0, 0, 0))

    # Salva em memória
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')

    # Retorna um arquivo pronto para o ImageField
    return ContentFile(buffer.getvalue(), f"{slugify(text)}.png")


if __name__ == '__main__':
    import faker

    from blog.models import Category, Tag, Page, Post 

    
    Tag.objects.all().delete()
    Page.objects.all().delete()
    Post.objects.all().delete()
    Category.objects.all().delete()

    fake = faker.Faker('pt_BR')
    categories = ['Amigos', 'Família', 'Conhecidos']

    
    django_categories = [Category(name=name) for name in categories]

    for category in django_categories:
        category.save()

    image_file = generate_fake_image("Imagem de teste para o post")


    django_posts = []

    for _ in range(NUMBER_OF_OBJECTS):
        title = fake.text(max_nb_chars=100)
        title = title.replace('.', '')
        slug = slugify(title)[:30]
        excerpt = fake.text(max_nb_chars=50)
        content = fake.text(max_nb_chars=2000)

        created_at: datetime = fake.date_time_this_year()
        
        updated_at: datetime = fake.date_time_this_year()
        
        category = choice(django_categories)

        django_posts.append(
            Post(
                title=title,
                slug=slug,
                excerpt=excerpt,
                content=content,                    
                created_at=created_at,
                cover=image_file,
                created_by = User.objects.order_by('?').first(),
                updated_at=updated_at,
                updated_by = User.objects.order_by('?').first(),
                category=category,
                is_published=True
            )
        )

    if len(django_posts) > 0:
        Post.objects.bulk_create(django_posts)


    django_tags = []

    for _ in range(NUMBER_OF_OBJECTS):
        name = fake.text(max_nb_chars=100)
        name = name.replace('.', '')
        slug = slugify(name)[:30]
       
        django_tags.append(
            Tag(
                name=name,
                slug=slug,
                
            )
        )

    if len(django_tags) > 0:
        Tag.objects.bulk_create(django_tags)


    django_pages = []

    for _ in range(NUMBER_OF_OBJECTS):
        title = fake.text(max_nb_chars=100)
        title = title.replace('.', '')
        slug = slugify(title)[:30]
        content = fake.text(max_nb_chars=200)
        category = choice(django_categories)

        django_pages.append(
            Page(
                title=title,
                slug=slug,
                content=content,                    
                is_published=True,
            )
        )

    if len(django_pages) > 0:
        Page.objects.bulk_create(django_pages)
