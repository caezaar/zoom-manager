class GiftService:
    def __init__(self, gift_repo):
        self.gift_repo = gift_repo

    def create_category(self, name):
        if not name:
            return False, "اسم الفئة مطلوب"
        cat = self.gift_repo.add_category(name)
        if cat:
            return True, cat
        return False, "فشل إنشاء الفئة (ربما الاسم مكرر)"

    def create_item(self, category_id, name):
        if not name:
            return False, "اسم الهدية مطلوب"
        if not category_id:
            return False, "الفئة مطلوبة"
        item = self.gift_repo.add_gift_item(category_id, name)
        if item:
            return True, item
        return False, "فشل إنشاء الهدية"

    def get_all_gifts_grouped(self):
        """
        Returns a structure suitable for UI:
        {
            "Category Name": [Item1, Item2, ...],
            ...
        }
        """
        categories = self.gift_repo.get_all_categories()
        result = {}
        for cat in categories:
            result[cat.name] = cat.items
        return result

    def get_all_categories(self):
        return self.gift_repo.get_all_categories()

    def delete_item(self, item_id):
        return self.gift_repo.delete_gift_item(item_id)

    def delete_category(self, cat_id):
        return self.gift_repo.delete_category(cat_id)
