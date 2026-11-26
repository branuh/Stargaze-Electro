from .models import Product


class Cart:

    def __init__(self, request):
        self.session = request.session

        cart = self.session.get('cart')

        if cart is None:
            cart = self.session['cart'] = {}

        self.cart = cart

    def add(self, product, quantity=1, override_quantity=False):

        product_id = str(product.id)

        if product_id not in self.cart:
            self.cart[product_id] = {
                'quantity': 0,
            }

        if override_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity

        self.save()

    def remove(self, product):

        product_id = str(product.id)

        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):

        product_ids = self.cart.keys()

        products = Product.objects.filter(
            id__in=product_ids,
            is_available=True
        )

        for product in products:
            product.quantity = self.cart[str(product.id)]['quantity']

            product.total_price = (
                    product.price * product.quantity
            )

            yield product

    def __len__(self):

        return sum(
            item['quantity']
            for item in self.cart.values()
        )

    def clear(self):

        self.session['cart'] = {}
        self.save()