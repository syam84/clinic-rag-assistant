import re

def chunk_text(text:str,chunk_size:int,overlap_sentences:int = 0)->list[str]:
    print(f"Chunk Size: {chunk_size} and Overlap: {overlap_sentences}")
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    
    if overlap_sentences < 0 :
        raise ValueError("overlap must be greater or equal to 0")

    chunks:list[str] = []
    current: list[str] = []
    sentences = re.split(r"(?<=[.!?])\s+",text)
    for sentence in sentences:
        if not sentence.strip():
            continue
        sentence_word_count = len(sentence.split())
        current_word_count = sum(len(sentence.split()) for sentence in current)
        if current_word_count + sentence_word_count <= chunk_size or len(current) == 0:
            current.append(sentence)
        else:
            chunks.append(" ".join(current))
            if(len(current)>1 and overlap_sentences>0):
                current = current[-overlap_sentences:]
            else:
                current = []

            current.append(sentence)
    if current:
        chunks.append(" ".join(current))
    return chunks