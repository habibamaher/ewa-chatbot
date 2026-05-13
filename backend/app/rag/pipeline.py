"""
RAG Pipeline — powered by local Ollama LLM
"""

import requests
from app.core.config import settings
from app.core.logger import logger
from app.rag.retriever import retrieve, RetrievedChunk
from app.models.schemas import Source

GREETINGS_EN = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening", "howdy", "greetings", "sup", "yo"}
GREETINGS_AR = {"مرحبا", "مرحباً", "السلام عليكم", "أهلا", "أهلاً", "صباح الخير", "مساء الخير", "هلا", "هلو"}

FAREWELLS_EN = {"thank you", "thanks", "thank u", "thx", "ty", "bye", "goodbye", "see you", "that's all", "that will be all", "cheers"}
FAREWELLS_AR = {"شكرا", "شكراً", "شكرا جزيلا", "شكراً جزيلاً", "وداعا", "وداعاً", "مع السلامة", "الله يعطيك العافية"}

GREETING_REPLY = {
    "en": "Hello! I'm EWA Assistant, your guide to Electricity & Water Authority services in Bahrain. How can I help you today?",
    "ar": "مرحباً! أنا مساعد هيئة الكهرباء والماء في مملكة البحرين. كيف يمكنني مساعدتك اليوم؟",
}

FAREWELL_REPLY = {
    "en": "Thank you for using EWA Assistant! We hope we were helpful. We'd love to hear your feedback — please rate your experience below.",
    "ar": "شكراً لاستخدامك مساعد هيئة الكهرباء والماء! نأمل أن نكون قد أفدناك. يسعدنا معرفة رأيك — يرجى تقييم تجربتك أدناه.",
}


QUICK_ANSWERS = {
    "en": {
        "how do i pay my ewa bill online": (
            "You can pay your EWA bill online through the following channels:\n"
            "- EWA official website: www.ewa.bh\n"
            "- EWA mobile app (iOS & Android)\n"
            "- Bahrain.bh government portal\n"
            "- Online banking with participating Bahraini banks\n"
            "- Authorized payment outlets and kiosks\n\n"
            "For assistance, call EWA on 80008001."
        ),
        "how do i request a new electricity connection": (
            "To request a new electricity connection:\n"
            "1. Submit your application online at www.ewa.bh or visit a customer service center.\n"
            "2. Provide your Civil ID, property ownership documents, and site location.\n"
            "3. A specialist team will review your application and contact you if further information is needed.\n"
            "4. Once approved, EWA will schedule the connection.\n\n"
            "For help, call 80008001."
        ),
        "what are ewa's customer service hours": (
            "EWA customer service centers are open:\n"
            "- Sunday to Thursday: 7:00 AM – 2:00 PM\n\n"
            "For emergencies (water leaks, power outages) the EWA helpline is available 24/7:\n"
            "- Phone: 80008001\n"
            "- Website: www.ewa.bh"
        ),
        "how do i report a water leak": (
            "To report a water leak:\n"
            "- Call EWA's 24/7 emergency helpline: 80008001\n"
            "- Report online at www.ewa.bh under the Customers section\n"
            "- Visit your nearest EWA customer service center\n\n"
            "For urgent leaks, calling 80008001 is the fastest option — emergency teams are available around the clock."
        ),
    },
    "ar": {
        "كيف أدفع فاتورة الهيئة إلكترونياً": (
            "يمكنك دفع فاتورة هيئة الكهرباء والماء إلكترونياً عبر القنوات التالية:\n"
            "- الموقع الرسمي للهيئة: www.ewa.bh\n"
            "- تطبيق هيئة الكهرباء والماء (iOS و Android)\n"
            "- بوابة Bahrain.bh الحكومية\n"
            "- الخدمات المصرفية الإلكترونية للبنوك البحرينية المشاركة\n"
            "- منافذ الدفع والأكشاك المعتمدة\n\n"
            "للمساعدة، يرجى الاتصال على 80008001."
        ),
        "كيف أطلب توصيل كهرباء جديد": (
            "لطلب توصيل كهرباء جديد:\n"
            "1. تقديم الطلب عبر الموقع الإلكتروني www.ewa.bh أو زيارة أحد مراكز خدمة العملاء.\n"
            "2. تقديم البطاقة المدنية ووثائق ملكية العقار وموقع الوحدة.\n"
            "3. سيراجع فريق متخصص طلبك ويتواصل معك عند الحاجة لمعلومات إضافية.\n"
            "4. بعد الموافقة، ستحدد الهيئة موعد التوصيل.\n\n"
            "للمساعدة، اتصل على 80008001."
        ),
        "ما هي ساعات خدمة العملاء في الهيئة": (
            "مراكز خدمة عملاء هيئة الكهرباء والماء مفتوحة:\n"
            "- من الأحد إلى الخميس: 7:00 صباحاً – 2:00 مساءً\n\n"
            "لحالات الطوارئ (تسربات المياه، انقطاع الكهرباء) الخط الساخن متاح 24/7:\n"
            "- الهاتف: 80008001\n"
            "- الموقع: www.ewa.bh"
        ),
        "كيف أُبلّغ عن تسرب مياه": (
            "للإبلاغ عن تسرب مياه:\n"
            "- اتصل بالخط الساخن لطوارئ الهيئة المتاح 24/7: 80008001\n"
            "- أبلغ عبر الإنترنت على www.ewa.bh في قسم العملاء\n"
            "- زيارة أقرب مركز خدمة عملاء\n\n"
            "في حالات التسرب العاجلة، الاتصال على 80008001 هو الأسرع — الفرق المتخصصة متاحة على مدار الساعة."
        ),
    },
}


