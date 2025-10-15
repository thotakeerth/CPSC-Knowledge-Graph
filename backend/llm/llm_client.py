#!/usr/bin/env python3
"""
LLM Client for Knowledge Graph Entity Extraction
Supports Azure OpenAI GPT-5 and other LLM providers
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from openai import AzureOpenAI
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class LLMConfig:
    """Configuration for LLM client"""

    # Azure OpenAI settings
    azure_endpoint: str
    azure_api_key: str
    azure_api_version: str = "2024-02-15-preview"
    azure_deployment_name: str = "gpt-5"  # Your GPT-5 deployment name

    # Generation parameters
    temperature: float = 0.1
    max_tokens: int = 4000
    top_p: float = 0.95

    # Retry settings
    max_retries: int = 3
    timeout: int = 60


class LLMClient:
    """Client for interacting with Azure OpenAI GPT-5"""

    def __init__(self, config: Optional[LLMConfig] = None):
        """
        Initialize LLM client

        Args:
            config: LLM configuration. If None, loads from environment variables
        """
        self.config = config or self._load_config_from_env()
        self.client = self._initialize_client()

    def _load_config_from_env(self) -> LLMConfig:
        """Load configuration from environment variables"""
        return LLMConfig(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT", ""),
            azure_api_key=os.getenv("AZURE_OPENAI_API_KEY", ""),
            azure_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
            azure_deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-5"),
            temperature=float(os.getenv("LLM_TEMPERATURE", "0.1")),
            max_tokens=int(os.getenv("LLM_MAX_TOKENS", "4000"))
        )

    def _initialize_client(self) -> AzureOpenAI:
        """Initialize Azure OpenAI client"""
        if not self.config.azure_api_key or not self.config.azure_endpoint:
            logger.warning("Azure OpenAI credentials not configured")
            return None

        try:
            client = AzureOpenAI(
                api_key=self.config.azure_api_key,
                api_version=self.config.azure_api_version,
                azure_endpoint=self.config.azure_endpoint
            )
            logger.info("✅ Azure OpenAI client initialized")
            return client
        except Exception as e:
            logger.error(f"❌ Failed to initialize Azure OpenAI client: {e}")
            return None

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def generate(self, prompt: str, system_message: str = None) -> str:
        """
        Generate text using Azure OpenAI GPT-5

        Args:
            prompt: User prompt
            system_message: System message for context

        Returns:
            Generated text
        """
        if not self.client:
            raise ValueError("LLM client not initialized. Please configure Azure OpenAI credentials.")

        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})

        try:
            response = self.client.chat.completions.create(
                model=self.config.azure_deployment_name,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                top_p=self.config.top_p
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"❌ Generation failed: {e}")
            raise

    def generate_json(self, prompt: str, system_message: str = None) -> Dict[str, Any]:
        """
        Generate structured JSON response using Azure OpenAI

        Args:
            prompt: User prompt
            system_message: System message for context

        Returns:
            Parsed JSON dictionary
        """
        full_system_message = (system_message or "") + "\n\nYou must respond with valid JSON only."

        response_text = self.generate(prompt, full_system_message)

        # Extract JSON from response (handle markdown code blocks)
        response_text = response_text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]

        try:
            return json.loads(response_text.strip())
        except json.JSONDecodeError as e:
            logger.error(f"❌ Failed to parse JSON response: {e}")
            logger.error(f"Response text: {response_text[:500]}")
            raise

    async def generate_async(self, prompt: str, system_message: str = None) -> str:
        """Async version of generate"""
        return await asyncio.to_thread(self.generate, prompt, system_message)

    async def generate_batch(self, prompts: List[str], system_message: str = None) -> List[str]:
        """
        Generate responses for multiple prompts in parallel

        Args:
            prompts: List of prompts
            system_message: System message for all prompts

        Returns:
            List of generated responses
        """
        tasks = [self.generate_async(prompt, system_message) for prompt in prompts]
        return await asyncio.gather(*tasks)


class EntityExtractor:
    """Extract entities and relationships from text using LLM"""

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def extract_entities(self, text: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Extract entities from text using LLM

        Args:
            text: Input text
            context: Additional context (e.g., document metadata)

        Returns:
            List of extracted entities
        """
        system_message = """You are an expert at extracting entities from regulatory text.
Extract key entities including:
- Regulations and sections
- Requirements and prohibitions
- Products and product categories
- Hazards and safety concerns
- Standards and testing methods
- Organizations and authorities

Return your response as a JSON array of entities, where each entity has:
- "name": The entity name
- "type": Entity type (regulation, section, requirement, product, hazard, standard, organization, concept)
- "description": Brief description
- "properties": Additional properties as a dictionary

Example:
[
  {
    "name": "Flammability Test",
    "type": "standard",
    "description": "Test method for determining flammability of materials",
    "properties": {"standard_number": "16 CFR 1610"}
  }
]"""

        prompt = f"""Extract entities from the following regulatory text:

{text}

"""
        if context:
            prompt += f"\nContext: {json.dumps(context, indent=2)}\n"

        prompt += "\nProvide entities as a JSON array:"

        try:
            result = self.llm.generate_json(prompt, system_message)

            # Handle both array and dict responses
            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and "entities" in result:
                return result["entities"]
            else:
                logger.warning(f"Unexpected result format: {type(result)}")
                return []

        except Exception as e:
            logger.error(f"❌ Entity extraction failed: {e}")
            return []

    def extract_relationships(self, text: str, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract relationships between entities using LLM

        Args:
            text: Input text
            entities: Previously extracted entities

        Returns:
            List of relationships
        """
        system_message = """You are an expert at identifying relationships in regulatory text.
Identify relationships between entities such as:
- contains, part_of (hierarchical)
- similar_to, related_to, references (semantic)
- requires, prohibits, regulates, applies_to (compliance)
- supersedes, amends (temporal)
- causes, mitigates (causal)

Return your response as a JSON array of relationships, where each has:
- "source": Source entity name
- "target": Target entity name
- "type": Relationship type
- "confidence": Confidence score (0-1)
- "context": Brief explanation

Example:
[
  {
    "source": "Section 1610",
    "target": "Flammability Test",
    "type": "requires",
    "confidence": 0.95,
    "context": "Section 1610 requires compliance with the Flammability Test standard"
  }
]"""

        entity_list = "\n".join([f"- {e['name']} ({e['type']})" for e in entities])

        prompt = f"""Given these entities:
{entity_list}

And this regulatory text:
{text}

Identify relationships between the entities. Provide relationships as a JSON array:"""

        try:
            result = self.llm.generate_json(prompt, system_message)

            # Handle both array and dict responses
            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and "relationships" in result:
                return result["relationships"]
            else:
                logger.warning(f"Unexpected result format: {type(result)}")
                return []

        except Exception as e:
            logger.error(f"❌ Relationship extraction failed: {e}")
            return []

    def generate_summary(self, text: str, max_length: int = 200) -> str:
        """
        Generate a summary of the text

        Args:
            text: Input text
            max_length: Maximum summary length in words

        Returns:
            Summary text
        """
        system_message = f"""You are an expert at summarizing regulatory text.
Create a clear, concise summary that captures the key points.
Maximum length: {max_length} words."""

        prompt = f"""Summarize the following regulatory text:

{text}

Summary:"""

        try:
            return self.llm.generate(prompt, system_message)
        except Exception as e:
            logger.error(f"❌ Summary generation failed: {e}")
            return ""


if __name__ == "__main__":
    # Test the LLM client
    print("🧪 Testing LLM Client...")

    # Check if credentials are configured
    if not os.getenv("AZURE_OPENAI_API_KEY"):
        print("⚠️  Azure OpenAI credentials not configured")
        print("   Set AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT in .env file")
    else:
        try:
            # Initialize client
            client = LLMClient()

            # Test generation
            response = client.generate("What is a knowledge graph?")
            print(f"✅ Generation test passed: {response[:100]}...")

            # Test entity extraction
            extractor = EntityExtractor(client)
            test_text = """Section 1610 establishes flammability standards for clothing textiles.
            All manufacturers must comply with the flammability test requirements."""

            entities = extractor.extract_entities(test_text)
            print(f"✅ Entity extraction test: Found {len(entities)} entities")

        except Exception as e:
            print(f"❌ Test failed: {e}")
