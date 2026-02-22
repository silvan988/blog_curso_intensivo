from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils.text import slugify
from faker import Faker
from random import choice
from datetime import datetime
import random
from django.core.files.base import ContentFile
import requests
from io import BytesIO
from PIL import Image
from django.core.files import File

from blog.models import Category, Tag, Page, Post

class Command(BaseCommand):
    help = "Popula o banco com dados falsos"

    def handle(self, *args, **kwargs):
        fake = Faker('pt_BR')
        categories = ['Amigos', 'Família', 'Conhecidos', 'Trabalho', 'Escola', 'Faculdade', 'Esportes', 'Música', 'Viagens', 'Tecnologia']

        # Limpa dados antigos
        Tag.objects.all().delete()
        Page.objects.all().delete()
        Post.objects.all().delete()
        Category.objects.all().delete()

        # Cria categorias
        django_categories = [Category(name=name) for name in categories]
        Category.objects.bulk_create(django_categories)

        

        # Cria posts
        
        django_posts = []
        target_posts = 30
        created_count = 0

        while created_count < target_posts:
            title = fake.text(max_nb_chars=50).replace('.', '')
            slug = slugify(title)[:30]
            excerpt = fake.text(max_nb_chars=50)
            content = fake.text(max_nb_chars=5000)
            created_at = fake.date_time_this_year()
            updated_at = fake.date_time_this_year()
            category = choice(django_categories)           
            created_by= User.objects.order_by('?').first()  # Seleciona um usuário aleatório   
            updated_by = User.objects.order_by('?').first()  # Seleciona um usuário aleatório   

            cover = f'https://picsum.photos/id/{random.randint(1, 1000)}/600/600'
            image_file = None
            
            try:
                response = requests.get(cover, stream=True)
                response.raise_for_status()

                image_content_original = BytesIO(response.content)

                # --- LÓGICA DE REDIMENSIONAMENTO NO POPULATE_DB ---
                img = Image.open(image_content_original)
                max_width = 800
                max_height = 800
                quality = 80

                original_width, original_height = img.size
                if original_width > max_width or original_height > max_height:
                    ratio = min(max_width / original_width, max_height / original_height)
                    new_width = int(original_width * ratio)
                    new_height = int(original_height * ratio)
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS) # Ou Image.ANTIALIAS

                output = BytesIO()
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                img.save(output, format='JPEG', quality=quality)
                output.seek(0)
                # --- FIM DA LÓGICA DE REDIMENSIONAMENTO ---

                image_file = File(output, name=f'{title}.jpg')
                self.stdout.write(self.style.SUCCESS(f'Baixou e redimensionou imagem para {title}.'))

            except requests.exceptions.RequestException as e:
                self.stdout.write(self.style.WARNING(f'Não foi possível baixar imagem para {title}: {e}'))
                continue
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'Erro ao redimensionar imagem para {title}: {e}'))
                continue
            
            
            post = Post(
                title=title,
                slug=slug,
                excerpt=excerpt,
                content=content,
                created_at=created_at,
                created_by=created_by,
                updated_at=updated_at,
                updated_by=updated_by,
                category=category,
                is_published=True,
                cover= image_file,
            )           
            
            django_posts.append(post)
            created_count += 1  # incrementa apenas quando o post é válido

        Post.objects.bulk_create(django_posts)        

        # Cria tags
        django_tags = []
        for _ in range(10):
            name = fake.text(max_nb_chars=50).replace('.', '')
            slug = slugify(name)[:30]
            django_tags.append(Tag(name=name, slug=slug))
        Tag.objects.bulk_create(django_tags)

        # Cria páginas
        django_pages = []
        for _ in range(10):
            title = fake.text(max_nb_chars=50).replace('.', '')
            slug = slugify(title)[:30]
            content = fake.text(max_nb_chars=400)
            django_pages.append(Page(
                title=title,
                slug=slug,
                content=content,
                is_published=True
            ))
        Page.objects.bulk_create(django_pages)

        self.stdout.write(self.style.SUCCESS("Seed concluído com sucesso!"))