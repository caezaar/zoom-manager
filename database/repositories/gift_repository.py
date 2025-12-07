from sqlalchemy.orm import Session
from ..models import GiftCategory, GiftItem
from ..core import BaseRepository


class GiftRepository(BaseRepository[GiftItem]):
    """
    Manages GiftItems and GiftCategories.
    Inherits BaseRepository for GiftItem operations (add/delete/get).
    """
    def __init__(self, db: Session):
        super().__init__(db, GiftItem)

    # --- Category Management ---
    
    def add_category(self, name):
        try:
            cat = GiftCategory(name=name)
            self.db.add(cat)
            self.db.commit()
            self.db.refresh(cat)
            return cat
        except Exception as e:
            self.db.rollback()
            print(f"Error adding gift category: {e}")
            return None

    def get_all_categories(self):
        return self.db.query(GiftCategory).all()
        
    def delete_category(self, cat_id):
        try:
            cat = self.db.query(GiftCategory).filter(GiftCategory.id == cat_id).first()
            if cat:
                self.db.delete(cat)
                self.db.commit()
                return True
            return False
        except Exception as e:
            self.db.rollback()
            print(f"Error deleting gift category: {e}")
            return False

    # --- Item Management (Overriding or extending Base) ---

    def add_gift_item(self, category_id, name):
        try:
            item = GiftItem(category_id=category_id, name=name)
            self.add(item)
            return item
        except Exception as e:
            print(f"Error adding gift item: {e}")
            return None

    def get_items_by_category(self, category_id):
        return self.db.query(GiftItem).filter(GiftItem.category_id == category_id).all()

    def get_all_items(self):
        return self.get_all()

    def delete_gift_item(self, item_id):
        return self.delete(item_id)
