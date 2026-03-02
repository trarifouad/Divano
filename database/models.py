"""
SQLAlchemy Models — Toutes les définitions de tables
====================================================
Basé sur le diagramme de classes Class.puml v3.2

Entités (11) :
    Core: Client, Series, SeriesPhoto, Piece, Reservation,
        ReservationItem, Payment, CleaningQueue, Settings
    Notifications: Notification, NotificationPreference, NotificationHistory

Diagramme relationnel :
    Client ──1:N──▶ Reservation
                        ├──1:N──▶ ReservationItem ◀──N:1── Piece ──N:1──▶ Series
                        └──1:N──▶ Payment                                  ├──1:N──▶ SeriesPhoto
    Piece ──1:N──▶ CleaningQueue
    Notification ──1:N──▶ NotificationHistory
    Notification ──polymorphic──▶ Client | Reservation | Piece | Payment
"""

from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Date,
    Time,
    ForeignKey,
    Text,
    Boolean,
    UniqueConstraint,
    CheckConstraint,
    Index,
    func,
    Enum,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from config.enums import (
    PieceType,
    Condition,
    CostumeType,
    ReservationStatus,
    PaymentType,
    PaymentMethod,
    NotificationCategory,
    NotificationType,
)


Base = declarative_base()


# ──────────────────────────────────────────────
#  CLIENT
# ──────────────────────────────────────────────
class Client(Base):
    """Client / Customer

    Contraintes :
        - phone : format +213[567][0-9]{8}, UNIQUE
        - Soft delete si réservations existent
        - Hard delete uniquement si aucune réservation
    """

    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    phone = Column(String(20), nullable=False, unique=True)
    full_name = Column(String(200), nullable=False)
    notes = Column(String(1000), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Relations ──
    reservations = relationship(
        "Reservation",
        back_populates="client",
        cascade="all, delete-orphan",
        order_by="desc(Reservation.created_at)",
        lazy="dynamic",
    )

    # ── Derived / Computed ──
    @property
    def phone_display(self) -> str:
        """Format d'affichage : +213 X XX XX XX XX"""
        p = self.phone.replace("+213", "")
        if len(p) == 9:
            return f"+213 {p[0]} {p[1:3]} {p[3:5]} {p[5:7]} {p[7:9]}"
        return self.phone

    @property
    def total_reservations(self) -> int:
        return self.reservations.count()

    @property
    def outstanding_balance(self) -> float:
        """Somme des soldes restants sur toutes les réservations."""
        return sum(
            r.remaining_balance for r in self.reservations if r.remaining_balance > 0
        )

    # ── Business Logic ──
    def can_delete(self) -> bool:
        """Hard delete uniquement si aucune réservation."""
        return self.total_reservations == 0

    def soft_delete(self) -> None:
        self.is_active = False

    def __repr__(self) -> str:
        return (
            f"<Client(id={self.id}, name='{self.full_name}', "
            f"phone='{self.phone}', active={self.is_active})>"
        )


# ──────────────────────────────────────────────
#  SERIES  (gamme de costumes)
# ──────────────────────────────────────────────
class Series(Base):
    """Série / gamme de costume (ex. « Karakou Bleu »)

    costume_type :
    - '2-piece' → Veste + Pantalon par taille
    - '3-piece' → Gilet + Veste + Pantalon par taille

    Financial tracking :
    - purchase_date : Date d'acquisition
    - purchase_cost : Coût total d'investissement
    - default_rental_price : Prix de location suggéré
    """

    __tablename__ = "series"

    id = Column(Integer, primary_key=True, autoincrement=True)
    series_name = Column(String(200), nullable=False)
    color = Column(String(50), nullable=False)
    costume_type = Column(Enum(CostumeType), nullable=False)  # CostumeType enum
    photo_path = Column(String(500), nullable=True)  # Legacy single photo

    # ── Financial Attributes ──
    purchase_date = Column(Date, nullable=True)
    purchase_cost = Column(Float, nullable=True)  # decimal(10,2)
    default_rental_price = Column(Float, nullable=True)  # decimal(10,2)

    # ── Metadata ──
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Relations ──
    pieces = relationship(
        "Piece",
        back_populates="series",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )

    photos = relationship(
        "SeriesPhoto",
        back_populates="series",
        cascade="all, delete-orphan",
        order_by="SeriesPhoto.display_order",
        lazy="select",
    )

    # ── Helpers ──
    @property
    def piece_count(self) -> int:
        return self.pieces.count()

    def get_available_sizes(self) -> list:
        """Liste des tailles avec au moins une pièce disponible."""
        return list(set(p.size for p in self.pieces if p.is_available))

    def calculate_total_investment(self) -> float:
        """Coût total d'achat de la série."""
        return float(self.purchase_cost) if self.purchase_cost else 0.0

    def __repr__(self) -> str:
        return (
            f"<Series(id={self.id}, name='{self.series_name}', "
            f"color='{self.color}', type='{self.costume_type}')>"
        )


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


# ──────────────────────────────────────────────
#  PIECE  (pièce individuelle de costume)
# ──────────────────────────────────────────────
class Piece(Base):
    """Pièce individuelle rattachée à une série

    display_id : identifiant lisible, format s{series_id}{type}{size}
        Exemples : s1v46, s15p52, s234j64
        Type letters : v=Vest, p=Pants, g=Gilet

    current_length : uniquement pour les pantalons (88-120 cm)
        NULL pour les gilets et vestes

    is_lost : drapeau séparé de la condition physique
        Un pantalon « GOOD » peut être perdu → is_lost=True, condition=good
    """

    __tablename__ = "pieces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False, index=True)
    display_id = Column(String(20), unique=True, nullable=False)
    piece_type = Column(Enum(PieceType), nullable=False)  # PieceType enum: v, p, g
    size = Column(Integer, nullable=False)  # 44-66
    condition = Column(
        Enum(Condition), nullable=False, default=Condition.NEW
    )  # Condition enum
    current_length = Column(Integer, nullable=True)  # Pantalons uniquement (88-120 cm)
    is_lost = Column(Boolean, default=False, nullable=False)
    notes = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Contraintes ──
    __table_args__ = (
        UniqueConstraint("display_id", name="uq_piece_display_id"),
        CheckConstraint("size >= 44 AND size <= 66", name="ck_piece_size_range"),
        CheckConstraint(
            "current_length IS NULL OR (current_length >= 88 AND current_length <= 120)",
            name="ck_piece_length_range",
        ),
    )

    # ── Relations ──
    series = relationship("Series", back_populates="pieces")

    reservation_items = relationship(
        "ReservationItem",
        back_populates="piece",
        cascade="all, delete-orphan",
        lazy="select",
    )

    cleaning_queue = relationship(
        "CleaningQueue",
        back_populates="piece",
        cascade="all, delete-orphan",
        order_by="desc(CleaningQueue.start_time)",
        lazy="select",
    )

    # ── Derived / Computed ──
    @property
    def is_available(self) -> bool:
        """Disponible si condition OK, pas perdu, et pas en nettoyage."""
        if self.condition == "damaged":
            return False
        if self.is_lost:
            return False
        if self.is_in_cleaning:
            return False
        return True

    @property
    def is_in_cleaning(self) -> bool:
        """True si une entrée de nettoyage active (completed=False) existe."""
        return any(not cq.completed for cq in self.cleaning_queue)

    @property
    def next_available_date(self):
        """Date prochaine de disponibilité (après nettoyage)."""
        active_cleaning = [cq for cq in self.cleaning_queue if not cq.completed]
        if active_cleaning:
            return max(cq.expected_ready_time for cq in active_cleaning)
        return None

    @staticmethod
    def generate_display_id(series_id: int, piece_type: str, size: int) -> str:
        """Génère le display_id : s{series_id}{type}{size}"""
        return f"s{series_id}{piece_type}{size}"

    def can_be_reserved(self) -> bool:
        """True si la pièce peut être réservée."""
        return self.is_available

    def mark_as_lost(self, reason: str = None) -> None:
        """Marquer la pièce comme perdue."""
        self.is_lost = True
        if reason and self.notes:
            self.notes = f"{self.notes}\n[LOST] {reason}"
        elif reason:
            self.notes = f"[LOST] {reason}"

    def __repr__(self) -> str:
        lost = " [LOST]" if self.is_lost else ""
        return (
            f"<Piece(id={self.id}, display='{self.display_id}', "
            f"type='{self.piece_type}', size={self.size}, "
            f"condition='{self.condition}'{lost})>"
        )


# ──────────────────────────────────────────────
#  RESERVATION
# ──────────────────────────────────────────────
class Reservation(Base):
    """Réservation / Location

    Cycle de vie (v3.2) :
    PENDING → CONFIRMED → PICKED_UP → RETURNED → CLEANING → COMPLETED
        ↓
    CANCELLED  (depuis PENDING ou CONFIRMED)

    Quand status = RETURNED :
        → Auto-ajout de toutes les pièces dans CleaningQueue
    Quand status = CLEANING :
        → Pièces en cours de nettoyage
    Quand status = COMPLETED :
        → Nettoyage terminé, cycle fini
    """

    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False, index=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_price = Column(Float, nullable=False)
    status = Column(
        Enum(ReservationStatus),
        nullable=False,
        default=ReservationStatus.PENDING,
        index=True,
    )
    notes = Column(String(1000), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Contraintes ──
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="ck_reservation_dates"),
        CheckConstraint("total_price > 0", name="ck_reservation_price_positive"),
    )

    # ── Relations ──
    client = relationship("Client", back_populates="reservations")

    reservation_items = relationship(
        "ReservationItem",
        back_populates="reservation",
        cascade="all, delete-orphan",
        lazy="joined",
    )

    payments = relationship(
        "Payment",
        back_populates="reservation",
        cascade="all, delete-orphan",
        order_by="Payment.payment_date",
        lazy="select",
    )

    # ── Derived / Computed ──
    @property
    def pieces(self):
        """Raccourci : liste des Piece liées."""
        return [ri.piece for ri in self.reservation_items]

    @property
    def duration_days(self) -> int:
        return (self.end_date - self.start_date).days

    @property
    def total_paid(self) -> float:
        """Somme de tous les paiements (négatifs pour remboursements)."""
        return float(sum(p.amount for p in self.payments))

    @property
    def remaining_balance(self) -> float:
        """Reste à payer."""
        return float(self.total_price) - self.total_paid

    @property
    def payment_status(self) -> str:
        """Statut de paiement calculé dynamiquement."""
        paid = self.total_paid
        price = float(self.total_price)
        if paid <= 0:
            return "unpaid"
        if paid >= price and paid > price:
            return "overpaid"
        if paid >= price:
            return "fully_paid"
        return "partially_paid"

    @property
    def days_late(self) -> int:
        """Nombre de jours de retard (0 si pas en retard)."""
        from datetime import date

        if self.status in ("picked_up",) and self.end_date < date.today():
            return (date.today() - self.end_date).days
        return 0

    @property
    def is_late(self) -> bool:
        """True si le retour est en retard."""
        return self.days_late > 0

    def is_fully_paid(self) -> bool:
        return self.total_paid >= float(self.total_price)

    # ── Status Transitions ──
    def can_cancel(self) -> bool:
        return self.status in ("pending", "confirmed")

    def __repr__(self) -> str:
        return (
            f"<Reservation(id={self.id}, client_id={self.client_id}, "
            f"status='{self.status}', total={self.total_price})>"
        )


