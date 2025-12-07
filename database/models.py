from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Date,
    Text,
    Numeric,
    Boolean,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from .database import Base
import datetime


class ServiceCategory(Base):
    __tablename__ = "service_categories"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    name: Mapped[str] = mapped_column(unique=True)
    has_female_photographer: Mapped[bool] = mapped_column(default=False)
    female_photographer_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    show_in_bookings_tab: Mapped[bool] = mapped_column(default=False)
    requires_wedding_info: Mapped[bool] = mapped_column(default=False)
    requires_event_date: Mapped[bool] = mapped_column(default=False)

    # New Fields for Featured Cards
    show_in_wedding_card: Mapped[bool] = mapped_column(default=False)
    show_in_video_card: Mapped[bool] = mapped_column(default=False)

    services: Mapped[list["Service"]] = relationship("Service", back_populates="category_rel")


class OrderPayment(Base):
    __tablename__ = "order_payments"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    amount: Mapped[float] = mapped_column(Numeric(10, 2))
    date: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(String, nullable=True)  # Username

    order: Mapped["Order"] = relationship("Order", back_populates="payments")


class Service(Base):
    __tablename__ = "services"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    name: Mapped[str] = mapped_column()
    price: Mapped[float] = mapped_column(Numeric(10, 2))
    category: Mapped[str] = mapped_column()  # Deprecated, kept for migration
    category_id: Mapped[int] = mapped_column(ForeignKey("service_categories.id"), nullable=True)

    # New Options
    allow_instant_delivery: Mapped[bool] = mapped_column(default=False)
    instant_delivery_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    allow_by_name: Mapped[bool] = mapped_column(default=False)
    by_name_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0)

    category_rel: Mapped["ServiceCategory"] = relationship("ServiceCategory", back_populates="services")
    gifts: Mapped[list["ServiceGift"]] = relationship(
        "ServiceGift", back_populates="service", cascade="all, delete-orphan"
    )


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    client_name: Mapped[str] = mapped_column(String)
    phone: Mapped[str] = mapped_column(String)
    order_date: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now, index=True)

    # New Fields
    event_date: Mapped[datetime.date] = mapped_column(Date, nullable=True, index=True)
    event_time: Mapped[str] = mapped_column(String, nullable=True)
    delivery_date: Mapped[datetime.date] = mapped_column(Date, nullable=True)
    extra_data: Mapped[str] = mapped_column(Text, nullable=True)  # JSON for Groom, Bride, Address, etc.

    total_price: Mapped[float] = mapped_column(Numeric(10, 2))
    paid_amount: Mapped[float] = mapped_column(Numeric(10, 2))
    remaining_amount: Mapped[float] = mapped_column(Numeric(10, 2))
    status: Mapped[str] = mapped_column(String, default="pending", index=True)

    items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem", back_populates="order", cascade="all, delete-orphan"
    )
    payments: Mapped[list["OrderPayment"]] = relationship(
        "OrderPayment", back_populates="order", cascade="all, delete-orphan"
    )


class OrderItem(Base):
    __tablename__ = "order_items"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    service_name: Mapped[str] = mapped_column(String)
    price: Mapped[float] = mapped_column(Numeric(10, 2))
    qty: Mapped[int] = mapped_column(Integer)
    notes: Mapped[str] = mapped_column(Text)

    # New Fields
    with_female_photographer: Mapped[bool] = mapped_column(Boolean, default=False)
    female_photographer_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0)

    # New Options Snapshots
    is_instant: Mapped[bool] = mapped_column(Boolean, default=False)
    instant_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    is_by_name: Mapped[bool] = mapped_column(Boolean, default=False)
    by_name_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0)

    order: Mapped["Order"] = relationship("Order", back_populates="items")
    gifts: Mapped[list["OrderItemGift"]] = relationship(
        "OrderItemGift", back_populates="order_item", cascade="all, delete-orphan"
    )


