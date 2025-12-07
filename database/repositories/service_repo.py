from sqlalchemy.orm import Session, subqueryload, joinedload
from sqlalchemy import or_
from ..models import Service, ServiceCategory, ServiceGift, GiftItem
from ..core import BaseRepository
from utils.logger import setup_logger

logger = setup_logger("service_repo")


class ServiceRepository(BaseRepository[Service]):
    def __init__(self, db: Session):
        super().__init__(db, Service)
        # We also manage ServiceCategory, but BaseRepository is typed to T.
        # We can add helper methods for Category.

    # --- Category Management ---
    
    def add_category(
        self,
        name,
        has_female,
        female_price,
        show_tab,
        wedding_info,
        requires_event_date=False,
        show_in_wedding_card=False,
        show_in_video_card=False,
    ):
        try:
            cat = ServiceCategory(
                name=name,
                has_female_photographer=has_female,
                female_photographer_price=female_price,
                show_in_bookings_tab=show_tab,
                requires_wedding_info=wedding_info,
                requires_event_date=requires_event_date,
                show_in_wedding_card=show_in_wedding_card,
                show_in_video_card=show_in_video_card,
            )
            self.db.add(cat)
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"Error adding category: {e}")
            self.db.rollback()
            return False

    def update_category(
        self,
        cid,
        name,
        has_female,
        female_price,
        show_tab,
        wedding_info,
        requires_event_date=False,
        show_in_wedding_card=False,
        show_in_video_card=False,
    ):
        try:
            cat = (
                self.db.query(ServiceCategory).filter(ServiceCategory.id == cid).first()
            )
            if cat:
                cat.name = name
                cat.has_female_photographer = has_female
                cat.female_photographer_price = female_price
                cat.show_in_bookings_tab = show_tab
                cat.requires_wedding_info = wedding_info
                cat.requires_event_date = requires_event_date
                cat.show_in_wedding_card = show_in_wedding_card
                cat.show_in_video_card = show_in_video_card
                self.db.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Error updating category {cid}: {e}")
            self.db.rollback()
            return False

    def delete_category(self, cid):
        try:
            # Check if has services
            count = self.db.query(Service).filter(Service.category_id == cid).count()
            if count > 0:
                return False, "لا يمكن حذف فئة تحتوي على خدمات"

            self.db.query(ServiceCategory).filter(ServiceCategory.id == cid).delete()
            self.db.commit()
            return True, "تم الحذف"
        except Exception as e:
            logger.error(f"Error deleting category {cid}: {e}")
            self.db.rollback()
            return False, str(e)

    def get_all_categories(self):
        return self.db.query(ServiceCategory).all()

    # --- Service Management ---

    def get_services_by_category(self, category_id):
        # Use subqueryload for collections to ensure full loading without Cartesian product issues
        return (
            self.db.query(Service)
            .options(subqueryload(Service.gifts).joinedload(ServiceGift.gift_item))
            .filter(Service.category_id == category_id)
            .populate_existing()
            .all()
        )

    def get_all_services(self):
        return self.get_all()

    def get_service_details(self, service_id):
        """Fetch a single service with all gifts fully loaded."""
        return (
            self.db.query(Service)
            .options(
                subqueryload(Service.gifts)
                .joinedload(ServiceGift.gift_item)
                .joinedload(GiftItem.category)
            )
            .filter(Service.id == service_id)
            .populate_existing()
            .first()
        )

    def add_service(
        self,
        name,
        price,
        category_id,
        allow_instant=False,
        instant_price=0,
        allow_by_name=False,
        by_name_price=0,
        gift_ids=None,
    ):
        try:
            srv = Service(
                name=name,
                price=price,
                category_id=category_id,
                allow_instant_delivery=allow_instant,
                instant_delivery_price=instant_price,
                allow_by_name=allow_by_name,
                by_name_price=by_name_price,
            )
            self.db.add(srv)
            self.db.flush()  # Get ID

            if gift_ids:
                for gid in gift_ids:
                    link = ServiceGift(service_id=srv.id, gift_item_id=gid)
                    self.db.add(link)

            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"Error adding service: {e}")
            self.db.rollback()
            return False

    def delete_service(self, sid):
        return self.delete(sid)

    def get_dashboard_service_names(self):
        """
        Efficiently fetches service names for dashboard cards (Wedding/Video).
        Returns: (wedding_names_set, video_names_set)
        """
        wedding_names = set()
        video_names = set()

        # Fetch services that belong to flagged categories
        results = (
            self.db.query(Service.name, ServiceCategory)
            .join(ServiceCategory, Service.category_id == ServiceCategory.id)
            .filter(
                or_(
                    ServiceCategory.show_in_wedding_card == True,
                    ServiceCategory.show_in_video_card == True,
                )
            )
            .all()
        )

        for s_name, cat in results:
            if cat.show_in_wedding_card:
                wedding_names.add(s_name)
            if cat.show_in_video_card:
                video_names.add(s_name)

        return wedding_names, video_names
