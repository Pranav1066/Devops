"""
Approval Manager for Financial Intelligence System
Manages advisor/manager approval workflows for recommendations and strategies
"""

import logging
import uuid
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)


class ApprovalManager:
    """Manages approval workflows for financial recommendations"""

    def __init__(self):
        """Initialize approval manager"""
        self.pending_approvals = {}
        self.all_approvals = {}
        self.advisors = {'advisor1': {'name': 'Senior Advisor', 'active': True}}
        logger.info("Approval Manager initialized")

    def submit_for_approval(self, item_type: str, item_data: Dict[str, Any], advisor_id: str) -> str:
        """
        Submit a financial recommendation/strategy for advisor approval

        Args:
            item_type: Type of item (portfolio_recommendation, strategy, etc.)
            item_data: The recommendation/strategy data
            advisor_id: ID of the advisor to approve

        Returns:
            Approval request ID
        """
        # Generate unique approval request ID
        approval_id = str(uuid.uuid4())

        # Validate advisor exists and is active
        if advisor_id not in self.advisors:
            raise ValueError(f"Advisor {advisor_id} not found")
        if not self.advisors[advisor_id].get('active', False):
            raise ValueError(f"Advisor {advisor_id} is not active")

        # Store approval request with timestamp
        approval_request = {
            'approval_id': approval_id,
            'item_type': item_type,
            'item_data': item_data,
            'advisor_id': advisor_id,
            'status': 'pending',
            'submitted_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'approved_at': None,
            'rejected_at': None,
            'notes': None
        }

        self.pending_approvals[approval_id] = approval_request
        self.all_approvals[approval_id] = approval_request

        # Log approval request
        logger.info(f"Approval request {approval_id} submitted for {item_type} to advisor {advisor_id}")

        # Send notification to advisor (simulated)
        logger.info(f"Notification sent to advisor {advisor_id} for approval request {approval_id}")

        # Return approval request ID for tracking
        return approval_id

    def approve_recommendation(self, approval_id: str, advisor_id: str, notes: str = "") -> bool:
        """
        Approve a submitted recommendation

        Args:
            approval_id: ID of the approval request
            advisor_id: ID of the approving advisor
            notes: Optional approval notes

        Returns:
            Success status
        """
        # Validate approval_id exists and is pending
        if approval_id not in self.pending_approvals:
            logger.error(f"Approval request {approval_id} not found or not pending")
            return False

        approval = self.pending_approvals[approval_id]

        # Verify advisor has permission to approve
        if approval['advisor_id'] != advisor_id:
            logger.error(f"Advisor {advisor_id} does not have permission to approve request {approval_id}")
            return False

        # Update approval status to 'approved'
        approval['status'] = 'approved'

        # Record approval timestamp and advisor info
        approval['approved_at'] = datetime.now().isoformat()
        approval['updated_at'] = datetime.now().isoformat()
        approval['approving_advisor'] = advisor_id

        # Store advisor notes if provided
        if notes:
            approval['notes'] = notes

        # Trigger any post-approval workflows
        logger.info(f"Triggering post-approval workflows for {approval_id}")

        # Remove from pending
        del self.pending_approvals[approval_id]

        # Log approval action
        logger.info(f"Approval request {approval_id} approved by advisor {advisor_id}")

        # Return success status
        return True

    def reject_recommendation(self, approval_id: str, advisor_id: str, reason: str) -> bool:
        """
        Reject a submitted recommendation with reason

        Args:
            approval_id: ID of the approval request
            advisor_id: ID of the rejecting advisor
            reason: Reason for rejection

        Returns:
            Success status
        """
        # Validate approval_id exists and is pending
        if approval_id not in self.pending_approvals:
            logger.error(f"Approval request {approval_id} not found or not pending")
            return False

        approval = self.pending_approvals[approval_id]

        # Verify advisor has permission to reject
        if approval['advisor_id'] != advisor_id:
            logger.error(f"Advisor {advisor_id} does not have permission to reject request {approval_id}")
            return False

        # Update approval status to 'rejected'
        approval['status'] = 'rejected'

        # Record rejection timestamp and reason
        approval['rejected_at'] = datetime.now().isoformat()
        approval['updated_at'] = datetime.now().isoformat()
        approval['rejection_reason'] = reason
        approval['rejecting_advisor'] = advisor_id

        # Trigger revision workflow
        logger.info(f"Triggering revision workflow for {approval_id}")

        # Notify requesting agent/system
        logger.info(f"Notifying system of rejection for {approval_id}")

        # Remove from pending
        del self.pending_approvals[approval_id]

        # Log rejection action
        logger.info(f"Approval request {approval_id} rejected by advisor {advisor_id}: {reason}")

        # Return success status
        return True

    def get_pending_approvals(self, advisor_id: str = None) -> List[Dict[str, Any]]:
        """
        Get pending approvals

        Args:
            advisor_id: Optional filter by advisor

        Returns:
            List of pending approval requests
        """
        # Retrieve all pending approvals
        approvals = list(self.pending_approvals.values())

        # Filter by advisor_id if provided
        if advisor_id:
            approvals = [a for a in approvals if a['advisor_id'] == advisor_id]

        # Return sorted by submission date
        approvals.sort(key=lambda x: x['submitted_at'])

        # Include all relevant metadata
        return approvals

    def get_approval_status(self, approval_id: str) -> Dict[str, Any]:
        """
        Get status of an approval request

        Args:
            approval_id: ID of the approval request

        Returns:
            Approval status and details
        """
        # Validate approval_id exists
        if approval_id not in self.all_approvals:
            # Handle not found case
            logger.warning(f"Approval request {approval_id} not found")
            return {'error': 'Approval request not found'}

        # Retrieve approval details from database
        approval = self.all_approvals[approval_id]

        # Return status, timestamps, notes, advisor info
        return {
            'approval_id': approval['approval_id'],
            'item_type': approval['item_type'],
            'status': approval['status'],
            'advisor_id': approval['advisor_id'],
            'submitted_at': approval['submitted_at'],
            'updated_at': approval['updated_at'],
            'approved_at': approval.get('approved_at'),
            'rejected_at': approval.get('rejected_at'),
            'notes': approval.get('notes'),
            'rejection_reason': approval.get('rejection_reason')
        }
