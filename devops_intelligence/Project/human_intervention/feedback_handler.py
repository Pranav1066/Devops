"""
Feedback Handler
Collects and manages user feedback for continuous improvement.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from utils.database import execute_query, execute_insert, execute_update
from utils.logger import get_logger

logger = get_logger(__name__)


class FeedbackHandler:
    """
    Manages user feedback collection and analysis.
    Enables continuous improvement based on user input.
    """

    VALID_FEEDBACK_TYPES = [
        "recommendation_quality",
        "analysis_accuracy",
        "system_performance",
        "feature_request",
        "bug_report",
        "general_feedback",
    ]

    def __init__(self):
        """Initialize the feedback handler."""
        logger.info("Feedback Handler initialized")

    def submit_feedback(
        self,
        feedback_type: str,
        rating: Optional[int] = None,
        comments: Optional[str] = None,
        submitted_by: str = "anonymous",
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Submit user feedback.

        Args:
            feedback_type: Type of feedback
            rating: Optional rating (1-5)
            comments: Optional feedback comments
            submitted_by: User submitting feedback
            metadata: Optional additional metadata

        Returns:
            Feedback ID

        Raises:
            ValueError: If feedback type is invalid or rating out of range
        """
        if feedback_type not in self.VALID_FEEDBACK_TYPES:
            raise ValueError(
                f"Invalid feedback type. Must be one of: {', '.join(self.VALID_FEEDBACK_TYPES)}"
            )

        if rating is not None and (rating < 1 or rating > 5):
            raise ValueError("Rating must be between 1 and 5")

        query = """
            INSERT INTO feedback (feedback_type, rating, comments, submitted_by, submitted_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """

        feedback_id = execute_insert(
            query,
            (feedback_type, rating, comments, submitted_by)
        )

        logger.info(
            f"Feedback submitted: ID={feedback_id}, Type={feedback_type}, "
            f"Rating={rating}, SubmittedBy={submitted_by}"
        )

        return feedback_id

    def request_clarification(
        self,
        subject: str,
        question: str,
        submitted_by: str = "system"
    ) -> int:
        """
        Request clarification from users.

        Args:
            subject: Subject of clarification
            question: Clarification question
            submitted_by: User requesting clarification

        Returns:
            Feedback ID
        """
        comments = f"CLARIFICATION REQUEST: {subject}\n\nQuestion: {question}"

        return self.submit_feedback(
            feedback_type="general_feedback",
            comments=comments,
            submitted_by=submitted_by
        )

    def report_recommendation_outcome(
        self,
        recommendation_id: str,
        outcome: str,
        impact: str,
        submitted_by: str
    ) -> int:
        """
        Report outcome of implemented recommendation.

        Args:
            recommendation_id: ID of the recommendation
            outcome: Outcome description
            impact: Impact description
            submitted_by: User reporting outcome

        Returns:
            Feedback ID
        """
        comments = f"""
RECOMMENDATION OUTCOME REPORT
Recommendation ID: {recommendation_id}
Outcome: {outcome}
Impact: {impact}
"""

        return self.submit_feedback(
            feedback_type="recommendation_quality",
            comments=comments,
            submitted_by=submitted_by
        )

    def update_feedback_action(
        self,
        feedback_id: int,
        action_taken: str
    ) -> bool:
        """
        Update feedback with action taken.

        Args:
            feedback_id: Feedback ID
            action_taken: Description of action taken

        Returns:
            True if updated successfully

        Raises:
            ValueError: If feedback not found
        """
        # Verify feedback exists
        feedback = self._get_feedback(feedback_id)
        if not feedback:
            raise ValueError(f"Feedback {feedback_id} not found")

        query = """
            UPDATE feedback
            SET action_taken = ?
            WHERE id = ?
        """

        execute_update(query, (action_taken, feedback_id))

        logger.info(f"Feedback action updated: ID={feedback_id}")

        return True

    def get_recent_feedback(
        self,
        feedback_type: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get recent feedback.

        Args:
            feedback_type: Optional filter by feedback type
            limit: Maximum number of records

        Returns:
            List of feedback records
        """
        if feedback_type:
            query = """
                SELECT * FROM feedback
                WHERE feedback_type = ?
                ORDER BY submitted_at DESC
                LIMIT ?
            """
            return execute_query(query, (feedback_type, limit))
        else:
            query = """
                SELECT * FROM feedback
                ORDER BY submitted_at DESC
                LIMIT ?
            """
            return execute_query(query, (limit,))

    def get_feedback_statistics(self) -> Dict[str, Any]:
        """
        Get feedback statistics.

        Returns:
            Dictionary with feedback statistics
        """
        # Overall stats
        overall_query = """
            SELECT
                COUNT(*) as total_feedback,
                AVG(rating) as average_rating,
                COUNT(CASE WHEN rating = 5 THEN 1 END) as five_star,
                COUNT(CASE WHEN rating = 4 THEN 1 END) as four_star,
                COUNT(CASE WHEN rating = 3 THEN 1 END) as three_star,
                COUNT(CASE WHEN rating = 2 THEN 1 END) as two_star,
                COUNT(CASE WHEN rating = 1 THEN 1 END) as one_star,
                COUNT(CASE WHEN action_taken IS NOT NULL THEN 1 END) as actions_taken
            FROM feedback
            WHERE rating IS NOT NULL
        """

        overall_stats = execute_query(overall_query)
        stats = overall_stats[0] if overall_stats else {}

        # Breakdown by type
        type_query = """
            SELECT
                feedback_type,
                COUNT(*) as count,
                AVG(rating) as avg_rating
            FROM feedback
            WHERE rating IS NOT NULL
            GROUP BY feedback_type
            ORDER BY count DESC
        """

        stats["by_type"] = execute_query(type_query)

        # Calculate response rate
        total = stats.get("total_feedback", 0)
        actions = stats.get("actions_taken", 0)
        stats["response_rate"] = round(actions / total * 100, 2) if total > 0 else 0

        # Round average rating
        if stats.get("average_rating"):
            stats["average_rating"] = round(stats["average_rating"], 2)

        return stats

    def get_actionable_feedback(self) -> List[Dict[str, Any]]:
        """
        Get feedback that hasn't been acted upon.

        Returns:
            List of feedback requiring action
        """
        query = """
            SELECT * FROM feedback
            WHERE action_taken IS NULL
            AND comments IS NOT NULL
            ORDER BY submitted_at DESC
        """

        return execute_query(query)

    def get_low_rated_feedback(
        self,
        max_rating: int = 2,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get low-rated feedback for improvement focus.

        Args:
            max_rating: Maximum rating to include
            limit: Maximum number of records

        Returns:
            List of low-rated feedback
        """
        query = """
            SELECT * FROM feedback
            WHERE rating <= ?
            ORDER BY submitted_at DESC
            LIMIT ?
        """

        return execute_query(query, (max_rating, limit))

    def _get_feedback(self, feedback_id: int) -> Optional[Dict[str, Any]]:
        """Get a single feedback record by ID."""
        query = "SELECT * FROM feedback WHERE id = ?"
        results = execute_query(query, (feedback_id,))
        return results[0] if results else None
