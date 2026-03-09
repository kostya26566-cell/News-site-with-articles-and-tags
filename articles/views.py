from django.shortcuts import render
from .models import Article

def article_list(request):
    articles = Article.objects.prefetch_related('scopes__tag').all()
    return render(request, 'articles/list.html', {'articles': articles})