# Tamanhos na Loja de Jogos

`storage.json` reúne as informações de armazenamento por ID de jogo. A carga
inicial usa a auditoria de 28 de novembro de 2026. Cada registro identifica as
fontes, o formato, o grau de confiança e os projetos e tags conferidos. Use
`checked_at` no próprio registro ao revisar um jogo em outra data.

## Ao incluir ou atualizar um projeto

1. Verifique a mídia que o projeto aceita, incluindo formato, jogo, região,
   revisão e discos exigidos. Priorize documentação oficial, manifestos e
   registros de preservação verificáveis. Cadastre a fonte de cada medida.
2. Use `bytes` para medidas exatas, `min_bytes` e `max_bytes` para intervalos
   exatos e `value`, `unit` e `approximate: true` para números publicados
   como aproximações. Preserve a unidade da fonte. Use `minimum: true`
   quando o número for só um limite inferior. Marque referências da loja
   do console com `retail_reference: true`.
3. Registre mídia, preparação, importação e tamanho instalado separadamente.
   Use variantes para alternativas de edição ou conteúdo e componentes para
   updates, DLCs e partes de uma mesma mídia. Marque o patch já mesclado como
   `included_update`. Registre opções como DLC apenas quando houver uma
   medida de preparação aplicável àquela configuração.
4. Preencha `source_url` com a origem do projeto no catálogo e `tags` com as
   versões conferidas. Preserve a última medida válida se a pesquisa
   ficar indisponível. Omita uma medida desconhecida. Registre confiança
   `low` quando a fonte ainda for preliminar.
5. Execute `python scripts/validate_storage.py` com `jsonschema==4.25.1`
   e `python -m unittest discover -s tests`. Publique o JSON com os
   metadados do catálogo.

O Desktop usa a mesma origem e o cache de cinco minutos do catálogo. Nos canais
de prévia, os metadados de tamanho são consultados separadamente das referências
fixadas de catálogo, releases e receitas. Valores específicos só são aplicados
à origem e à tag conferidas. A atualização dos tamanhos independe da compilação
do Desktop e do índice de releases.

As estimativas da Loja são informativas. O GetAll verifica a identidade da mídia
e o espaço livre no volume de trabalho com os dados reais de cada etapa. A
Biblioteca exibe os bytes do inventário verificado após a instalação, com o
registro armazenado no computador.
