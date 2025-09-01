# connectors/copilot_endpoints.py
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/copilot/technical-qa', methods=['POST'])
def technical_qa_endpoint():
    """Endpoint for Microsoft Copilot Studio - Technical Q&A"""
    data = request.json
    query = data.get('query', '')
    
    # Use RAG system
    generator = InfineumRAGGenerator()
    mock_sources = [{"text": "Technical context", "metadata": {"source_title": "Mobility Hub"}}]
    
    result = generator.generate_answer(query, mock_sources, "Technical Q&A")
    
    return jsonify({
        "answer": result["answer"],
        "confidence": result["confidence"],
        "sources": [{"title": s["metadata"]["source_title"]} for s in mock_sources],
        "copilot_integration": "active"
    })

@app.route('/copilot/sustainability', methods=['POST'])
def sustainability_endpoint():
    """Endpoint for Microsoft Copilot Studio - Sustainability"""
    data = request.json
    query = data.get('query', '')
    
    generator = InfineumRAGGenerator()
    mock_sources = [{"text": "Sustainability context", "metadata": {"source_title": "2024 Report"}}]
    
    result = generator.generate_answer(query, mock_sources, "Sustainability Claims")
    
    return jsonify({
        "answer": result["answer"],
        "claim_verification": "verified" if result["confidence"] > 0.8 else "needs_review",
        "confidence": result["confidence"],
        "copilot_integration": "active"
    })

if __name__ == "__main__":
    print("🚀 Starting Copilot Studio API endpoints...")
    app.run(host='0.0.0.0', port=5000, debug=True)