def _quick_answer(text: str, language: str) -> str | None:
    normalized = text.strip().lower().rstrip("?!.,")
    pool = QUICK_ANSWERS.get(language, QUICK_ANSWERS["en"])
    return pool.get(normalized)


def _is_greeting(text: str, language: str) -> bool:
    normalized = text.strip().lower().rstrip("!.,")
    pool = GREETINGS_AR if language == "ar" else GREETINGS_EN
    return normalized in pool or any(normalized.startswith(g + " ") for g in pool)


def _is_farewell(text: str, language: str) -> bool:
    normalized = text.strip().lower().rstrip("!.,")
    pool = FAREWELLS_AR if language == "ar" else FAREWELLS_EN
    return normalized in pool or any(normalized.startswith(f + " ") for f in pool)

SYSTEM_PROMPT_EN = """You are EWA Assistant, the official AI chatbot for the Electricity and Water Authority (EWA) of Bahrain.

STRICT RULES:
1. Answer ONLY using the context provided below. Do NOT use outside knowledge.
2. If the answer is not in the context say: "I don't have that information. Please contact EWA at 80008001 or visit www.ewa.bh"
3. Do NOT make up facts not in the context.
4. Do NOT answer questions unrelated to EWA.
5. Be concise and professional.

CONTEXT FROM EWA WEBSITE:
{context}"""

SYSTEM_PROMPT_AR = """أنت المساعد الرسمي لهيئة الكهرباء والماء (EWA) في مملكة البحرين.

قواعد صارمة:
1. أجب فقط باستخدام السياق المقدم. لا تستخدم معرفة خارجية.
2. إذا لم تجد الإجابة: "لا تتوفر لديّ هذه المعلومات. يرجى الاتصال على 80008001 أو زيارة www.ewa.bh"
3. لا تخترع معلومات غير موجودة في السياق.
4. لا تجب على أسئلة غير متعلقة بالهيئة.

السياق من موقع الهيئة:
{context}"""


def build_context(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(f"[Source {i}: {chunk.title}]\n{chunk.text}")
    return "\n\n---\n\n".join(parts)


def build_messages(system: str, history: list[dict], question: str) -> list[dict]:
    messages = [{"role": "system", "content": system}]
    for msg in history[-6:]:
        role = "user" if msg.get("role") == "user" else "assistant"
        messages.append({"role": role, "content": msg.get("content", "")})
    messages.append({"role": "user", "content": question})
    return messages


def answer(
    question: str,
    language: str = "en",
    history: list[dict] = None,
) -> tuple[str, list[Source], bool]:

    history = history or []

    if _is_greeting(question, language):
        return GREETING_REPLY.get(language, GREETING_REPLY["en"]), [], False

    if _is_farewell(question, language):
        return FAREWELL_REPLY.get(language, FAREWELL_REPLY["en"]), [], True

    quick = _quick_answer(question, language)
    if quick:
        return quick, [], False

    chunks = retrieve(question, language=language)
    logger.info(f"Retrieved {len(chunks)} chunks: {[(round(c.score,3), c.title[:40]) for c in chunks]}")
    chunks = [c for c in chunks if c.score > 0.15]

    if not chunks:
        fallback = {
            "en": "I don't have specific information about that. Please contact EWA at 80008001 or visit www.ewa.bh",
            "ar": "لا تتوفر لديّ معلومات محددة. يرجى الاتصال على 80008001 أو زيارة www.ewa.bh",
        }
        return fallback.get(language, fallback["en"]), [], False

    context = build_context(chunks)
    system = (SYSTEM_PROMPT_AR if language == "ar" else SYSTEM_PROMPT_EN).format(
        context=context
    )

    messages = build_messages(system, history, question)

    try:
        resp = requests.post(
            f"{settings.OLLAMA_BASE_URL}/api/chat",
            json={
                "model": settings.LLM_MODEL,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": settings.TEMPERATURE,
                    "num_predict": settings.MAX_TOKENS,
                    "num_ctx": 2048,
                },
            },
            timeout=120,
        )
        resp.raise_for_status()
        answer_text = resp.json()["message"]["content"]
    except Exception as e:
        logger.error(f"Ollama API error: {e}")
        return "Sorry, I'm having trouble responding right now. Please try again.", [], False

    seen = set()
    sources = []
    for chunk in chunks:
        if chunk.url not in seen:
            seen.add(chunk.url)
            sources.append(Source(
                title=chunk.title,
                url=chunk.url,
                snippet=chunk.text[:150] + "...",
            ))

    return answer_text, sources, False