class SystemUser(Base):
    __tablename__ = "system_users"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    username: Mapped[str] = mapped_column(unique=True, index=True)
    password: Mapped[str] = mapped_column()
    permissions: Mapped[str] = mapped_column(default="all")
    profile_picture: Mapped[str] = mapped_column(nullable=True)


class Employee(Base):
    __tablename__ = "employees"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    name: Mapped[str] = mapped_column()
    daily_rate: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    current_balance: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    weekly_day_off: Mapped[str] = mapped_column(default="Friday")

    attendance_records: Mapped[list["Attendance"]] = relationship(
        "Attendance", back_populates="employee", cascade="all, delete-orphan"
    )
    payments: Mapped[list["SalaryPayment"]] = relationship(
        "SalaryPayment", back_populates="employee", cascade="all, delete-orphan"
    )


class Attendance(Base):
    __tablename__ = "attendance"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    emp_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    date: Mapped[datetime.date] = mapped_column(Date)
    time: Mapped[str] = mapped_column()
    status: Mapped[str] = mapped_column()

    employee: Mapped["Employee"] = relationship("Employee", back_populates="attendance_records")


class SalaryPayment(Base):
    __tablename__ = "salary_payments"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    emp_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    amount: Mapped[float] = mapped_column(Numeric(10, 2))
    date: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now)
    notes: Mapped[str] = mapped_column(Text)

    employee: Mapped["Employee"] = relationship("Employee", back_populates="payments")


class Expense(Base):
    __tablename__ = "expenses"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    category: Mapped[str] = mapped_column(String)
    amount: Mapped[float] = mapped_column(Numeric(10, 2))
    description: Mapped[str] = mapped_column(Text)
    date: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.now)


class Shortcut(Base):
    __tablename__ = "shortcuts"
    action = Column(String, primary_key=True)
    key_bind = Column(String)


class ActivityLog(Base):
    __tablename__ = "activity_log"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_name = Column(String)
    action_type = Column(String)
    details = Column(Text)
    timestamp = Column(DateTime, default=datetime.datetime.now)


class AppConfig(Base):
    __tablename__ = "app_config"
    key: Mapped[str] = mapped_column(primary_key=True, index=True)
    value: Mapped[str] = mapped_column()


# --- New Models for Gift System ---


class GiftCategory(Base):
    __tablename__ = "gift_categories"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    name: Mapped[str] = mapped_column(unique=True)

    items: Mapped[list["GiftItem"]] = relationship("GiftItem", back_populates="category")


class GiftItem(Base):
    __tablename__ = "gift_items"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("gift_categories.id"))
    name: Mapped[str] = mapped_column()

    category: Mapped["GiftCategory"] = relationship("GiftCategory", back_populates="items")
    service_links: Mapped[list["ServiceGift"]] = relationship(
        "ServiceGift", back_populates="gift_item", cascade="all, delete-orphan"
    )


class ServiceGift(Base):
    __tablename__ = "service_gifts"
    service_id: Mapped[int] = mapped_column(ForeignKey("services.id"), primary_key=True)
    gift_item_id: Mapped[int] = mapped_column(ForeignKey("gift_items.id"), primary_key=True)
    default_qty: Mapped[int] = mapped_column(default=1)

    service: Mapped["Service"] = relationship("Service", back_populates="gifts")
    gift_item: Mapped["GiftItem"] = relationship("GiftItem", back_populates="service_links")


class OrderItemGift(Base):
    __tablename__ = "order_item_gifts"
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    order_item_id: Mapped[int] = mapped_column(ForeignKey("order_items.id"))
    gift_item_id: Mapped[int] = mapped_column(ForeignKey("gift_items.id"))
    is_delivered: Mapped[bool] = mapped_column(Boolean, default=False)
    delivered_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=True)

    order_item: Mapped["OrderItem"] = relationship("OrderItem", back_populates="gifts")
    gift_item: Mapped["GiftItem"] = relationship("GiftItem")
