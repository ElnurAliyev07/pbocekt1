from django.contrib import admin

from .models import Contact, Info, Email, Phone
from .forms import ContactForm


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'email', 'mobile_number')
    list_filter = ('created', )
    date_hierarchy = 'created'
    list_per_page = 20
    search_fields = ('name', 'surname', 'email', 'message')
    form = ContactForm

    def get_full_name(self, obj):
        return f'{obj.name} {obj.surname}'
    get_full_name.short_description = 'Ad, Soyad'
    
    
from django.contrib import admin
from .models import Info, Email, Phone


class EmailInline(admin.TabularInline):
    model = Email
    extra = 1  # Yeni email eklemek için boş alan
    fields = ('email',)
    can_delete = True


class PhoneInline(admin.TabularInline):
    model = Phone
    extra = 1  # Yeni telefon eklemek için boş alan
    fields = ('phone',)
    can_delete = True


@admin.register(Info)
class InfoAdmin(admin.ModelAdmin):
    list_display = ('location', 'location_iframe_link', 'created', 'updated')
    search_fields = ('location',)
    list_filter = ('created', 'updated')
    inlines = [EmailInline, PhoneInline]