# ──────────────────────────────────────────────
#  RESERVATION_ITEM  (table de jonction N:M)
# ──────────────────────────────────────────────
class ReservationItem(Base):
    """Table de jonction Reservation ↔ Piece (many-to-many)

    Contrainte : même pièce ne peut pas apparaître 2x dans la même réservation.
    Contrainte métier (non SQL) : pas de chevauchement de dates pour la même pièce.
    """

    __tablename__ = "reservation_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reservation_id = Column(
        Integer, ForeignKey("reservations.id"), nullable=False, index=True
    )
    piece_id = Column(Integer, ForeignKey("pieces.id"), nullable=False, index=True)
    added_at = Column(DateTime, server_default=func.now())

    # ── Contraintes ──
    __table_args__ = (
        UniqueConstraint("reservation_id", "piece_id", name="uq_reservation_item"),
    )

    # ── Relations ──
    reservation = relationship("Reservation", back_populates="reservation_items")
    piece = relationship("Piece", back_populates="reservation_items")

    def __repr__(self) -> str:
        return (
            f"<ReservationItem(id={self.id}, reservation={self.reservation_id}, "
            f"piece={self.piece_id})>"
        )


# ──────────────────────────────────────────────
#  PAYMENT
# ──────────────────────────────────────────────
class Payment(Base):
    """Enregistrement de paiement

    payment_type : ADVANCE, REMAINING, FULL, REFUND
    payment_method : CASH, MOBILE_TRANSFER, BANK_TRANSFER, CHECK, OTHER
    amount : positif pour paiement, négatif pour remboursement
    """

    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reservation_id = Column(
        Integer, ForeignKey("reservations.id"), nullable=False, index=True
    )
    amount = Column(Float, nullable=False)

    payment_type = Column(Enum(PaymentType), nullable=False)  # PaymentType enum
    payment_method = Column(Enum(PaymentMethod), nullable=False)  # PaymentMethod enum
    payment_date = Column(DateTime, server_default=func.now())
    notes = Column(String(500), nullable=True)

    # ── Relations ──
    reservation = relationship("Reservation", back_populates="payments")

    # ── Helpers ──
    def is_refund(self) -> bool:
        return self.payment_type == "refund"

    def get_absolute_amount(self) -> float:
        return abs(self.amount)

    def __repr__(self) -> str:
        kind = "REFUND" if self.is_refund() else "PAYMENT"
        return (
            f"<Payment(id={self.id}, {kind}, amount={self.amount}, "
            f"type='{self.payment_type}', method='{self.payment_method}', "
            f"reservation={self.reservation_id})>"
        )


