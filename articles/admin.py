from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet

from .models import Article, Tag, Scope


class ScopeInlineFormset(BaseInlineFormSet):
    def clean(self):
        super().clean()
        
        main_count = 0
        for form in self.forms:
            if not form.is_valid() or form.cleaned_data.get('DELETE', False):
                continue
            if form.cleaned_data and form.cleaned_data.get('is_main'):
                main_count += 1
        
        if main_count == 0:
            raise ValidationError('У статьи должен быть хотя бы один основной тег')
        if main_count > 1:
            raise ValidationError('У статьи может быть только один основной тег')


class ScopeInline(admin.TabularInline):
    model = Scope
    formset = ScopeInlineFormset
    extra = 1
    autocomplete_fields = ['tag']


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'published_at', 'get_tags']
    list_filter = ['published_at']
    search_fields = ['title', 'text']
    inlines = [ScopeInline]
    
    def get_tags(self, obj):
        scopes = obj.scopes.select_related('tag').all()
        scopes = sorted(scopes, key=lambda x: (not x.is_main, x.tag.name))
        return ', '.join([scope.tag.name for scope in scopes])
    get_tags.short_description = 'Теги'


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']