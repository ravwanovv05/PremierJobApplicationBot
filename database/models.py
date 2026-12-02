from datetime import datetime
from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=True)
    username: Mapped[str] = mapped_column(String(50), nullable=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    applications: Mapped[list['Application']] = relationship(
        back_populates='user'
    )


class Vacancy(Base):
    __tablename__ = 'vacancies'

    id: Mapped[int] = mapped_column(primary_key=True)
    title_uz: Mapped[str] = mapped_column(String(150))
    title_ru: Mapped[str] = mapped_column(String(150))
    description_uz: Mapped[str] = mapped_column(Text)
    description_ru: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    applications: Mapped[list['Application']] = relationship(
        back_populates='vacancy'
    )


class Application(Base):
    __tablename__ = 'applications'

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    vacancy_id: Mapped[int] = mapped_column(ForeignKey('vacancies.id'))

    full_name: Mapped[str] = mapped_column(String(50), nullable=False)
    place_of_birt: Mapped[str] = mapped_column(String(150), nullable=False)
    date_of_birth: Mapped[str] = mapped_column(String(15), nullable=False)
    nationality: Mapped[str] = mapped_column(String(50), nullable=False)

    residential_address: Mapped[str] = mapped_column(String(150), nullable=False)
    registered_permanent_address: Mapped[str] = mapped_column(String(150), nullable=False)
    marital_status: Mapped[str] = mapped_column(String(150), nullable=False)
    attitude_toward_military_obligation: Mapped[str] = mapped_column(String(150), nullable=False)

    phone_number: Mapped[str] = mapped_column(String(13), nullable=False)
    email: Mapped[str] = mapped_column(String(50), nullable=True)

    identity_document_series_and_number: Mapped[str] = mapped_column(String(9), nullable=False)
    by_whom_and_given_date: Mapped[str] = mapped_column(String(150), nullable=False)
    