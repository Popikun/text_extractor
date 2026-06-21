from app.database import engine, Base
from app import models  # noqa

if __name__ == "__main__":
    print("Создание таблиц...")
    Base.metadata.create_all(bind=engine)
    print("Готово.")