"""
GeminiService — wraps google-generativeai for:
  1. Cell image interpretation  (multimodal)
  2. Clinical report generation (text + optional image)
  3. General malaria Q&A        (text only)

Install:  pip install google-generativeai
Docs:     https://ai.google.dev/gemini-api/docs
"""

from __future__ import annotations

import base64
import textwrap
from typing import Optional

try:
    import google.generativeai as genai
    from google.generativeai.types import HarmCategory, HarmBlockThreshold
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False


# ── Safety settings (medical context — allow clinical discussion) ─────────────
_SAFETY = {
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
} if GENAI_AVAILABLE else {}


class GeminiService:
    """
    Thin wrapper around the Gemini API for malaria-focused analysis.

    Parameters
    ----------
    api_key : str
        Your Gemini API key (GEMINI_API_KEY env var).
    model : str
        Gemini model string, e.g. "gemini-1.5-flash" or "gemini-1.5-pro".
    """

    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        self.model_name = model
        self.available = GENAI_AVAILABLE and bool(api_key)

        if self.available:
            genai.configure(api_key=api_key)
            self._model = genai.GenerativeModel(
                model_name=model,
                safety_settings=_SAFETY,
                generation_config=genai.GenerationConfig(
                    temperature=0.3,          # keep medical output grounded
                    max_output_tokens=1024,
                ),
            )
        else:
            self._model = None

    # ── Public API ────────────────────────────────────────────────────────────

    def interpret_cell_image(
        self,
        image_b64: str,
        prediction: dict,
    ) -> dict:
        """
        Uses Gemini Vision to interpret a microscopic cell image alongside
        the CNN prediction. Returns a structured interpretation dict.

        Parameters
        ----------
        image_b64 : str
            Base-64 encoded JPEG/PNG of the 224×224 preprocessed cell.
        prediction : dict
            Output from MalariaPredictor.predict() — must include
            'label', 'confidence', 'parasitized_prob', 'uninfected_prob'.
        """
        if not self.available:
            return self._fallback_interpretation(prediction)

        label = prediction.get("label", "Unknown")
        confidence = prediction.get("confidence", 0.0)

        prompt = textwrap.dedent(f"""
            You are an expert malaria pathologist reviewing a Giemsa-stained
            blood smear image. A deep learning model (EfficientNetB0) has
            classified this cell as **{label}** with {confidence:.1f}% confidence.

            Examine the image and provide a concise structured response in
            **exactly** this JSON format (no markdown fences):

            {{
              "visual_findings": "<2-3 sentences describing what you observe in the cell>",
              "parasite_stage": "<ring form / trophozoite / schizont / gametocyte / none>",
              "model_agreement": "<agree | disagree | uncertain>",
              "clinical_urgency": "<immediate | monitor | routine | none>",
              "recommended_action": "<one-line clinical recommendation>",
              "confidence_assessment": "<brief note on prediction reliability>"
            }}

            Be concise. Do not include any text outside the JSON object.
        """).strip()

        try:
            image_part = {
                "mime_type": "image/jpeg",
                "data": image_b64,
            }
            response = self._model.generate_content([prompt, image_part])
            text = response.text.strip()
            # Strip accidental markdown fences
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]

            import json
            return json.loads(text)

        except Exception as exc:
            return {
                "visual_findings": f"Gemini analysis unavailable: {exc}",
                "parasite_stage": "unknown",
                "model_agreement": "uncertain",
                "clinical_urgency": "monitor",
                "recommended_action": "Consult a pathologist for confirmation.",
                "confidence_assessment": "Manual review recommended.",
            }

    def generate_clinical_report(
        self,
        prediction: dict,
        scenario: str = "hospital",
        image_b64: Optional[str] = None,
    ) -> dict:
        """
        Generates a detailed clinical / research report tailored to the
        deployment scenario (rural | hospital | research).
        """
        if not self.available:
            return self._fallback_report(prediction, scenario)

        scenario_ctx = {
            "rural": "a rural community health clinic with limited laboratory resources",
            "hospital": "a district hospital with standard diagnostic facilities",
            "research": "a malaria research laboratory requiring high-precision data",
        }.get(scenario, "a hospital")

        label = prediction.get("label", "Unknown")
        conf = prediction.get("confidence", 0.0)
        p_prob = prediction.get("parasitized_prob", 0.0)
        u_prob = prediction.get("uninfected_prob", 0.0)

        prompt = textwrap.dedent(f"""
            You are a senior infectious disease specialist generating a clinical
            report for {scenario_ctx}.

            **CNN Model Output:**
            - Classification: {label}
            - Confidence: {conf:.1f}%
            - P(Parasitized): {p_prob:.3f}
            - P(Uninfected): {u_prob:.3f}
            - Model: EfficientNetB0 (Accuracy 97.8%, AUC 0.998)

            Produce a structured report as JSON (no markdown fences):

            {{
              "executive_summary": "<2 sentences for the attending physician>",
              "diagnosis": "<definitive | probable | rule-out | negative>",
              "species_suspicion": "<P. falciparum | P. vivax | P. malariae | indeterminate | none>",
              "treatment_protocol": "<recommended first-line treatment or 'None required'>",
              "follow_up": "<recommended follow-up steps>",
              "epidemiological_note": "<brief note relevant to the scenario>",
              "limitations": "<known model/image limitations to flag>",
              "report_confidence": "<high | medium | low>"
            }}
        """).strip()

        parts: list = [prompt]
        if image_b64:
            parts.append({"mime_type": "image/jpeg", "data": image_b64})

        try:
            response = self._model.generate_content(parts)
            text = response.text.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            import json
            return json.loads(text)
        except Exception as exc:
            return self._fallback_report(prediction, scenario, error=str(exc))

    def answer_question(self, question: str, context: str = "") -> str:
        """
        Answers a free-form question about malaria, the detection system,
        or deep learning methodology using Gemini.
        """
        if not self.available:
            return (
                "Gemini is not configured. Set GEMINI_API_KEY in your .env file "
                "and install google-generativeai (pip install google-generativeai)."
            )

        system = textwrap.dedent("""
            You are MalariaNet AI, an expert assistant for a deep learning malaria
            detection system. You answer questions about:
            - Malaria biology, diagnosis, and treatment
            - The MalariaNet CNN models (Custom CNN, MobileNetV2, EfficientNetB0)
            - Image preprocessing and deep learning methodology
            - Clinical deployment and interpretation of results
            Keep answers concise, accurate, and medically responsible.
            Always remind users that AI predictions should be confirmed by a clinician.
        """).strip()

        full_prompt = f"{system}\n\nContext: {context}\n\nQuestion: {question}" if context else f"{system}\n\nQuestion: {question}"

        try:
            response = self._model.generate_content(full_prompt)
            return response.text.strip()
        except Exception as exc:
            return f"Unable to get response from Gemini: {exc}"

    # ── Fallbacks (when Gemini is not configured) ─────────────────────────────

    @staticmethod
    def _fallback_interpretation(prediction: dict) -> dict:
        label = prediction.get("label", "Unknown")
        is_p = label == "Parasitized"
        return {
            "visual_findings": "Gemini Vision not configured. CNN model prediction shown above.",
            "parasite_stage": "ring form / trophozoite" if is_p else "none",
            "model_agreement": "agree",
            "clinical_urgency": "immediate" if is_p else "none",
            "recommended_action": "Begin anti-malarial treatment protocol." if is_p else "No treatment required; monitor patient.",
            "confidence_assessment": "Set GEMINI_API_KEY for AI-powered visual analysis.",
        }

    @staticmethod
    def _fallback_report(prediction: dict, scenario: str, error: str = "") -> dict:
        label = prediction.get("label", "Unknown")
        is_p = label == "Parasitized"
        return {
            "executive_summary": f"CNN model classified cell as {label}. Gemini report unavailable{': ' + error if error else ''}.",
            "diagnosis": "probable" if is_p else "negative",
            "species_suspicion": "P. falciparum" if is_p else "none",
            "treatment_protocol": "Artemisinin-based combination therapy (ACT)" if is_p else "None required",
            "follow_up": "Repeat smear in 24 hours; notify district health officer." if is_p else "Routine follow-up.",
            "epidemiological_note": f"Deployment scenario: {scenario}.",
            "limitations": "Set GEMINI_API_KEY for full AI-powered clinical reports.",
            "report_confidence": "medium",
        }
