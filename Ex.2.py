from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import date
import os

Base = declarative_base()


# Ваши модели остаются без изменений
class Publisher(Base):
    __tablename__ = 'publisher'
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    books = relationship("Book", back_populates="publisher")


class Book(Base):
    __tablename__ = 'book'
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    id_publisher = Column(Integer, ForeignKey('publisher.id'))
    publisher = relationship("Publisher", back_populates="books")
    stocks = relationship("Stock", back_populates="book")


class Shop(Base):
    __tablename__ = 'shop'
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    stocks = relationship("Stock", back_populates="shop")


class Stock(Base):
    __tablename__ = 'stock'
    id = Column(Integer, primary_key=True)
    id_book = Column(Integer, ForeignKey('book.id'))
    id_shop = Column(Integer, ForeignKey('shop.id'))
    count = Column(Integer)
    book = relationship("Book", back_populates="stocks")
    shop = relationship("Shop", back_populates="stocks")
    sales = relationship("Sale", back_populates="stock")


class Sale(Base):
    __tablename__ = 'sale'
    id = Column(Integer, primary_key=True)
    price = Column(Float)
    date_sale = Column(Date)
    id_stock = Column(Integer, ForeignKey('stock.id'))
    count = Column(Integer)
    stock = relationship("Stock", back_populates="sales")


def main():
    print("=== СИСТЕМА ПОИСКА ПРОДАЖ ===")

    # Создаем базу и добавляем данные
    engine = create_engine('sqlite:///bookstore.db')
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    # Добавляем тестовые данные (если их нет)
    if session.query(Publisher).count() == 0:
        p1 = Publisher(name="Пушкин")
        p2 = Publisher(name="Толстой")
        session.add_all([p1, p2])

        b1 = Book(title="Капитанская дочка", id_publisher=p1.id)
        b2 = Book(title="Евгений Онегин", id_publisher=p1.id)
        session.add_all([b1, b2])

        s1 = Shop(name="Буквоед")
        s2 = Shop(name="Лабиринт")
        session.add_all([s1, s2])

        st1 = Stock(id_book=b1.id, id_shop=s1.id, count=10)
        st2 = Stock(id_book=b2.id, id_shop=s2.id, count=5)
        session.add_all([st1, st2])

        sale1 = Sale(price=600, date_sale=date(2022, 11, 9), id_stock=st1.id, count=1)
        sale2 = Sale(price=500, date_sale=date(2022, 11, 8), id_stock=st2.id, count=1)
        session.add_all([sale1, sale2])

        session.commit()
        print("Тестовые данные добавлены")

    # ЗАПРАШИВАЕМ ВВОД
    publisher_input = input("\nВведите имя или ID издателя: ").strip()

    # Выполняем поиск
    try:
        publisher_id = int(publisher_input)
        condition = Publisher.id == publisher_id
    except ValueError:
        condition = Publisher.name.ilike(f"%{publisher_input}%")

    results = session.query(
        Book.title,
        Shop.name,
        Sale.price,
        Sale.date_sale
    ).join(Publisher).join(Stock).join(Shop).join(Sale).filter(condition).all()

    # Выводим результаты
    if results:
        print(f"\nНайдено {len(results)} продаж:")
        for title, shop, price, date_sale in results:
            print(f"{title} | {shop} | {price} | {date_sale.strftime('%d-%m-%Y')}")
    else:
        print("Продаж не найдено")

    session.close()


# ВАЖНО: этот блок должен быть в конце файла
if __name__ == "__main__":
    main()