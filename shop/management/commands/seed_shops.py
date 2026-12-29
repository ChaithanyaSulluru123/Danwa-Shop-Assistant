
from django.core.management.base import BaseCommand
from shop.models import Shop
from datetime import time


class Command(BaseCommand):

    help = 'Insert 20 sample shop records'

    def handle(self, *args, **kwargs):

        shops = [
            {
                'name': 'Sweet Dreams',
                'type': 'cake_hub',
                'distance': 5,
                'opening_time': time(8, 0),
                'closing_time': time(22, 0),
                'rating': 4.5,
            },
            {
                'name': 'Cake World',
                'type': 'cake_hub',
                'distance': 8,
                'opening_time': time(9, 0),
                'closing_time': time(21, 0),
                'rating': 4.2,
            },
            {
                'name': 'Royal Cakes',
                'type': 'cake_hub',
                'distance': 12,
                'opening_time': time(8, 30),
                'closing_time': time(22, 30),
                'rating': 4.7,
            },
            {
                'name': 'Oven Fresh',
                'type': 'cake_hub',
                'distance': 18,
                'opening_time': time(9, 0),
                'closing_time': time(21, 30),
                'rating': 4.3,
            },
            {
                'name': 'Food Palace',
                'type': 'food_hub',
                'distance': 6,
                'opening_time': time(10, 0),
                'closing_time': time(23, 0),
                'rating': 4.4,
            },
            {
                'name': 'Spice Garden',
                'type': 'food_hub',
                'distance': 10,
                'opening_time': time(11, 0),
                'closing_time': time(22, 0),
                'rating': 4.6,
            },
            {
                'name': 'Hungry Hub',
                'type': 'food_hub',
                'distance': 15,
                'opening_time': time(9, 0),
                'closing_time': time(23, 30),
                'rating': 4.1,
            },
            {
                'name': 'Tasty Corner',
                'type': 'food_hub',
                'distance': 20,
                'opening_time': time(10, 30),
                'closing_time': time(22, 30),
                'rating': 4.3,
            },
            {
                'name': 'Style Studio',
                'type': 'salon',
                'distance': 7,
                'opening_time': time(9, 0),
                'closing_time': time(20, 0),
                'rating': 4.5,
            },
            {
                'name': 'Royal Salon',
                'type': 'salon',
                'distance': 13,
                'opening_time': time(10, 0),
                'closing_time': time(21, 0),
                'rating': 4.2,
            },
            {
                'name': 'Green Leaf Salon',
                'type': 'salon',
                'distance': 22,
                'opening_time': time(9, 30),
                'closing_time': time(20, 30),
                'rating': 4.7,
            },
            {
                'name': 'Trendy Looks',
                'type': 'salon',
                'distance': 30,
                'opening_time': time(10, 0),
                'closing_time': time(21, 30),
                'rating': 4.4,
            },
            {
                'name': 'Fresh Mart',
                'type': 'grocery',
                'distance': 5,
                'opening_time': time(7, 0),
                'closing_time': time(22, 0),
                'rating': 4.3,
            },
            {
                'name': 'Daily Needs',
                'type': 'grocery',
                'distance': 11,
                'opening_time': time(6, 30),
                'closing_time': time(22, 30),
                'rating': 4.6,
            },
            {
                'name': 'Smart Grocery',
                'type': 'grocery',
                'distance': 25,
                'opening_time': time(8, 0),
                'closing_time': time(21, 0),
                'rating': 4.1,
            },
            {
                'name': 'City Supermarket',
                'type': 'grocery',
                'distance': 40,
                'opening_time': time(9, 0),
                'closing_time': time(22, 0),
                'rating': 4.5,
            },
            {
                'name': 'Chennai Bites',
                'type': 'restaurant',
                'distance': 9,
                'opening_time': time(11, 0),
                'closing_time': time(23, 0),
                'rating': 4.6,
            },
            {
                'name': 'Royal Restaurant',
                'type': 'restaurant',
                'distance': 17,
                'opening_time': time(10, 0),
                'closing_time': time(23, 30),
                'rating': 4.3,
            },
            {
                'name': 'Bread Basket',
                'type': 'bakery',
                'distance': 35,
                'opening_time': time(6, 0),
                'closing_time': time(21, 0),
                'rating': 4.7,
            },
            {
                'name': 'Golden Bakery',
                'type': 'bakery',
                'distance': 50,
                'opening_time': time(7, 0),
                'closing_time': time(22, 0),
                'rating': 4.4,
            },
        ]

        for shop_data in shops:
            Shop.objects.update_or_create(
                name=shop_data['name'],
                defaults=shop_data
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully inserted/updated {len(shops)} shops.'
            )
        )
