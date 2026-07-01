import uuid
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, LargeBinary, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TaxRulesKB(Base):
    __tablename__ = "tax_rules_kb"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    section_reference: Mapped[str] = mapped_column(Text, nullable=False)
    source_document: Mapped[str] = mapped_column(Text, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    applicable_fy: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Calculation(Base):
    __tablename__ = "calculations"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), default=uuid.uuid4, index=True
    )
    input_ctc: Mapped[dict] = mapped_column(JSONB, nullable=False)
    old_regime_tax: Mapped[float | None]
    new_regime_tax: Mapped[float | None]
    recommended_regime: Mapped[str | None] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    explanations: Mapped[list["ExplanationQuery"]] = relationship(
        back_populates="calculation"
    )


class ExplanationQuery(Base):
    __tablename__ = "explanation_queries"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    calculation_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("calculations.id"), nullable=False
    )
    question: Mapped[str] = mapped_column(Text, nullable=False)
    answer: Mapped[str] = mapped_column(Text, nullable=False)
    cited_sections: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    calculation: Mapped[Calculation] = relationship(back_populates="explanations")
