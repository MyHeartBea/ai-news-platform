def split_paragraph(text:str)->list[str]:
    #把文本按换行切成段落列表,去掉每段首尾空白,丢掉空段
    result=[]
    for p in text.split("\n"):
        p=p.strip()
        if p:
            result.append(p)
    return result



def split_sentences(p:str)->list[str]:
    #按照句末标点把一段话切成句子
    pieces=[]
    current=""
    for ch in p:
        current=current+ch
        if ch in "。！？!?.":
            pieces.append(current)
            current=""
    if current:
        pieces.append(current)
    return pieces



def chunk_text(text:str,size:int=400,overlap:int=80)->list[str]:
    #把文本按段落聚合成块,每块尽量不超过size字,相邻块重叠overlap字
    #超长段落先按句号拆成句子,再和普通段落一起参与聚合
    units=[]
    for p in split_paragraph(text):
        if len(p) <= size:
            units.append(p)
        else:
            units.extend(split_sentences(p))

    chunks=[]
    current=""
    for p in units:
        if len(current)+len(p)+1 <= size:  #+1留给段间换行
            current=f"{current}\n{p}" if current else p
        else:
            if current:
                chunks.append(current)
            tail=chunks[-1][-overlap:] if chunks else ""
            current=f"{tail}\n{p}" if tail else p
    if current:
        chunks.append(current)
    return chunks

