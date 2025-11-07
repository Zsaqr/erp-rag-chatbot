from typing import Dict, List
from app.vector_store import vector_store

class ERPChatbot:
    """RAG-powered chatbot using real document retrieval"""
    
    def __init__(self):
        self.conversation_history = []
    
    def chat(self, question: str) -> Dict:
        """Process question using RAG pipeline"""
        
        try:
            # Step 1: Retrieve relevant documents
            retrieved_docs = vector_store.search(question, top_k=3)
            
            # Step 2: Check if we found relevant information
            if not retrieved_docs or len(retrieved_docs) == 0:
                return self._fallback_response(question)
            
            # Step 3: Calculate confidence based on top score
            confidence = retrieved_docs[0]['score'] if retrieved_docs else 0.5
            
            # Step 4: Build context from retrieved documents
            context = "\n\n".join([doc['content'] for doc in retrieved_docs])
            
            # Step 5: Generate answer using retrieved context
            answer = self._generate_answer(question, context, retrieved_docs)
            
            # Step 6: Format sources
            sources = self._format_sources(retrieved_docs)
            
            # Step 7: Detect workflow triggers
            workflow = self._detect_workflow(question)
            
            return {
                "answer": answer,
                "sources": sources,
                "confidence": round(confidence, 2),
                "workflow_trigger": workflow
            }
            
        except Exception as e:
            return {
                "answer": f"Error processing query: {str(e)}",
                "sources": [],
                "confidence": 0.0,
                "workflow_trigger": None
            }
    
    def _generate_answer(self, question: str, context: str, docs: List[Dict]) -> str:
        """Generate answer based on retrieved context"""
        
        # Simple answer generation based on context
        # In production, this would use GPT-4, but we're using rule-based for demo
        
        question_lower = question.lower()
        
        # Check what's in the context
        context_lower = context.lower()
        
        if "leave" in question_lower or "vacation" in question_lower:
            if "apply" in question_lower or "request" in question_lower:
                answer = f"""Based on the retrieved policy documents:

{context[:300]}...

To apply for leave, you need to submit your request through the ERP system at least 14 days in advance. Would you like me to open the leave request form?"""
            else:
                answer = f"""Based on company policy:

{context[:400]}

The specific details are outlined in the policy documents cited below."""
        
        elif "expense" in question_lower or "claim" in question_lower:
            answer = f"""According to the finance procedures:

{context[:400]}

Please ensure you have all receipts ready when submitting your claim."""
        
        else:
            # Generic response using context
            answer = f"""Based on the available documentation:

{context[:500]}

Please refer to the source documents below for complete details."""
        
        return answer
    
    def _format_sources(self, docs: List[Dict]) -> List[Dict]:
        """Format sources for response"""
        sources = []
        
        for doc in docs:
            sources.append({
                "source": doc['metadata'].get('source', 'Unknown'),
                "content": doc['content'][:200] + "..." if len(doc['content']) > 200 else doc['content'],
                "score": round(doc['score'], 2)
            })
        
        return sources
    
    def _detect_workflow(self, question: str) -> str:
        """Detect if question requires workflow trigger"""
        question_lower = question.lower()
        
        if ("apply" in question_lower or "request" in question_lower or "want" in question_lower):
            if "leave" in question_lower or "vacation" in question_lower:
                return "leave_request"
            elif "expense" in question_lower or "claim" in question_lower:
                return "expense_approval"
        
        return None
    
    def _fallback_response(self, question: str) -> Dict:
        """Fallback when no documents found"""
        return {
            "answer": f"""I couldn't find specific information about "{question}" in the uploaded documents.

This could mean:
- The information hasn't been uploaded yet
- Try rephrasing your question
- Upload relevant policy documents using the /upload endpoint

Available topics based on uploaded documents: Check /documents endpoint to see what's available.""",
            "sources": [],
            "confidence": 0.3,
            "workflow_trigger": None
        }

def _generate_answer(self, question: str, context: str, docs: List[Dict]) -> str:
    """Generate better answers using context"""
    
    # Extract key information from context
    lines = context.split('\n')
    relevant_lines = [line.strip() for line in lines if line.strip()]
    
    # Build structured answer
    answer_parts = []
    
    # Add direct answer from context
    if len(relevant_lines) > 0:
        answer_parts.append("Based on company documents:\n")
        answer_parts.append(relevant_lines[0])
    
    # Add additional details
    if len(relevant_lines) > 1:
        answer_parts.append("\n\nAdditional details:")
        for line in relevant_lines[1:3]:  # Top 2 additional lines
            answer_parts.append(f"• {line}")
    
    # Add source reference
    if docs:
        sources = list(set([doc['metadata'].get('source', 'Unknown') for doc in docs]))
        answer_parts.append(f"\n\n📚 Source: {', '.join(sources)}")
    
    return '\n'.join(answer_parts)

chatbot = ERPChatbot()