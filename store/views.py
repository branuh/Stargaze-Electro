from django.core.paginator import Paginator
from django.db.models import Q, F, Avg, Count
from django.db import transaction
from .forms import CheckoutForm, ContactForm, ProductReviewForm, CustomerSignUpForm
from .models import Category, Product, OrderItem, Order
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .cart import Cart
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required




def home(request):

    categories = Category.objects.all()

    featured_products = Product.objects.filter(
        is_available=True,
        is_featured=True
    )

    bestseller_products = Product.objects.filter(
        is_available=True,
        is_bestseller=True
    )

    new_products = Product.objects.filter(
        is_available=True
    ).order_by('-created_at')[:8]

    # Select a product for the homepage promotional banner.
    banner_product = featured_products.first()

    context = {
        'categories': categories,
        'featured_products': featured_products,
        'bestseller_products': bestseller_products,
        'new_products': new_products,
        'banner_product': banner_product,
        'cart_count': len(Cart(request)),
    }

    return render(request, 'index.html', context)

def product_detail(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_available=True
    )

    reviews = product.reviews.filter(
        is_approved=True
    ).order_by('-created_at')

    rating_data = reviews.aggregate(
        average_rating=Avg('rating'),
        total_reviews=Count('id')
    )

    context = {
        'product': product,
        'reviews': reviews,
        'review_form': ProductReviewForm(),
        'average_rating': rating_data['average_rating'],
        'total_reviews': rating_data['total_reviews'],
    }

    return render(request, 'single.html', context)

def category_products(request, slug):

    category = get_object_or_404(
        Category,
        slug=slug
    )

    products = Product.objects.filter(
        category=category,
        is_available=True
    )
    brand = request.GET.get('brand', '')

    if brand:
        products = products.filter(brand__iexact=brand)

    sort_by = request.GET.get('sort', 'newest')

    if sort_by == 'price_low':
        products = products.order_by('price')

    elif sort_by == 'price_high':
        products = products.order_by('-price')

    elif sort_by == 'name':
        products = products.order_by('name')

    else:
        products = products.order_by('-created_at')

    paginator = Paginator(products, 12)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    brands = Product.objects.filter(
        category=category,
        is_available=True
    ).exclude(
        brand=''
    ).values_list(
        'brand',
        flat=True
    ).distinct().order_by('brand')

    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            min_price = ''

    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            max_price = ''

    context = {
        'category': category,
        'products': page_obj,
        'page_obj': page_obj,
        'sort_by': sort_by,
        'brands': brands,
        'selected_brand': brand,
        'min_price': min_price,
        'max_price': max_price,
    }

    return render(request, 'shop.html', context)

def shop(request):

    products = Product.objects.filter(
        is_available=True
    ).order_by('-created_at')

    search_query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    sort_by = request.GET.get('sort', '')

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(brand__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    if category_slug:
        products = products.filter(
            category__slug=category_slug
        )
    if sort_by == 'price_low':
        products = products.order_by('price')

    elif sort_by == 'price_high':
        products = products.order_by('-price')

    elif sort_by == 'name':
        products = products.order_by('name')

    categories = Category.objects.all()

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    total_products = paginator.count

    context = {
        'products': page_obj,
        'page_obj': page_obj,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_slug,
        'sort_by': sort_by,
        'total_products': total_products,
    }

    return render(request, 'shop.html', context)

def bestseller(request):

    products = Product.objects.filter(
        is_available=True,
        is_bestseller=True
    ).order_by('-created_at')

    context = {
        'products': products,
    }

    return render(request, 'bestseller.html', context)

def new_arrivals(request):

    products = Product.objects.filter(
        is_available=True
    ).order_by('-created_at')[:12]

    context = {
        'products': products,
    }

    return render(request, 'new_arrivals.html', context)

def offers(request):

    products = Product.objects.filter(
        is_available=True,
        old_price__gt=F('price')
    ).order_by('-created_at')

    context = {
        'products': products,
    }

    return render(request, 'offers.html', context)

def cart_detail(request):

    cart = Cart(request)
    cart_items = list(cart)

    total = sum(
        item.total_price for item in cart_items
    )

    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total': total,
        'cart_count': len(cart),
    }

    return render(request, 'cart.html', context)


@require_POST
def cart_add(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True
    )

    cart = Cart(request)

    product_id = str(product.id)

    current_quantity = cart.cart.get(
        product_id, {}
    ).get('quantity', 0)

    if current_quantity < product.stock:
        cart.add(product)

    return redirect('cart_detail')