# ──────────────────────────────────────────────
#  CLEANING QUEUE
# ──────────────────────────────────────────────
class CleaningQueue(Base):
    """File d'attente de nettoyage

    Workflow automatique :
        1. Auto-ajout quand reservation.status = 'returned'
        2. expected_ready_time = start_time + cleaning_duration_hours (défaut 24h)
        3. Auto-complete (lazy) : quand NOW() >= expected_ready_time → completed = True
        4. Overrides manuels : marquer prêt, étendre, marquer endommagé

    Contrainte : une seule entrée active (completed=False) par pièce
    """

    __tablename__ = "cleaning_queue"

    id = Column(Integer, primary_key=True, autoincrement=True)
    piece_id = Column(Integer, ForeignKey("pieces.id"), nullable=False, index=True)
    start_time = Column(DateTime, server_default=func.now(), nullable=False)
    expected_ready_time = Column(DateTime, nullable=False)
    completed = Column(Boolean, default=False, nullable=False)
    notes = Column(String(500), nullable=True)
    actual_completion_time = Column(DateTime, nullable=True)

    # ── Relations ──
    piece = relationship("Piece", back_populates="cleaning_queue")

    # ── Helpers ──
    def is_ready(self) -> bool:
        """True si le temps attendu est dépassé."""
        if self.completed:
            return True
        return datetime.now(timezone.utc) >= self.expected_ready_time

    def check_and_auto_complete(self) -> bool:
        """Auto-complete si le temps est écoulé. Retourne True si complété."""
        if not self.completed and self.is_ready():
            self.completed = True
            self.actual_completion_time = datetime.now(timezone.utc)
            return True
        return False

    def mark_ready_early(self) -> None:
        """Marquer le nettoyage comme terminé manuellement."""
        self.completed = True
        self.actual_completion_time = datetime.now(timezone.utc)

    def mark_damaged(self, damage_notes: str) -> None:
        """Marquer la pièce comme endommagée pendant le nettoyage."""
        self.completed = True
        self.actual_completion_time = datetime.now(timezone.utc)
        self.notes = f"[DAMAGED] {damage_notes}" if damage_notes else "[DAMAGED]"
        if self.piece:
            self.piece.condition = "damaged"

    def __repr__(self) -> str:
        status = "DONE" if self.completed else "ACTIVE"
        return (
            f"<CleaningQueue(id={self.id}, piece={self.piece_id}, " f"status={status})>"
        )


