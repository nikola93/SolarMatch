from django.contrib import admin

from .models import Item

# admin.site.register(Item)


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ["=id", "name"]
    search_help_text = "Search by name, or ID"
