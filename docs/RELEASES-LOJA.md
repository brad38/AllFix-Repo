# Metadados de versões da Loja

`releases.json` relaciona os IDs `jogo/projeto` a fontes oficiais normalizadas. Cada fonte tem até dez releases recentes, o estado da última coleta relevante e a data da última mudança válida. Tags mais antigas ficam nos arquivos `release-history/<sha256>.json`. O SHA-256 identifica os bytes exatos de cada histórico. O histórico inclui a lista completa de releases públicas coletadas.

As URLs e os hashes de arquivos vêm das fontes oficiais. No GitLab, o coletor associa os links da release ao arquivo do pacote genérico e ao SHA-256 publicado. Os arquivos dos jogos são servidos pelas origens oficiais.

A rotina roda na hora 17 de cada hora na branch padrão, ao receber alterações de catálogo nas branches configuradas e por acionamento manual. A credencial do GitHub Actions fica no runner. A coleta deduplica a origem, pagina as respostas e reaproveita ETags e Last-Modified. Uma falha de origem preserva os resultados anteriores. A publicação gera um commit único apenas quando o conteúdo muda.

Ao adicionar ou trocar um projeto, atualize o catálogo e os documentos complementares como de costume. A rotina publica os metadados. Enquanto ela roda, o Desktop cruza o ID do jogo, o ID do projeto e a origem para continuar utilizando as entradas compatíveis. Projetos novos ou com origem alterada aguardam a publicação do novo índice.

A rotina de capas e banners publica o catálogo e o hash correspondente em `releases.json` no mesmo commit. Ela só reaproveita o índice se todos os pares de projeto e origem continuarem iguais.

## Prévia

As referências legadas registradas em `release-preview-refs.json` têm manifestos separados em `release-previews/<commit>/releases.json`. O coletor usa os jogos e as fontes do catálogo daquele commit. Para uma nova prévia, fixe um commit que tenha o catálogo e o seu índice publicados juntos. O Desktop confere o hash do catálogo nesse modo.

A Loja distribuída usa a branch pública `main` para catálogo, versões, históricos e armazenamento. Na homologação local, `-p:StoreCatalogChannel=development` seleciona `work/catalog-release-index`. Use o build padrão para a distribuição.

## Verificação

```text
python -m unittest discover -s tests -v
python scripts/update_releases.py --validate
```