# ──────────────────────────────────────────────
#  SETTINGS
# ──────────────────────────────────────────────
class Settings(Base):
    """Paramètres applicatifs (clé/valeur)

    Toutes les valeurs sont stockées comme strings et parsées via data_type.
    """

    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text, nullable=True)
    data_type = Column(
        String(20), nullable=False, default="string"
    )  # string, int, boolean, json
    description = Column(String(500), nullable=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Helpers ──
    def get_value_as_int(self) -> int:
        return int(self.value) if self.value else 0

    def get_value_as_boolean(self) -> bool:
        return self.value.lower() in ("true", "1", "yes") if self.value else False

    def get_value_as_string(self) -> str:
        return self.value or ""

    def set_value(self, new_value) -> None:
        self.value = str(new_value)

    def __repr__(self) -> str:
        return f"<Settings(key='{self.key}', value='{self.value}')>"


# ══════════════════════════════════════════════
#  NOTIFICATION SYSTEM
# ══════════════════════════════════════════════


# ──────────────────────────────────────────────
#  NOTIFICATION
# ──────────────────────────────────────────────
class Notification(Base):
    """Notification individuelle

    Catégories :
        - CRITICAL : Toujours affiché, bypass quiet hours
        - IMPORTANT : Haute priorité, peut être snooze
        - INFO : Basse priorité, peut être désactivé

    Liaison polymorphe :
        related_entity_type + related_entity_id permettent de lier
        la notification à n'importe quelle entité (Client, Reservation, Piece, Payment)

    Quick actions :
        JSON array d'actions rapides : ["call_client", "extend_reservation"]
        Permet des boutons d'action directe dans l'UI
    """

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # ── Categorization ──
    category = Column(
        Enum(NotificationCategory), nullable=False
    )  # NotificationCategory enum
    type = Column(Enum(NotificationType), nullable=False)  # NotificationType enum
    priority = Column(Integer, default=3, nullable=False)  # 1-5 (1 = highest)

    # ── Content ──
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    details = Column(Text, nullable=True)  # JSON string for additional data

    # ── Polymorphic Linking ──
    related_entity_type = Column(
        String(50), nullable=True
    )  # 'client', 'reservation', etc.
    related_entity_id = Column(Integer, nullable=True)

    # ── State ──
    is_read = Column(Boolean, default=False, nullable=False)
    is_dismissed = Column(Boolean, default=False, nullable=False)
    is_actioned = Column(Boolean, default=False, nullable=False)

    # ── Actions ──
    action_url = Column(String(500), nullable=True)
    quick_actions = Column(Text, nullable=True)  # JSON string

    # ── Timing ──
    created_at = Column(DateTime, server_default=func.now())
    read_at = Column(DateTime, nullable=True)
    dismissed_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)

    # ── Indexes ──
    __table_args__ = (
        Index("ix_notification_category", "category"),
        Index("ix_notification_type", "type"),
        Index("ix_notification_is_read", "is_read"),
        Index("ix_notification_entity", "related_entity_type", "related_entity_id"),
    )

    # ── Relations ──
    history = relationship(
        "NotificationHistory",
        back_populates="notification",
        cascade="all, delete-orphan",
        order_by="desc(NotificationHistory.action_timestamp)",
        lazy="select",
    )

    # ── Methods ──
    def mark_as_read(self) -> None:
        """Marquer la notification comme lue."""
        self.is_read = True
        self.read_at = datetime.now(timezone.utc)

    def dismiss(self) -> None:
        """Rejeter la notification."""
        self.is_dismissed = True
        self.dismissed_at = datetime.now(timezone.utc)

    def is_expired(self) -> bool:
        """True si la notification a expiré."""
        if self.expires_at is None:
            return False
        return datetime.now(timezone.utc) >= self.expires_at

    def should_show_desktop(self) -> bool:
        """Détermine si la notification doit être affichée en desktop."""
        return self.category in ("critical", "important") and not self.is_dismissed

    def should_play_sound(self) -> bool:
        """Détermine si la notification doit jouer un son."""
        return self.category == "critical" and not self.is_read

    def __repr__(self) -> str:
        read = "READ" if self.is_read else "UNREAD"
        return (
            f"<Notification(id={self.id}, type='{self.type}', "
            f"category='{self.category}', {read})>"
        )


