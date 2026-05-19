from app.core.config import settings
from app.rag.embeddings import tokenize


class AnswerGenerator:
    def generate(self, question: str, contexts: list[dict[str, object]]) -> str:
        if not contexts:
            return "未在知识库中检索到足够相关的内容，无法基于当前文档回答该问题。"
        if settings.llm_provider.lower() == "openai":
            return self._generate_with_openai(question, contexts)
        return self._generate_extractive(question, contexts)

    def _generate_extractive(self, question: str, contexts: list[dict[str, object]]) -> str:
        question_tokens = set(tokenize(question))
        candidates: list[tuple[int, str]] = []
        for context in contexts:
            for sentence in self._split_sentences(str(context["content"])):
                tokens = set(tokenize(sentence))
                overlap = len(question_tokens & tokens)
                candidates.append((overlap, sentence))
        candidates.sort(key=lambda item: item[0], reverse=True)
        selected = [sentence for score, sentence in candidates[:3] if score > 0]
        if not selected:
            selected = [str(contexts[0]["content"])[:300]]
        answer = " ".join(selected).strip()
        if len(answer) > 500:
            answer = answer[:500].rstrip() + "..."
        return f"根据知识库资料：{answer}"

    def _generate_with_openai(self, question: str, contexts: list[dict[str, object]]) -> str:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")

        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url or None)
        context_text = "\n\n".join(
            f"[{idx}] 来源：{item['source']} 页码：{item.get('page')}\n{item['content']}"
            for idx, item in enumerate(contexts, start=1)
        )
        prompt = (
            "你是企业知识库问答助手。请只基于给定上下文回答问题；"
            "如果上下文不足以回答，请明确说明不知道。回答应简洁，并保留可追溯依据。\n\n"
            f"上下文：\n{context_text}\n\n问题：{question}"
        )
        response = client.chat.completions.create(
            model=settings.openai_chat_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""

    def _split_sentences(self, text: str) -> list[str]:
        normalized = text.replace("\n", " ")
        separators = ["。", "！", "？", ".", "!", "?"]
        sentences: list[str] = []
        current = ""
        for char in normalized:
            current += char
            if char in separators:
                if current.strip():
                    sentences.append(current.strip())
                current = ""
        if current.strip():
            sentences.append(current.strip())
        return sentences
