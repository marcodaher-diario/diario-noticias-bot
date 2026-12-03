    palavras_titulo = re.findall(
        r'\b[a-zà-ÿ]{4,}\b',
        titulo.lower()
    )

    conteudo = f"{titulo} {texto[:200]}"

    palavras_texto = re.findall(
        r'\b[a-zà-ÿ]{4,}\b',
        conteudo.lower()
    )

    texto_total = conteudo.lower()

    tags = []

    for p in palavras_titulo:

        if p not in stopwords and p.capitalize() not in tags:
            tags.append(p.capitalize())

    for p in palavras_texto:

        if p not in stopwords and p.capitalize() not in tags:
            tags.append(p.capitalize())

    for chave, entidade in entidades.items():

        if chave in texto_total and entidade not in tags:
            tags.append(entidade)

    for chave, nome in pessoas.items():

        if chave in texto_total and nome not in tags:
            tags.append(nome)

    for cluster, palavras in clusters.items():

        for palavra in palavras:

            if palavra in texto_total:

                cluster_formatado = cluster.capitalize()

                if cluster_formatado not in tags:
                    tags.append(cluster_formatado)

                break

    tags_fixas = [
        "Diário de Notícias",
        "Notícias",
        "Brasil",
        "Atualidades"
    ]

    for tf in tags_fixas:

        if tf not in tags:
            tags.append(tf)

    resultado = []
    tamanho_atual = 0

    for tag in tags:

        if len(tag) < 4:
            continue

        tamanho_tag = len(tag)

        if tamanho_atual + tamanho_tag + 2 <= 200:

            resultado.append(tag)

            tamanho_atual += tamanho_tag + 2

        else:
            break

    resultado = resultado[:15]

    return resultado


# ==========================================================
# MODO TESTE E PUBLICAÇÃO
# ==========================================================

def executar_modo_teste(
    tema_forcado=None,
    publicar=False,
    noticia_pronta=None
):

    print("=== MODO TESTE / PUBLICAÇÃO ===")

    if not tema_forcado:
        tema_forcado = "policial"

    # Usa a notícia já selecionada pelo programa principal.
    # No modo de teste manual, realiza uma nova busca.
    noticia = noticia_pronta

    if not noticia:
        noticia = buscar_noticia(tema_forcado)

    if not noticia:
        print("Nenhuma notícia encontrada para teste.")
        return None

    gemini = GeminiEngine()
    imagem_engine = ImageEngine()

    texto_ia = gemini.gerar_analise_jornalistica(
        noticia["titulo"],
        noticia["texto"],
        tema_forcado
    )

    # Impede que uma falha do Gemini avance para imagens, HTML ou SEO.
    # Sem uma matéria válida, a notícia não pode ser publicada nem
    # registrada como concluída; a pendência continuará disponível.
    if not isinstance(texto_ia, str) or not texto_ia.strip():
        print(
            "ERRO: o Gemini não retornou uma matéria válida. "
            "Operação interrompida; nenhuma publicação foi realizada."
        )
        return None

    texto_ia = texto_ia.strip()

    query_visual = gemini.gerar_query_visual(
        noticia["titulo"],
        noticia["texto"]
    )

    texto_total = (
        noticia["titulo"] + " " + noticia["texto"]
    ).lower()

    if "stf" in texto_total or "supremo" in texto_total:

        query_visual = (
            "Supremo Tribunal Federal Brasília Brazil building"
        )

    elif "senado" in texto_total:

        query_visual = (
            "Senado Federal Brasília Brazil congress building"
        )

    elif "câmara" in texto_total or "camara" in texto_total:

        query_visual = (
            "Câmara dos Deputados Brasília Brazil congress building"
        )

    elif "planalto" in texto_total:

        query_visual = (
            "Palácio do Planalto Brasília Brazil government palace"
        )

    elif "khamenei" in texto_total or "irã" in texto_total or "ira" in texto_total:

        query_visual = (
            "Khamenei Iran supreme leader portrait Tehran"
        )

    imagem_final = imagem_engine.obter_imagem(
        noticia,
        tema_forcado,
        query_ia=query_visual
    )

    dados = {
        "titulo": noticia["titulo"],
        "imagem": imagem_final,
        "texto_completo": texto_ia,
        "assinatura": BLOCO_FIXO_FINAL
    }

    html = obter_esqueleto_html(dados)

    if not html or len(html.strip()) < 50:
        raise Exception("HTML inválido ou vazio.")

    tags = gerar_tags_seo(
        noticia["titulo"],
        texto_ia