# ──────────────────────────────────────────────
#  NOTIFICATION PREFERENCE
# ──────────────────────────────────────────────
class NotificationPreference(Base):
    """Préférence par type de notification

    Chaque type de notification a ses propres paramètres :
        - Activation in-app / desktop / son
        - Heures calmes (quiet hours)
        - Limite de fréquence (max_per_hour)

    Contrainte : une seule préférence par notification_type (UNIQUE)
    """

    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    notification_type = Column(
        Enum(NotificationType), unique=True, nullable=False
    )  # NotificationType

    # ── Settings ──
    in_app_enabled = Column(Boolean, default=True, nullable=False)
    desktop_enabled = Column(Boolean, default=True, nullable=False)
    sound_enabled = Column(Boolean, default=False, nullable=False)

    # ── Sound ──
    sound_file = Column(String(500), nullable=True)

    # ── Quiet Hours ──
    quiet_hours_start = Column(Time, nullable=True)
    quiet_hours_end = Column(Time, nullable=True)

    # ── Frequency ──
    max_per_hour = Column(Integer, nullable=True)

    # ── Metadata ──
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Methods ──
    def is_enabled(self) -> bool:
        """True si au moins un canal est activé."""
        return self.in_app_enabled or self.desktop_enabled

    def is_quiet_hours(self, current_time=None) -> bool:
        """Vérifie si on est dans les heures calmes."""
        from datetime import time as time_type

        if self.quiet_hours_start is None or self.quiet_hours_end is None:
            return False
        if current_time is None:
            current_time = datetime.now().time()
        if self.quiet_hours_start <= self.quiet_hours_end:
            return self.quiet_hours_start <= current_time <= self.quiet_hours_end
        else:
            # Overnight quiet hours (e.g., 22:00 - 07:00)
            return (
                current_time >= self.quiet_hours_start
                or current_time <= self.quiet_hours_end
            )

    def can_send_notification(self) -> bool:
        """Vérifie si une notification peut être envoyée maintenant."""
        if not self.is_enabled():
            return False
        if self.is_quiet_hours():
            return False
        return True

    def should_play_sound(self) -> bool:
        """Vérifie si un son doit être joué."""
        return self.sound_enabled and not self.is_quiet_hours()

    def __repr__(self) -> str:
        return (
            f"<NotificationPreference(type='{self.notification_type}', "
            f"in_app={self.in_app_enabled}, desktop={self.desktop_enabled}, "
            f"sound={self.sound_enabled})>"
        )


