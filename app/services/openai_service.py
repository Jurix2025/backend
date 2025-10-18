import os
import json
import httpx
from openai import OpenAI
from ..schemas import AnalysisResult, LegalCompliance


class OpenAIService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable is not set")

        http_client = httpx.Client(
            timeout=60.0,
            follow_redirects=True
        )

        self.client = OpenAI(
            api_key=self.api_key,
            http_client=http_client
        )

    def analyze_document(self, document_text: str, language: str = "en") -> AnalysisResult:
        """
        Analyze document using OpenAI GPT model.

        Args:
            document_text: The extracted text from the document
            language: Language code for the response (e.g., 'en', 'uz')

        Returns:
            AnalysisResult with structured analysis including legal compliance

        Raises:
            Exception: If OpenAI API call fails or JSON parsing fails
        """
        prompt = f"""
You are a legal and financial expert.
Analyze this document in a way that an average person can easily understand.
Your goal is to summarize, extract key details, detect risks, give recommendations, and check for legal compliance.

Include the following sections:
1. "summary" — short and simple explanation of what this document is about.
2. "parties" — list of parties involved.
3. "key_terms" — important terms or conditions.
4. "risks" — potentially risky or unclear parts.
5. "recommendations" — helpful advice for the reader.
6. "legal_compliance" — analyze whether there are any legal violations in the document.
   - If you detect a violation, explain which law or regulation might be broken and why.
   - If everything seems fine, return: "No legal violations detected" or "Legal compliance: OK".

IMPORTANT RULES:
- Return valid JSON only (no extra text or explanations).
- Each field must contain simple strings or arrays of strings.
- Do NOT include nested objects or extra commentary.
- Keep the text simple and easy to understand.
- Write the response in {language}.

The response must follow this EXACT JSON structure:
{{
  "summary": "brief and simple summary here",
  "parties": ["Party Name 1", "Party Name 2"],
  "key_terms": ["Term 1: description", "Term 2: description"],
  "risks": ["Risk 1 description", "Risk 2 description"],
  "recommendations": ["Recommendation 1", "Recommendation 2"],
  "legal_compliance": {{
   }}
}}

Document text:
{document_text}
"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a legal and financial expert. Always respond with valid JSON only, no extra commentary."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            result_text = response.choices[0].message.content
            result_json = json.loads(result_text)

            legal_compliance_data = result_json.get("legal_compliance", {
                "status": "unknown",
                "details": "Not specified"
            })

            legal_compliance = LegalCompliance(
                status=legal_compliance_data.get("status", "unknown"),
                details=legal_compliance_data.get("details", "Not specified")
            )

            return AnalysisResult(
                summary=result_json.get("summary", ""),
                parties=result_json.get("parties", []),
                key_terms=result_json.get("key_terms", []),
                risks=result_json.get("risks", []),
                recommendations=result_json.get("recommendations", []),
                legal_compliance=legal_compliance
            )

        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse OpenAI response as JSON: {str(e)}")
        except Exception as e:
            raise Exception(f"OpenAI API call failed: {str(e)}")
