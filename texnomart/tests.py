from decimal import Decimal

from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Category, Comment, Order, Product


class ShopTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user('ali')
        self.other = User.objects.create_user('vali')
        self.admin = User.objects.create_user('admin', is_staff=True)
        category = Category.objects.create(name='Telefon')
        self.phone = Product.objects.create(
            category=category, name='Phone', description='d', price=Decimal('100.50'), quantity=2)
        self.case = Product.objects.create(
            category=category, name='Case', description='d', price=Decimal('10'), quantity=1)


class OrderTests(ShopTestCase):
    url = '/api/orders/'

    def order(self, *products, **extra):
        return self.client.post(self.url, {'products': [p.id for p in products], **extra}, format='json')

    def test_order_takes_stock_and_counts_total(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(self.order(self.phone, self.case).status_code, 201)
        order = Order.objects.get()
        self.assertEqual((order.user, order.total_price), (self.user, Decimal('110.50')))
        self.phone.refresh_from_db()
        self.case.refresh_from_db()
        self.assertEqual((self.phone.quantity, self.case.quantity), (1, 0))

    def test_client_cannot_set_price_or_status(self):
        self.client.force_authenticate(self.user)
        self.order(self.phone, total_price='1.00', status='paid')
        order = Order.objects.get()
        self.assertEqual((order.total_price, order.status), (Decimal('100.50'), 'new'))

    def test_sold_out_product_changes_nothing(self):
        Product.objects.filter(id=self.case.id).update(quantity=0)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.order(self.phone, self.case).status_code, 400)
        self.assertEqual(Order.objects.count(), 0)
        self.phone.refresh_from_db()
        self.assertEqual(self.phone.quantity, 2)

    def test_same_product_twice_counts_once(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(self.order(self.phone, self.phone).status_code, 201)
        self.assertEqual(Order.objects.get().total_price, Decimal('100.50'))

    def test_anonymous_cannot_order(self):
        self.assertEqual(self.order(self.phone).status_code, 401)

    def test_order_is_private_and_cannot_be_edited(self):
        self.client.force_authenticate(self.user)
        url = f"{self.url}{self.order(self.phone).data['id']}/"
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.patch(url, {'products': [self.case.id]}, format='json').status_code, 405)
        self.assertEqual(self.client.delete(url).status_code, 405)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)


class CommentTests(ShopTestCase):
    def setUp(self):
        super().setUp()
        self.comment = Comment.objects.create(user=self.user, product=self.phone, text='yaxshi')
        self.url = f'/api/comments/{self.comment.id}/'

    def test_other_user_cannot_edit_or_delete(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.patch(self.url, {'text': 'x'}, format='json').status_code, 403)
        self.assertEqual(self.client.delete(self.url).status_code, 403)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.text, 'yaxshi')

    def test_owner_can_edit(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.patch(self.url, {'text': 'yangi'}, format='json').status_code, 200)

    def test_admin_can_delete(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.delete(self.url).status_code, 204)

    def test_everyone_can_read_and_users_can_create(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.client.force_authenticate(self.other)
        response = self.client.post('/api/comments/', {'product': self.phone.id, 'text': 'ok'}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Comment.objects.get(id=response.data['id']).user, self.other)
