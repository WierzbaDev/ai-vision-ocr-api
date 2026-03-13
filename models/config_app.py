from sqlalchemy import Column, String, Integer
from config.database import Base


class AppConfig(Base):
    __tablename__ = "app_config"

    key = Column(String, primary_key=True)
    value = Column(Integer, nullable=False)