@require_POST
def cart_remove(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    cart = Cart(request)
    cart.remove(product)

    return redirect('cart_detail')


@require_POST
def cart_update(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True
    )

    cart = Cart(request)

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        return redirect('cart_detail')

    if 1 <= quantity <= product.stock:
        cart.add(
            product,
            quantity=quantity,
            override_quantity=True
        )
    elif quantity == 0:
        cart.remove(product)

    return redirect('cart_detail')



@login_required(login_url='login')
def checkout(request):

    cart = Cart(request)
    cart_items = list(cart)

    if not cart_items:
        return redirect('cart_detail')

    total = sum(
        item.total_price for item in cart_items
    )

    form = CheckoutForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        with transaction.atomic():

            product_ids = [item.id for item in cart_items]

            products = Product.objects.select_for_update().filter(
                id__in=product_ids
            )

            product_map = {
                product.id: product for product in products
            }

            # Validate stock before creating the order.
            for item in cart_items:

                product = product_map.get(item.id)

                if (
                    product is None
                    or not product.is_available
                    or item.quantity > product.stock
                ):
                    form.add_error(
                        None,
                        f'{item.name} is unavailable or has insufficient stock.'
                    )
                    break

            # Create the order only if all products are valid.
            if not form.errors:

                order = form.save(commit=False)
                order.user = request.user
                order.save()

                for item in cart_items:

                    product = product_map[item.id]

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        price=product.price,
                        quantity=item.quantity,
                    )

                    product.stock -= item.quantity
                    product.save(update_fields=['stock'])

                cart.clear()

                return redirect(
                    'order_success',
                    order_id=order.id
                )

    context = {
        'form': form,
        'cart_items': cart_items,
        'total': total,
    }

    return render(request, 'checkout.html', context)



def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    context = {
        'order': order,
        'order_items': order.items.all(),
    }

    return render(
        request,
        'success.html',
        context
    )

def product_search(request):

    query = request.GET.get('q', '')

    products = Product.objects.filter(
        is_available=True
    )

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(brand__icontains=query) |
            Q(description__icontains=query)
        )

        brand = request.GET.get('brand', '')

        if brand:
            products = products.filter(brand__iexact=brand)

        min_price = request.GET.get('min_price')
        max_price = request.GET.get('max_price')

        if min_price:
            try:
                products = products.filter(price__gte=float(min_price))
            except ValueError:
                min_price = ''

        if max_price:
            try:
                products = products.filter(price__lte=float(max_price))
            except ValueError:
                max_price = ''

    sort_by = request.GET.get('sort', 'newest')

    if sort_by == 'price_low':
        products = products.order_by('price')

    elif sort_by == 'price_high':
        products = products.order_by('-price')

    elif sort_by == 'name':
        products = products.order_by('name')

    else:
        products = products.order_by('-created_at')

    paginator = Paginator(products, 12)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    brands = Product.objects.filter(
        is_available=True
    ).exclude(
        brand=''
    ).values_list(
        'brand',
        flat=True
    ).distinct().order_by('brand')

    context = {
        'products': page_obj,
        'page_obj': page_obj,
        'query': query,
        'sort_by': sort_by,
        'brand': brand,
        'min_price': min_price,
        'max_price': max_price,
        'brands': brands,
    }

    return render(request, 'search.html', context)

def contact(request):

    form = ContactForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        form.save()

        messages.success(
            request,
            'Your message has been sent successfully. Thank you for contacting us!'
        )

        return redirect('contact')

    context = {
        'form': form,
    }

    return render(request, 'contact.html', context)


@ require_POST
def submit_review(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True
    )

    form = ProductReviewForm(request.POST)

    if form.is_valid():

        review = form.save(commit=False)

        review.product = product
        review.save()

        messages.success(
            request,
            'Thank you! Your review has been submitted for approval.'
        )

    else:
        messages.error(
            request,
            'Please check your review details and try again.'
        )

    return redirect(
        'product_detail',
        slug=product.slug
    )

def signup(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CustomerSignUpForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                'Your Stargaze Electro account has been created successfully!'
            )

            return redirect('home')

    else:
        form = CustomerSignUpForm()

    return render(request, 'signup.html', {'form': form})


def customer_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                f'Welcome back, {user.username}!'
            )

            next_url = request.POST.get('next') or request.GET.get('next')

            if next_url:
                return redirect(next_url)

            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(
        request,
        'login.html',
        {
            'form': form,
            'next': request.GET.get('next', '')
        }
    )


@require_POST
def customer_logout(request):
    logout(request)

    messages.success(
        request,
        'You have successfully logged out.'
    )

    return redirect('home')