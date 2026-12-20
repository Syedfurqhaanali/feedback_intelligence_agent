
import os
import logging

from hindsight_client import Hindsight

logger = logging.getLogger(__name__)


class HindsightMemory:

    def __init__(self):
        self.enabled = False
        self.client = None

        self.bank_id = os.getenv(
            "HINDSIGHT_BANK_ID",
            "feedback-agent"
        )

        base_url = os.getenv(
            "HINDSIGHT_BASE_URL",
            "http://localhost:8888"
        )

        api_key = os.getenv("HINDSIGHT_API_KEY") or None

        try:
            self.client = Hindsight(
                base_url=base_url,
                api_key=api_key,
                timeout=30.0
            )

            # Verify that the Hindsight server is reachable.
            self.client.get_version()

            # Create the bank. If it already exists, verify access
            # by attempting to list its memories.
            try:
                self.client.create_bank(
                    bank_id=self.bank_id,
                    name="Feedback Intelligence Agent",
                    mission=(
                        "Remember customer feedback, recurring issues, "
                        "product strengths, and changes in customer sentiment."
                    )
                )

                logger.info("Hindsight bank created: %s", self.bank_id)

            except Exception as create_error:
                logger.warning(
                    "Bank creation returned an error: %s. "
                    "Checking whether the bank already exists.",
                    create_error
                )

                self.client.list_memories(
                    bank_id=self.bank_id,
                    limit=1,
                    offset=0
                )

            self.enabled = True
            logger.info("Hindsight connected successfully.")

        except Exception:
            logger.exception("Hindsight initialization failed.")
            self.client = None
            self.enabled = False

    def remember_feedback(self, item):

        if not self.enabled or not self.client:
            logger.error("Cannot store feedback: Hindsight is disabled.")
            return False

        content = (
            f"Customer feedback ID: {item.get('id')}. "
            f"Date: {item.get('feedback_date')}. "
            f"Source: {item.get('source')}. "
            f"Customer: {item.get('customer') or 'not provided'}. "
            f"Sentiment: {item.get('sentiment')}. "
            f"Topic: {item.get('topic')}. "
            f"Urgency: {item.get('urgency')}. "
            f"Summary: {item.get('summary')}. "
            f"Original feedback: {item.get('feedback')}."
        )

        try:
            self.client.retain(
                bank_id=self.bank_id,
                content=content,
                context="Customer feedback analysis",
                metadata={
                    "feedback_id": str(item.get("id")),
                    "topic": str(item.get("topic")),
                    "sentiment": str(item.get("sentiment")),
                    "urgency": str(item.get("urgency")),
                    "feedback_date": str(item.get("feedback_date"))
                },
                retain_async=False
            )

            logger.info(
                "Feedback %s successfully submitted to Hindsight.",
                item.get("id")
            )

            return True

        except Exception:
            logger.exception(
                "Failed to store feedback %s in Hindsight.",
                item.get("id")
            )
            return False

    def recall(self, query):

        if not self.enabled or not self.client:
            logger.error("Cannot recall: Hindsight is disabled.")
            return []

        try:
            result = self.client.recall(
                bank_id=self.bank_id,
                query=query,
                budget="mid"
            )

            memories = []

            for memory in result.results:
                memory_type = getattr(memory, "type", "memory")
                memory_text = getattr(memory, "text", str(memory))

                memories.append(
                    f"[{memory_type}] {memory_text}"
                )

            logger.info(
                "Hindsight recall returned %d memories.",
                len(memories)
            )

            return memories

        except Exception:
            logger.exception("Hindsight recall failed.")
            return []

    def list_memories(self, limit=100):

        if not self.enabled or not self.client:
            logger.error("Cannot list memories: Hindsight is disabled.")
            return []

        try:
            result = self.client.list_memories(
                bank_id=self.bank_id,
                limit=limit,
                offset=0
            )

            memories = getattr(result, "items", [])

            logger.info(
                "Hindsight memory listing returned %d items.",
                len(memories)
            )

            return [str(memory) for memory in memories]

        except Exception:
            logger.exception("Failed to list Hindsight memories.")
            return []
