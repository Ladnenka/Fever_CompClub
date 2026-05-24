# from sqlalchemy import (
#     Column, Integer, Text, Numeric, ForeignKey, TIMESTAMP, TIME, UniqueConstraint
# )
# from sqlalchemy.orm import relationship
# from app.database import Base


# class Client(Base):
#     __tablename__ = "client"
#     id_client   = Column(Integer, primary_key=True)
#     age         = Column(Integer)
#     phone       = Column(Text)
#     full_name   = Column(Text)
#     visit_count = Column(Integer, default=0)

#     sessions = relationship("Session", back_populates="client")
#     orders   = relationship("Order",   back_populates="client")


# class Staff(Base):
#     __tablename__ = "staff"
#     id_staff    = Column(Integer, primary_key=True)
#     address     = Column(Text)
#     phone       = Column(Text)
#     category    = Column(Text)
#     full_name   = Column(Text)
#     shift_start = Column(TIME)
#     shift_end   = Column(TIME)


# class Tariff(Base):
#     __tablename__ = "tariff"
#     id_tariff = Column(Integer, primary_key=True)
#     price     = Column(Numeric(10, 2))
#     name      = Column(Text)

#     halls    = relationship("Hall",    back_populates="tariff")
#     sessions = relationship("Session", back_populates="tariff")


# class Hall(Base):
#     __tablename__ = "hall"
#     id_hall        = Column(Integer, primary_key=True)
#     category       = Column(Text)
#     computer_count = Column(Integer)
#     id_tariff      = Column(Integer, ForeignKey("tariff.id_tariff", ondelete="SET NULL"))

#     tariff    = relationship("Tariff",   back_populates="halls")
#     computers = relationship("Computer", back_populates="hall")


# class Computer(Base):
#     __tablename__ = "computer"
#     id_computer  = Column(Integer, primary_key=True)
#     status       = Column(Text)
#     network_name = Column(Text)
#     id_hall      = Column(Integer, ForeignKey("hall.id_hall", ondelete="CASCADE"))

#     hall     = relationship("Hall",    back_populates="computers")
#     sessions = relationship("Session", back_populates="computer")


# class Session(Base):
#     __tablename__ = "session"
#     id_session  = Column(Integer, primary_key=True)
#     status      = Column(Text)
#     start_time  = Column(TIMESTAMP)
#     end_time    = Column(TIMESTAMP)
#     id_client   = Column(Integer, ForeignKey("client.id_client",   ondelete="CASCADE"))
#     id_computer = Column(Integer, ForeignKey("computer.id_computer", ondelete="SET NULL"))
#     id_tariff   = Column(Integer, ForeignKey("tariff.id_tariff",   ondelete="SET NULL"))

#     client      = relationship("Client",      back_populates="sessions")
#     computer    = relationship("Computer",    back_populates="sessions")
#     tariff      = relationship("Tariff",      back_populates="sessions")
#     transaction = relationship("Transaction", back_populates="session", uselist=False)


# class Transaction(Base):
#     __tablename__ = "transaction"
#     id_transaction = Column(Integer, primary_key=True)
#     sender_bank    = Column(Text)
#     amount         = Column(Numeric(10, 2))
#     payment_method = Column(Text)
#     id_session     = Column(Integer, ForeignKey("session.id_session", ondelete="CASCADE"), unique=True)

#     session = relationship("Session", back_populates="transaction")


# class Product(Base):
#     __tablename__ = "product"
#     id_product = Column(Integer, primary_key=True)
#     category   = Column(Text)
#     name       = Column(Text)
#     price      = Column(Numeric(10, 2))

#     order_items = relationship("OrderItem", back_populates="product")


# class Order(Base):
#     __tablename__ = "orders"
#     id_order      = Column(Integer, primary_key=True)
#     order_time    = Column(TIMESTAMP)
#     total_price   = Column(Numeric(10, 2))
#     product_count = Column(Integer)
#     id_client     = Column(Integer, ForeignKey("client.id_client", ondelete="CASCADE"))

#     client = relationship("Client", back_populates="orders")
#     items  = relationship("OrderItem", back_populates="order")


# class OrderItem(Base):
#     __tablename__ = "order_items"
#     id_order   = Column(Integer, ForeignKey("orders.id_order",   ondelete="CASCADE"), primary_key=True)
#     id_product = Column(Integer, ForeignKey("product.id_product", ondelete="CASCADE"), primary_key=True)

#     order   = relationship("Order",   back_populates="items")
#     product = relationship("Product", back_populates="order_items")