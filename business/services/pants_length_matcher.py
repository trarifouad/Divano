"""
Pants Length Matcher Service - Intelligent piece matching
⭐ SMART MATCHING SERVICE
"""

from typing import List, Tuple
from sqlalchemy.orm import Session
from database.repositories.piece_repository import PieceRepository
from database.models import Piece


class PantsLengthMatcher:
    """Intelligently match pieces based on pants length and other criteria"""

    def __init__(self, session: Session):
        self.session = session
        self.piece_repo = PieceRepository(session)

    def find_best_match(
        self,
        series_id: int,
        desired_length_cm: int,
        tolerance_cm: int = 5,
        size: str = None,
    ) -> List[Tuple[Piece, int]]:
        """
        Find best matching pieces for desired pants length
        Returns list of (piece, length_difference) sorted by best match
        """
        pieces = self.piece_repo.get_by_series(series_id)

        # Filter by size if specified
        if size:
            # size might be numeric for costume pieces
            size_str = str(size)
            pieces = [p for p in pieces if str(p.size_numeric) == size_str or (p.size_text and p.size_text.value == size_str)]

        # Filter only available pieces (not lost, not damaged)
        # We don't check date overlap here as this is just a matcher
        from config.enums import Condition
        pieces = [p for p in pieces if not p.is_lost and p.condition != Condition.DAMAGED]

        # Calculate matches
        matches = []
        for piece in pieces:
            if piece.current_length is None:
                continue

            difference = abs(piece.current_length - desired_length_cm)

            # Only include if within tolerance
            if difference <= tolerance_cm:
                matches.append((piece, difference))

        # Sort by best match (smallest difference first)
        matches.sort(key=lambda x: x[1])

        return matches

    def suggest_alternatives(
        self, series_id: int, desired_length_cm: int, max_suggestions: int = 5
    ) -> List[dict]:
        """
        Suggest alternative pieces with detailed information
        """
        matches = self.find_best_match(series_id, desired_length_cm, tolerance_cm=10)

        suggestions = []
        for piece, difference in matches[:max_suggestions]:
            suggestions.append(
                {
                    "piece": piece,
                    "length_cm": piece.current_length,
                    "difference_cm": difference,
                    "size": piece.display_size,
                    "match_quality": self._get_match_quality(difference),
                }
            )

        return suggestions

    def _get_match_quality(self, difference_cm: int) -> str:
        """Get match quality rating"""
        if difference_cm <= 2:
            return "Excellent"
        elif difference_cm <= 5:
            return "Good"
        elif difference_cm <= 10:
            return "Fair"
        else:
            return "Poor"
