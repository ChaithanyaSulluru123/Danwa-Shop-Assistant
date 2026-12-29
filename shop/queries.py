
from .models import Shop


# 1. Get all shops
def get_all_shops():
    return Shop.objects.all()


# 2. Filter shops by category
def get_shops_by_category(category):
    return Shop.objects.filter(type=category)


# 3. Get shops within a distance limit
def get_shops_by_distance(max_distance):
    return Shop.objects.filter(distance__lte=max_distance)


# 4. Get shops with rating above a given value
def get_shops_by_rating(min_rating):
    return Shop.objects.filter(rating__gte=min_rating)


# 5. Order shops by nearest distance
def get_shops_by_nearest():
    return Shop.objects.order_by('distance')


# 6. Order shops by highest rating
def get_shops_by_highest_rating():
    return Shop.objects.order_by('-rating')


# 7. Search shops by name (case-insensitive)
def search_shops_by_name(name):
    return Shop.objects.filter(name__icontains=name)
