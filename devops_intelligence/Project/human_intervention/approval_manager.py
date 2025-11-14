"""
Approval Manager
Handles approval workflows for critical DevOps operations.
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from utils.database import execute_query, execute_insert, execute_update
from utils.logger import get_logger

logger = get_logger(__name__)


class ApprovalManager:
    """
    Manages approval workflows for critical DevOps operations.
    Ensures human oversight for high-risk changes.
    """

    VALID_STATUSES = ["pending", "approved", "rejected", "revision_requested"]
    VALID_REQUEST_TYPES = [
        "production_deployment",
        "infrastructure_change",
        "security_change",
        "cost_optimization",
        "architecture_change",
        "configuration_change",
    ]

    def __init__(self):
        """Initialize the approval manager."""
        logger.info("Approval Manager initialized")

    def submit_approval_request(
        self,
        request_type: str,
        request_data: Dict[str, Any],
        requested_by: str,
        priority: str = "normal"
    ) -> int:
        """
        Submit a new approval request.

        Args:
            request_type: Type of approval request
            request_data: Detailed request information
            requested_by: User submitting the request
            priority: Request priority (low, normal, high, critical)

        Returns:
            Approval request ID

        Raises:
            ValueError: If request type is invalid
        """
        if request_type not in self.VALID_REQUEST_TYPES:
            raise ValueError(
                f"Invalid request type. Must be one of: {', '.join(self.VALID_REQUEST_TYPES)}"
            )

        # Add metadata to request data
        enriched_data = {
            **request_data,
            "priority": priority,
            "submitted_at": datetime.now().isoformat(),
        }

        query = """
            INSERT INTO approvals (request_type, request_data, status, requested_by, requested_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """

        approval_id = execute_insert(
            query,
            (request_type, json.dumps(enriched_data), "pending", requested_by)
        )

        logger.info(
            f"Approval request submitted: ID={approval_id}, Type={request_type}, "
            f"RequestedBy={requested_by}"
        )

        return approval_id

    def approve_request(
        self,
        approval_id: int,
        reviewed_by: str,
        comments: Optional[str] = None
    ) -> bool:
        """
        Approve an approval request.

        Args:
            approval_id: Approval request ID
            reviewed_by: User approving the request
            comments: Optional approval comments

        Returns:
            True if approved successfully

        Raises:
            ValueError: If approval request not found or already processed
        """
        # Check if request exists and is pending
        request = self._get_approval_request(approval_id)
        if not request:
            raise ValueError(f"Approval request {approval_id} not found")

        if request["status"] != "pending":
            raise ValueError(
                f"Cannot approve request with status: {request['status']}"
            )

        query = """
            UPDATE approvals
            SET status = ?, reviewed_by = ?, reviewed_at = CURRENT_TIMESTAMP, comments = ?
            WHERE id = ?
        """

        execute_update(query, ("approved", reviewed_by, comments, approval_id))

        logger.info(
            f"Approval request approved: ID={approval_id}, ReviewedBy={reviewed_by}"
        )

        return True

    def reject_request(
        self,
        approval_id: int,
        reviewed_by: str,
        reason: str
    ) -> bool:
        """
        Reject an approval request.

        Args:
            approval_id: Approval request ID
            reviewed_by: User rejecting the request
            reason: Rejection reason

        Returns:
            True if rejected successfully

        Raises:
            ValueError: If approval request not found or already processed
        """
        request = self._get_approval_request(approval_id)
        if not request:
            raise ValueError(f"Approval request {approval_id} not found")

        if request["status"] != "pending":
            raise ValueError(
                f"Cannot reject request with status: {request['status']}"
            )

        query = """
            UPDATE approvals
            SET status = ?, reviewed_by = ?, reviewed_at = CURRENT_TIMESTAMP, comments = ?
            WHERE id = ?
        """

        execute_update(query, ("rejected", reviewed_by, reason, approval_id))

        logger.info(
            f"Approval request rejected: ID={approval_id}, ReviewedBy={reviewed_by}"
        )

        return True

    def request_revision(
        self,
        approval_id: int,
        reviewed_by: str,
        revision_notes: str
    ) -> bool:
        """
        Request revisions for an approval request.

        Args:
            approval_id: Approval request ID
            reviewed_by: User requesting revisions
            revision_notes: Notes on what needs to be revised

        Returns:
            True if revision requested successfully

        Raises:
            ValueError: If approval request not found or already processed
        """
        request = self._get_approval_request(approval_id)
        if not request:
            raise ValueError(f"Approval request {approval_id} not found")

        if request["status"] != "pending":
            raise ValueError(
                f"Cannot request revision for request with status: {request['status']}"
            )

        query = """
            UPDATE approvals
            SET status = ?, reviewed_by = ?, reviewed_at = CURRENT_TIMESTAMP, comments = ?
            WHERE id = ?
        """

        execute_update(query, ("revision_requested", reviewed_by, revision_notes, approval_id))

        logger.info(
            f"Revision requested for approval: ID={approval_id}, ReviewedBy={reviewed_by}"
        )

        return True

    def get_pending_approvals(
        self,
        request_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get all pending approval requests.

        Args:
            request_type: Optional filter by request type

        Returns:
            List of pending approval requests
        """
        if request_type:
            query = """
                SELECT * FROM approvals
                WHERE status = 'pending' AND request_type = ?
                ORDER BY requested_at ASC
            """
            results = execute_query(query, (request_type,))
        else:
            query = """
                SELECT * FROM approvals
                WHERE status = 'pending'
                ORDER BY requested_at ASC
            """
            results = execute_query(query)

        # Parse JSON data
        for result in results:
            if result.get("request_data"):
                result["request_data"] = json.loads(result["request_data"])

        return results

    def get_approval_history(
        self,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get approval history.

        Args:
            limit: Maximum number of records to return

        Returns:
            List of approval requests
        """
        query = """
            SELECT * FROM approvals
            ORDER BY requested_at DESC
            LIMIT ?
        """

        results = execute_query(query, (limit,))

        # Parse JSON data
        for result in results:
            if result.get("request_data"):
                result["request_data"] = json.loads(result["request_data"])

        return results

    def get_approval_stats(self) -> Dict[str, Any]:
        """
        Get approval statistics.

        Returns:
            Dictionary with approval statistics
        """
        query = """
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending,
                SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as approved,
                SUM(CASE WHEN status = 'rejected' THEN 1 ELSE 0 END) as rejected,
                SUM(CASE WHEN status = 'revision_requested' THEN 1 ELSE 0 END) as revision_requested
            FROM approvals
        """

        results = execute_query(query)
        stats = results[0] if results else {}

        # Calculate approval rate
        total_reviewed = (stats.get("approved", 0) + stats.get("rejected", 0))
        approval_rate = (
            stats.get("approved", 0) / total_reviewed * 100
            if total_reviewed > 0 else 0
        )

        stats["approval_rate"] = round(approval_rate, 2)

        return stats

    def _get_approval_request(self, approval_id: int) -> Optional[Dict[str, Any]]:
        """Get a single approval request by ID."""
        query = "SELECT * FROM approvals WHERE id = ?"
        results = execute_query(query, (approval_id,))

        if not results:
            return None

        result = results[0]
        if result.get("request_data"):
            result["request_data"] = json.loads(result["request_data"])

        return result
