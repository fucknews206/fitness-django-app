import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fitlife_project.settings")
django.setup()

from health.models import FoodItem

def run():
    foods = [
        {"name": "Grilled Chicken Breast (150g)", "calories": 248, "protein": 46, "carbs": 0, "fat": 5, "img": "https://images.unsplash.com/photo-1604908176997-125f25cc6f3d?w=200&h=200&fit=crop"},
        {"name": "Salmon Filet (150g)", "calories": 312, "protein": 34, "carbs": 0, "fat": 19, "img": "https://images.unsplash.com/photo-1485921325833-c519f76c4927?w=200&h=200&fit=crop"},
        {"name": "Brown Rice (1 cup)", "calories": 216, "protein": 5, "carbs": 45, "fat": 2, "img": "https://images.unsplash.com/photo-1536304993881-ff6e9eefa2a6?w=200&h=200&fit=crop"},
        {"name": "Sweet Potato (1 medium)", "calories": 103, "protein": 2, "carbs": 24, "fat": 0, "img": "https://images.unsplash.com/photo-1596556408544-6c1b48b9f1d0?w=200&h=200&fit=crop"},
        {"name": "Avocado (1 medium)", "calories": 234, "protein": 3, "carbs": 12, "fat": 21, "img": "https://images.unsplash.com/photo-1523049673857-eb18f1d7b578?w=200&h=200&fit=crop"},
        {"name": "Eggs (2 large)", "calories": 143, "protein": 13, "carbs": 1, "fat": 10, "img": "https://images.unsplash.com/photo-1587486913049-53fd88e907d3?w=200&h=200&fit=crop"},
        {"name": "Apple (1 medium)", "calories": 95, "protein": 0, "carbs": 25, "fat": 0, "img": "https://images.unsplash.com/photo-1560806887-1e4cd0b6caa6?w=200&h=200&fit=crop"},
        {"name": "Banana (1 medium)", "calories": 105, "protein": 1, "carbs": 27, "fat": 0, "img": "https://images.unsplash.com/photo-1528825871115-3581a5387919?w=200&h=200&fit=crop"},
        {"name": "Greek Yogurt (1 cup)", "calories": 100, "protein": 17, "carbs": 6, "fat": 1, "img": "https://images.unsplash.com/photo-1488477181946-6428a0291777?w=200&h=200&fit=crop"},
        {"name": "Almonds (1 oz)", "calories": 164, "protein": 6, "carbs": 6, "fat": 14, "img": "https://images.unsplash.com/photo-1508061253366-f7da158b6d46?w=200&h=200&fit=crop"},
        {"name": "Oatmeal (1 cup cooked)", "calories": 158, "protein": 6, "carbs": 27, "fat": 3, "img": "https://images.unsplash.com/photo-1517673132405-a56a62b18caf?w=200&h=200&fit=crop"},
        {"name": "Protein Shake (1 scoop w/ water)", "calories": 120, "protein": 24, "carbs": 3, "fat": 1, "img": "https://images.unsplash.com/photo-1456128035251-ce048b20dce9?w=200&h=200&fit=crop"},
        {"name": "Broccoli (1 cup steamed)", "calories": 55, "protein": 4, "carbs": 11, "fat": 1, "img": "https://images.unsplash.com/photo-1459411621453-7b03977f4bfc?w=200&h=200&fit=crop"},
        {"name": "Peanut Butter (2 tbsp)", "calories": 188, "protein": 8, "carbs": 6, "fat": 16, "img": "https://images.unsplash.com/photo-1621939514649-280e2ee25f60?w=200&h=200&fit=crop"},
        {"name": "Quinoa (1 cup cooked)", "calories": 222, "protein": 8, "carbs": 39, "fat": 4, "img": "https://images.unsplash.com/photo-1586201375761-83865001e8ac?w=200&h=200&fit=crop"},
        {"name": "Tofu (100g)", "calories": 144, "protein": 16, "carbs": 3, "fat": 9, "img": "https://images.unsplash.com/photo-1560942547-fc55f9daebbf?w=200&h=200&fit=crop"},
        {"name": "Cottage Cheese (1 cup)", "calories": 222, "protein": 25, "carbs": 8, "fat": 10, "img": "https://images.unsplash.com/photo-1550580979-bf72e3a1f185?w=200&h=200&fit=crop"},
    ]

    for food in foods:
        FoodItem.objects.update_or_create(
            name=food["name"],
            defaults={
                "calories": food["calories"],
                "protein": food["protein"],
                "carbs": food["carbs"],
                "fat": food["fat"],
                "image_url": food["img"]
            }
        )
    print("Database seeded with foods!")

if __name__ == '__main__':
    run()