# ──────────────────────────────────────────────
#  NOTIFICATION HISTORY
# ──────────────────────────────────────────────
class NotificationHistory(Base):
    """Historique des actions sur les notifications

    Enregistre chaque action (READ, DISMISSED, ACTIONED, SNOOZED)
    avec un timestamp pour l'audit trail complet.

    Utile pour :
        - Analytics : temps moyen de réaction aux notifications critiques
        - Audit : qui a fait quoi et quand
    """

    __tablename__ = "notification_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    notification_id = Column(
        Integer, ForeignKey("notifications.id"), nullable=False, index=True
    )

    # ── Action Details ──
    action_type = Column(String(20), nullable=False)  # ActionType enum
    action_details = Column(Text, nullable=True)

    # ── Timing ──
    action_timestamp = Column(DateTime, server_default=func.now())

    # ── Relations ──
    notification = relationship("Notification", back_populates="history")

    # ── Methods ──
    def get_time_to_action(self) -> int:
        """Temps en secondes entre la création de la notification et l'action."""
        if self.notification and self.notification.created_at:
            delta = self.action_timestamp - self.notification.created_at
            return int(delta.total_seconds())
        return 0

    def __repr__(self) -> str:
        return (
            f"<NotificationHistory(id={self.id}, notification={self.notification_id}, "
            f"action='{self.action_type}')>"
        )
