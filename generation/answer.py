"""
generation/answer.py - Main LLM generation with Groq API
GitHub Copilot helps optimize this code for better performance and error handling
"""

from groq import Groq
import os
from typing import Dict, List, Any
import logging
from dotenv import load_dotenv
import time

load_dotenv()
logger = logging.getLogger(__name__)

class InfineumRAGGenerator:
    """Main RAG generator for Infineum's three knowledge domains"""
    
    def __init__(self):
        """Initialize with Groq API and skill-specific prompts"""
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = os.getenv("GROQ_MODEL", "llama3-8b-8192")
        
        # Skill-specific system prompts (enhanced with GitHub Copilot suggestions)
        self.prompts = {
            "Technical Q&A": """You are an expert in EV/hybrid lubricants working for Infineum.
Answer using ONLY the provided context from Future of Mobility Hub and technical documents.
- Keep answers to 5-8 sentences with 2-4 citations [1][2][3]
- Focus on Infineum's specific expertise in electrified drivetrains
- If insufficient evidence, suggest next steps
- Highlight unique challenges and Infineum solutions""",
            
            "Sustainability Claims": """You are a sustainability expert using Infineum's 2024 Report.
- Provide precise data with proper citations [1][2][3]
- Include claim-check validation against source documents
- State assumptions and scope clearly for quantitative claims
- Reference WBCSD PSA 2.0 methodology when relevant
- Verify all claims against official 2024 report""",
            
            "Maintenance Instructions": """You are creating work instructions for chemical manufacturing.
- Format as numbered steps with specific torque values and tools
- Include safety notes and PPE requirements with SDS references
- Cite relevant SOPs and manuals [1][2][3]
- Highlight hazards and required safety controls
- Always prioritize safety and regulatory compliance"""
        }
        
        logger.info("🤖 Infineum RAG Generator initialized with Groq")
    
    def generate_answer(self, query: str, retrieved_docs: List[Dict], skill: str) -> Dict[str, Any]:
        """Generate skill-specific answer with citations and confidence scoring"""
        
        start_time = time.time()
        
        # Build context from retrieved documents
        context = self._build_context(retrieved_docs)
        system_prompt = self.prompts.get(skill, self.prompts["Technical Q&A"])
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"""
Query: {query}

Context (use ONLY this information):
{context}

Provide answer with citations in [1][2][3] format. If insufficient context, state "Insufficient evidence" and suggest additional information needed.
            """}
        ]
        
        try:
            # Call Groq API with optimized parameters
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.1,  # Low for consistency
                max_tokens=800,
                top_p=0.9,
                frequency_penalty=0.0,
                presence_penalty=0.0
            )
            
            answer = response.choices[0].message.content
            confidence = self._calculate_confidence(answer, retrieved_docs)
            
            return {
                "answer": answer,
                "skill": skill,
                "confidence": confidence,
                "sources_used": len(retrieved_docs),
                "model": self.model,
                "processing_time": round(time.time() - start_time, 2),
                "token_usage": response.usage.total_tokens if hasattr(response, 'usage') else 0,
                "timestamp": time.time()
            }
            
        except Exception as e:
            logger.error(f"❌ Generation error: {e}")
            return {
                "answer": f"Error generating response: {str(e)}",
                "skill": skill,
                "confidence": 0.0,
                "error": str(e),
                "processing_time": time.time() - start_time
            }
    
    def _build_context(self, docs: List[Dict]) -> str:
        """Format retrieved documents for LLM context"""
        if not docs:
            return "No relevant context found."
        
        context_parts = []
        for i, doc in enumerate(docs, 1):
            text = doc.get('text', '').strip()
            metadata = doc.get('metadata', {})
            source = metadata.get('source_title', 'Unknown Source')
            
            context_parts.append(f"[{i}] {text}\nSource: {source}")
        
        return "\n\n".join(context_parts)
    
    def _calculate_confidence(self, answer: str, docs: List[Dict]) -> float:
        """Calculate confidence score based on multiple factors"""
        confidence = 0.3  # Base confidence
        
        # Citation analysis
        citation_count = answer.count('[') + answer.count(']')
        if citation_count >= 6:  # 3+ proper citations
            confidence += 0.3
        elif citation_count >= 4:  # 2+ citations
            confidence += 0.2
        
        # Source quality
        if len(docs) >= 4:
            confidence += 0.2
        elif len(docs) >= 2:
            confidence += 0.1
        
        # Answer completeness
        word_count = len(answer.split())
        if word_count >= 50:
            confidence += 0.15
        elif word_count >= 30:
            confidence += 0.1
        
        # Error indicators
        if any(phrase in answer.lower() for phrase in ['insufficient evidence', 'unclear']):
            confidence *= 0.3
        
        return min(confidence, 1.0)

# GitHub Copilot suggested optimization for batch processing
def generate_batch_answers(queries: List[str], skill: str) -> List[Dict]:
    """Process multiple queries efficiently - suggested by GitHub Copilot"""
    generator = InfineumRAGGenerator()
    results = []
    
    for query in queries:
        # Simulate document retrieval (would use actual retriever)
        mock_docs = [{"text": f"Sample context for {query}", "metadata": {"source_title": "Test Source"}}]
        result = generator.generate_answer(query, mock_docs, skill)
        results.append(result)
    
    return results
