from app.chatbot import chatbot
from app.vector_store import vector_store

# Test questions
test_questions = [
    "How many annual leave days am I entitled to?",
    "What is the sick leave policy?",
    "I want to apply for leave",
    "How do I submit an expense claim?"
]

print("🧪 Testing RAG Chatbot...\n")
print(f"📊 Vector Store Stats: {vector_store.get_stats()}\n")

for i, question in enumerate(test_questions, 1):
    print(f"\n{'='*60}")
    print(f"Test {i}: {question}")
    print('='*60)
    
    response = chatbot.chat(question)
    
    print(f"\n📝 Answer:")
    answer_preview = response['answer'][:300]
    print(answer_preview + "..." if len(response['answer']) > 300 else answer_preview)
    
    print(f"\n🎯 Confidence: {response['confidence']}")
    print(f"📚 Sources Found: {len(response['sources'])}")
    
    if response['sources']:
        print("\nTop Source:")
        print(f"  - {response['sources'][0]['source']}")
        print(f"  - Score: {response['sources'][0]['score']}")
    
    if response['workflow_trigger']:
        print(f"\n🚀 Workflow Triggered: {response['workflow_trigger']}")

print("\n\n✅ Testing complete!")