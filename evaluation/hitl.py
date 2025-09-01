"""
evaluation/hitl.py - Human review system for quality control
GitHub Copilot helps optimize review workflows and decision logic
"""

from datetime import datetime
from typing import Dict, List, Optional
import json
import uuid
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class ReviewItem:
    """Review item structure - optimized with GitHub Copilot suggestions"""
    id: str
    query: str
    answer: str
    sources: List[Dict]
    confidence: float
    skill: str
    created_at: datetime
    status: str = "pending"
    reviewer_notes: str = ""

class HumanReviewSystem:
    """Enterprise-grade human review system for RAG outputs"""
    
    def __init__(self):
        """Initialize review system with configurable thresholds"""
        self.review_queue: List[ReviewItem] = []
        self.completed_reviews: List[Dict] = []
        self.auto_approval_threshold = 0.9  # Auto-approve high confidence
        self.review_required_threshold = 0.7  # Require review below this
        
        logger.info("👥 Human Review System initialized")
    
    def submit_for_review(self, query: str, answer: str, sources: List[Dict], 
                         confidence: float, skill: str) -> str:
        """Submit answer for human review with intelligent routing"""
        
        review_id = str(uuid.uuid4())[:8]
        
        review_item = ReviewItem(
            id=review_id,
            query=query,
            answer=answer,
            sources=sources,
            confidence=confidence,
            skill=skill,
            created_at=datetime.now()
        )
        
        # Intelligent routing (GitHub Copilot suggested logic)
        if confidence >= self.auto_approval_threshold:
            # Auto-approve high confidence answers
            review_item.status = "auto_approved"
            self.completed_reviews.append({
                "id": review_id,
                "decision": "approved",
                "reviewer": "system_auto",
                "timestamp": datetime.now(),
                "confidence": confidence
            })
            logger.info(f"✅ Auto-approved {review_id} (confidence: {confidence:.1%})")
        
        elif confidence < self.review_required_threshold:
            # Flag low confidence for mandatory review
            review_item.status = "requires_review"
            self.review_queue.append(review_item)
            logger.warning(f"⚠️ Requires review {review_id} (confidence: {confidence:.1%})")
        
        else:
            # Standard review queue
            self.review_queue.append(review_item)
            logger.info(f"📋 Queued for review {review_id}")
        
        return review_id
    
    def process_review(self, review_id: str, decision: str, reviewer_id: str, 
                      notes: str = "") -> Dict[str, str]:
        """Process human review decision"""
        
        # Find review item
        review_item = next((r for r in self.review_queue if r.id == review_id), None)
        
        if not review_item:
            return {"error": f"Review item {review_id} not found"}
        
        # Process decision
        review_item.status = decision
        review_item.reviewer_notes = notes
        
        # Log decision
        self.completed_reviews.append({
            "id": review_id,
            "decision": decision,
            "reviewer": reviewer_id,
            "notes": notes,
            "timestamp": datetime.now(),
            "original_confidence": review_item.confidence
        })
        
        # Remove from queue
        self.review_queue.remove(review_item)
        
        logger.info(f"✅ Review {review_id} {decision} by {reviewer_id}")
        
        return {"status": "success", "decision": decision}
    
    def get_review_metrics(self) -> Dict[str, Any]:
        """Calculate review system performance metrics"""
        
        if not self.completed_reviews:
            return {"message": "No reviews completed yet"}
        
        total = len(self.completed_reviews)
        approved = sum(1 for r in self.completed_reviews if r["decision"] == "approved")
        rejected = sum(1 for r in self.completed_reviews if r["decision"] == "rejected")
        
        return {
            "total_reviews": total,
            "approval_rate": approved / total,
            "rejection_rate": rejected / total,
            "pending_reviews": len(self.review_queue),
            "auto_approval_rate": sum(1 for r in self.completed_reviews 
                                    if r["reviewer"] == "system_auto") / total
        }

# GitHub Copilot suggested convenience functions
def quick_approve(review_id: str, reviewer_id: str = "demo_user") -> Dict:
    """Quick approval function - suggested by Copilot"""
    review_system = HumanReviewSystem()
    return review_system.process_review(review_id, "approved", reviewer_id)

def quick_reject(review_id: str, reason: str, reviewer_id: str = "demo_user") -> Dict:
    """Quick rejection function - suggested by Copilot"""
    review_system = HumanReviewSystem()
    return review_system.process_review(review_id, "rejected", reviewer_id, reason)
