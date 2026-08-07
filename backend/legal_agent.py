import json
import re

import gemini_client

LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi (Devanagari script)",
}

_FALLBACK_TEXT = {
    "en": {
        "case_type": "General Legal Matter (auto-detected from keyword search)",
        "next_steps": [
            "Visit your nearest police station if this involves a criminal offence.",
            "File an FIR under the relevant section, if applicable.",
            "Consult a qualified lawyer for advice specific to your situation.",
            "Keep all evidence and documents safe.",
        ],
        "no_llm_note": "This result was generated from keyword search only, without an LLM available, so treat it as a starting point rather than a full analysis.",
        "disclaimer": "This is AI-generated information for educational purposes only, and is not a substitute for advice from a qualified lawyer.",
        "provider_down_note": "Couldn't reach {provider} ({detail}) — showing basic results instead.",
        "llm_failed_note": "LLM generation failed ({error}) — showing basic results instead.",
    },
    "hi": {
        "case_type": "सामान्य कानूनी मामला (कीवर्ड खोज से स्वतः पहचाना गया)",
        "next_steps": [
            "यदि यह आपराधिक अपराध है, तो अपने नज़दीकी पुलिस स्टेशन जाएँ।",
            "यदि लागू हो, तो संबंधित धारा के तहत FIR दर्ज कराएँ।",
            "अपनी स्थिति के अनुसार सलाह के लिए किसी योग्य वकील से सलाह लें।",
            "सभी सबूत और दस्तावेज़ सुरक्षित रखें।",
        ],
        "no_llm_note": "यह परिणाम केवल कीवर्ड खोज से तैयार किया गया है, बिना किसी LLM के, इसलिए इसे पूर्ण विश्लेषण के बजाय एक शुरुआती बिंदु मानें।",
        "disclaimer": "यह AI-जनित जानकारी केवल शैक्षिक उद्देश्यों के लिए है, और यह किसी योग्य वकील की सलाह का विकल्प नहीं है।",
        "provider_down_note": "{provider} से संपर्क नहीं हो सका ({detail}) — इसके बजाय बुनियादी परिणाम दिखाए जा रहे हैं।",
        "llm_failed_note": "LLM जनरेशन विफल रहा ({error}) — इसके बजाय बुनियादी परिणाम दिखाए जा रहे हैं।",
    },
}


def _format_context(results):
    """Turn the search results into plain text the LLM can cite from."""
    blocks = []
    for r in results:
        blocks.append(
            f"- {r['act_name']} | {r['section']} | {r['title']}\n"
            f"  {r['description']}"
        )
    return "\n".join(blocks)


def _fallback_result(query, results, language="en"):
    """Structured fallback built directly from search results, used if no
    LLM is available or its output can't be parsed — so the app always
    returns something usable in the same shape the frontend expects."""
    text = _FALLBACK_TEXT.get(language, _FALLBACK_TEXT["en"])

    sections = []
    for r in results:
        sections.append({
            "act": r.get("act_name", ""),
            "section": r.get("section", ""),
            "title": r.get("title", ""),
            "explanation": r.get("description", ""),
        })

    return {
        "case_type": text["case_type"],
        "summary": query,
        "sections": sections,
        "next_steps": list(text["next_steps"]),
        "suggestions": [text["no_llm_note"]],
        "disclaimer": text["disclaimer"],
    }


def _extract_json(text):
    """Pull a JSON object out of the model's reply, in case it wrapped it
    in ```json fences or added extra commentary around it."""
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", text, re.DOTALL)
        if brace_match:
            text = brace_match.group(0)
    return json.loads(text)


def _build_prompts(query, results, language_name):
    context = _format_context(results)

    system_prompt = (
        "You are a legal-information assistant for India. You are given a "
        "user's description of a situation and a set of retrieved legal "
        "sections (acts, section numbers, titles, descriptions). Using ONLY "
        "the provided sections as your legal grounding, respond with ONLY a "
        "single JSON object — no commentary, no markdown fences — with "
        "exactly these keys:\n"
        '- "case_type": a short label for the kind of legal matter this is '
        '(e.g. "Property Dispute", "Criminal Offence - Theft").\n'
        '- "summary": a 1-3 sentence plain-language summary of the situation.\n'
        '- "sections": a list of objects, each with "act", "section", '
        '"title", and "explanation" (explain what it means in plain '
        "language and why it's relevant). Include the IPC/BNS section "
        "number in \"section\" exactly as given in the retrieved data — "
        "keep \"act\" and \"section\" values exactly as provided, do not "
        "translate them.\n"
        '- "next_steps": a list of short, practical action strings.\n'
        '- "suggestions": a list of short, practical advice strings '
        "(e.g. what evidence to gather, precautions to take).\n"
        '- "disclaimer": one sentence stating this is AI-generated '
        "information, not legal advice.\n"
        "If the retrieved sections don't clearly apply, say so honestly in "
        "\"summary\" rather than forcing a fit, and keep \"sections\" "
        "focused on what's genuinely relevant.\n\n"
        f"IMPORTANT: Write the values of \"case_type\", \"summary\", "
        f"\"title\", \"explanation\", \"next_steps\", \"suggestions\", and "
        f"\"disclaimer\" entirely in {language_name}. Only \"act\" and "
        f"\"section\" should stay as given in the retrieved data."
    )

    user_message = (
        f"User's situation:\n{query}\n\n"
        f"Retrieved legal sections:\n{context if context else '(no matching sections found)'}"
    )

    return system_prompt, user_message


def _call_gemini(system_prompt, user_message):
    if not gemini_client.is_configured():
        raise RuntimeError("GEMINI_API_KEY is not set on the server.")
    return gemini_client.generate_json(system_prompt, user_message)


def generate_legal_response(query, results, language="en"):
    """Turn the raw search results into a structured legal analysis (case
    type, sections/IPCs, next steps, suggestions), written in the requested
    language, using Gemini. Falls back to a structured result built
    directly from the search results if Gemini isn't reachable/configured
    or its output can't be parsed, so the frontend always gets the same
    shape back."""
    if language not in LANGUAGE_NAMES:
        language = "en"

    system_prompt, user_message = _build_prompts(query, results, LANGUAGE_NAMES[language])

    try:
        raw_text = _call_gemini(system_prompt, user_message)
        parsed = _extract_json(raw_text)

        # Make sure all expected keys exist, even if the model skipped one.
        fallback = _fallback_result(query, results, language)
        for key in fallback:
            parsed.setdefault(key, fallback[key])

        return parsed

    except Exception as e:
        text = _FALLBACK_TEXT.get(language, _FALLBACK_TEXT["en"])
        result = _fallback_result(query, results, language)
        result["suggestions"].insert(0, text["llm_failed_note"].format(error=e))
        return result
