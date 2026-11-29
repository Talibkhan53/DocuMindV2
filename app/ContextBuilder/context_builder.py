class ContextBuilder:
    def build(self, hits: list[dict]) -> str:
        parts = []
        for hit in hits:
            parts.append(f"[{hit['file_name']}, part {hit['chunk_index'] + 1}]\n{hit['text']}")
        return "\n---\n".join(parts)