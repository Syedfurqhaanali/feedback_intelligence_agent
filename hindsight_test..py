from services.hindsight_service import HindsightMemory

memory = HindsightMemory()

print("Hindsight enabled:", memory.enabled)

if not memory.enabled:
    print("Hindsight connection failed. Check the logs.")
    raise SystemExit(1)

# Store a specific historical event.
test_feedback = {
    "id": "TEST-001",
    "feedback_date": "2026-12-17",
    "source": "Manual test",
    "customer": "Test Customer",
    "sentiment": "Negative",
    "topic": "Payment",
    "urgency": "High",
    "summary": "Payment deducted but order failed.",
    "feedback": "Money was deducted from my account but my order was not placed."
}

stored = memory.remember_feedback(test_feedback)
print("\nMemory stored:", stored)

# Search for the historical event.
results = memory.recall(
    "payment deducted but order failed"
)

print("\nRecalled memories:")

for result in results:
    print(result)

# Check the bank's memory listing.
print("\nMemory listing:")

for result in memory.list_memories():
    print(result)