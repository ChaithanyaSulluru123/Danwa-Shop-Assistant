
from django.contrib import admin
from .models import Shop


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'type',
        'distance',
        'opening_time',
        'closing_time',
        'rating',
    )

    list_filter = (
        'type',
        'rating',
    )

    search_fields = (
        'name',
    )

    ordering = (
        'distance',
    )
