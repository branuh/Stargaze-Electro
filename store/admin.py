
from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, Order, OrderItem, ContactMessage, ProductReview


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    fields = (
        'name',
        'category',
        'brand',
        'description',
        'price',
        'old_price',
        'image',
        'image_url',
        'stock',
        'is_available',
        'is_featured',
        'is_bestseller',
    )

    list_display = (
        'name',
        'category',
        'brand',
        'price',
        'old_price',
        'image_preview',
        'stock',
        'is_available',
        'is_featured',
        'is_bestseller',
    )

    list_filter = (
        'category',
        'brand',
        'is_available',
        'is_featured',
        'is_bestseller',
        'created_at',
    )

    search_fields = (
        'name',
        'brand',
        'description',
    )

    prepopulated_fields = {
        'slug': ('name',)
    }

    list_editable = (
        'price',
        'stock',
        'is_available',
        'is_featured',
        'is_bestseller',
    )

    ordering = ('-created_at',)

    @admin.display(description='Image Preview')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="60" height="60" style="object-fit: contain;" />',
                obj.image.url
            )
        return "No image"


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'full_name',
        'email',
        'phone',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'created_at',
    )

    search_fields = (
        'full_name',
        'email',
        'phone',
    )

    readonly_fields = ('created_at',)

    inlines = [OrderItemInline]

    ordering = ('-created_at',)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'email',
        'subject',
        'created_at',
    )

    search_fields = (
        'name',
        'email',
        'subject',
        'message',
    )

    list_filter = (
        'created_at',
    )

    readonly_fields = (
        'created_at',
    )

    ordering = ('-created_at',)

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):

    list_display = (
        'product',
        'customer_name',
        'rating',
        'is_approved',
        'created_at',
    )

    list_filter = (
        'rating',
        'is_approved',
        'created_at',
    )

    search_fields = (
        'product__name',
        'customer_name',
        'customer_email',
        'comment',
    )

    list_editable = (
        'is_approved',
    )

    readonly_fields = (
        'created_at',
    )

    ordering = ('-created_at',)