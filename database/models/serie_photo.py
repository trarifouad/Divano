from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    func,
)
from sqlalchemy.orm import relationship

from .base import Base


# ──────────────────────────────────────────────
#  SERIES PHOTO  (photos multiples par série)
# ──────────────────────────────────────────────
class SeriesPhoto(Base):
    """Photo associée à une série de costumes

    Supporte plusieurs photos par série avec :
        - is_primary : une seule photo principale
        - display_order : ordre d'affichage dans la galerie
    """

    __tablename__ = "series_photos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False, index=True)
    file_path = Column(String(500), nullable=False)
    is_primary = Column(Boolean, default=False, nullable=False)
    display_order = Column(Integer, default=0, nullable=False)
    uploaded_at = Column(DateTime, server_default=func.now())

    # ── Relations ──
    series = relationship("Series", back_populates="photos")

    # ── Methods ──
    def validate_file_format(self) -> bool:
        """Vérifie que le format du fichier est supporté."""
        supported = {"jpg", "jpeg", "png", "webp", "gif"}
        ext = self.file_path.rsplit(".", 1)[-1].lower() if "." in self.file_path else ""
        return ext in supported

    def __repr__(self) -> str:
        primary = " [PRIMARY]" if self.is_primary else ""
        return (
            f"<SeriesPhoto(id={self.id}, series={self.series_id}, "
            f"order={self.display_order}{primary})>"
        )
