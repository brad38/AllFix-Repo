# Integração GetAll — God of War PS2 / PS3

Data: 2026-11-28. Escopo: seis associações elegíveis do catálogo, preservando a classificação `functional_with_limitations` e as evidências de jogabilidade externas registradas em `docs/audits/ports-20261128/AVALIACAO.md`.

## Fluxos implementados

| Projeto | Distribuição fixada | Entrada | Procedimento executado |
|---|---|---|---|
| `gow-native-pc-vnnc1` | ZIP Windows v0.6.1 | ISO/CHD PS2 SCUS-97399 compatível | Pipeline oficial `tools,fetch,discs,configure,recomp,sync,tune`; launcher completo da release |
| `tobiichi-port` | Fonte `471c83180a8df575cff4abd3fae6c043b5096925` | ISO PS2 SCUS-97399 | `instalar.ps1 -Iso`, com Qt, otimização inicial e atalhos oficiais |
| `god-of-war-pc-otavix` | Fonte `e8b46370ec196c27c459d06c0f01db8809bccf4b` | ISO PS2 SCUS-97399 | `gerar.ps1 -Iso`; execução pelo `jogar.cmd` produzido pelo autor |
| `gow-ascension-pc-otavix` | Fonte `1202db2426704810adcb1226122583b4e3c4ce6b` | Pasta/ISO decriptada BCUS98232, BCES01741 ou BCES01742 | `gerar.ps1 -Disco -Update auto`; firmware e update regional 1.04 pelo procedimento oficial; `jogar.cmd` |
| `gow-ascension-recomp` | ZIP completo Windows v0.2.0 | Pasta/ISO decriptada BCUS98232 ou BCES01741 v1.00 | Python da release, `app.gamefiles.prepare`, configurações oficiais e launcher completo |
| `gow2hd-windows` | Fonte `2da08f3ccda5b7437d32db316171b75adba8a22c` | Pasta/PKG completo NPUA80491 v01.00 + RAP própria ou EBOOT.ELF próprio | `tools/fetch_tools.py`, `build.py` oficial e execução de `gow2hd.exe` sem opções adicionais |

Nenhuma receita contém comandos arbitrários. As receitas selecionam perfis fechados compilados no Desktop. Fonte, arquivo, tamanho, SHA-256, parâmetros, entradas e executáveis são definidos pelo perfil.

### Decisões de integração

**Gow2HD:** o `build.py` aceita RAP **ou** EBOOT.ELF. O `--silent-build` do launcher v0.1.0 exige RAP mesmo quando `--elf` é fornecido, em `launcher/src/main.cpp`. A integração usa a alternativa oficial por fontes para preservar ambas as entradas. Não cria uma licença fictícia nem modifica o launcher. O ELF precisa corresponder ao SHA-256 oficial `23cfd435be284adb83745c3e1bcad7b7660782470f71255cb74a1d2be8b1163b`; uma RAP deve ter 16 bytes, e o próprio build valida o resultado da descriptografia. O cabeçalho do PKG precisa ter o content ID e o tamanho integral esperados; tabela, PARAM.SFO e hashes completos de EBOOT/PSARC são validados pelo upstream.

**Tobiichi:** o script termina com `Read-Host`. Um driver fixo fornece a quebra de linha por stdin e propaga o código de saída. Não há espera por interação invisível. `-SinOptimizar` e `-Herramientas` não são utilizados: a otimização padrão permanece ativa e as ferramentas Microsoft passam pelo mecanismo de termos existente. Python 3 com pip continua sendo uma dependência do procedimento. `PYTHONUSERBASE` mantém os pacotes baixados pelo instalador dentro desta instalação. Atalhos anteriores são preservados para rollback; a restauração só atua se o atalho atual ainda aponta para o candidato criado por esta transação.

**Vnnc1:** a release contém um perfil PGO e o estágio `tune` decide oficialmente como utilizá-lo. O código não desativa a otimização. O launcher confere `CMAKE_HOME_DIRECTORY` antes de aceitar o runner; portanto o build não é movido depois de compilado. O BuildRoot escolhido é uma subpasta do candidato e precisa respeitar o limite oficial de 40 caracteres. Uma raiz longa recebe erro claro solicitando uma pasta curta, como `C:\Jogos`.

**Otavix Ascension:** o gerador pode criar uma junction `vfs/PS3_GAME` para a pasta original. Antes de registrar o manifesto, a integração valida o destino exato e converte somente essa entrada para o layout direto já implementado pelo autor: `vfs/disco_direto.txt`, `.otavix-espelho` e os metadados mínimos. A pasta alvo não é removida nem modificada. Para mídia extraída de ISO, o destino precisa estar dentro do candidato; para uma pasta original, precisa ser a pasta selecionada. Não se usa a variável de teste que força ausência de junction. O executável mantém a seleção automática oficial entre builds nativa, compatível e portátil.

**Ascension v0.2.0:** a importação usa os módulos e o Python do próprio ZIP. Descriptografia, identidade do EBOOT e preparação da cópia de trabalho são do upstream. Os padrões, opções de vídeo, controles, idiomas, multiplayer e preferências do launcher não são substituídos pelo AllFix; somente o caminho do executável é associado a esta instalação.

## Arquivos e hashes verificados

Os arquivos abaixo foram baixados das URLs oficiais e seus bytes conferidos nesta tarefa. Os quatro arquivos de fonte usam URLs Codeload de commits completos, não referências móveis como `main`.

| Projeto | Bytes do download | SHA-256 |
|---|---:|---|
| Vnnc1 v0.6.1 Windows ZIP | 41.283.774 | `f79cc00d87a2abe5f78f9bbbea19bb16dd75dcefb257d0f3f4bcec78573863ec` |
| Tobiichi fonte 471c831 | 6.086.941 | `e914ed30ff2e8bed0db38df525d6010a6ceccac5d24108a1c5ae08b1d3931326` |
| Otavix GoW fonte e8b4637 | 677.576 | `f25e2bef889b60a8e47b38ee7b38d41fa47b8e833ec3d08c29fb02ee8b2219c2` |
| Otavix Ascension fonte 1202db2 | 6.971.526 | `78395e632c6d19ceda608f2336b1e21114a8a10d044c1843c025b1f27427916c` |
| Ascension v0.2.0 Windows ZIP | 254.033.894 | `97208e27da86aead9a358a49a02ba84c535b60a8adcf34b88ab5ccf693821fa6` |
| Gow2HD fonte 2da08f3 | 12.502.835 | `d8b84f3c4612bd2567daaeac43b314c2f43b38f37d026ae7e00cab1961240599` |

Os nomes de download de fontes seguem `ProjectId-shortSHA-windows-x64-build.zip`, em conformidade com `StoreTrustedExtraBuilds`; a URL continua vinculada ao commit integral.

Para resume/recovery, `ValidateGowCatalogPreparedKit` também verifica a árvore completa das duas releases. Formato do hash: concatenação ordenada por caminho ordinal de `path + NUL + size_decimal + NUL + sha256_lower + LF`, em UTF-8.

| Release | Arquivos | Bytes expandidos | SHA-256 da árvore |
|---|---:|---:|---|
| Vnnc1 v0.6.1 | 1.796 | 152.550.747 | `5dbc506ce3ccee41df5346b8431af32ccd83960467edfb437c38e1ace4f0b65e` |
| Ascension v0.2.0 | 881 | 677.405.928 | `32a779704d6219d614f12d26b6c8e9c75f490812d9ff278f502b2dff8f99cea6` |

Kits de fonte conservam somente `source.zip` fixado e `README.md`; scripts de entrada têm pins adicionais. Os manifests integrais e contratos baixados estão em `evidence-r18/catalog-additions-20261128/gow/upstream` no workspace local de auditoria. Isso não incorpora mídia de jogo ao repositório.

## Transação e execução

`RunGowCatalogCandidate` cria uma pasta exclusiva diretamente sob a raiz escolhida, com marcador de propriedade. A compilação usa esse caminho definitivo e o estado permanece apontando para o kit até todas as validações terminarem. A publicação consiste em salvar o estado final; CMake, referências locais e atalhos continuam apontando para o mesmo lugar.

Falhas e cancelamentos preservam o kit anterior. O runner existente encerra e aguarda os processos antes do rollback. A limpeza exige o marcador correto; quando não é possível confirmar propriedade/limpeza, o candidato é preservado e seu caminho é incluído no erro. Logs de falha são retidos pelo mecanismo existente do Desktop. Nenhuma instalação anterior é substituída.

No launch, permanecem verificados os launchers, scripts e dependências imutáveis. As árvores nativas que Vnnc1 e Tobiichi legitimamente regeneram em seus fluxos de otimização ficam sob o controle do launcher oficial validado; não se cria um recibo artificial certificando um binário novo que o AllFix não observou. Os executáveis usados por lançamento direto continuam sujeitos à verificação de hash. As opções de usuário em `port_settings.ini` e `[env]` de `gow2_port.ini` são preservadas, com validação separada dos caminhos de mídia.

A desinstalação opera apenas sobre as pastas gerenciadas. Referências externas permanecem externas. Pastas originais, a ISO usada pelo Otavix GoW e a ISO montada pelo Ascension v0.2.0 precisam continuar disponíveis quando o runtime depende delas. Vnnc1, Tobiichi e os builds com extração integral de PKG/ISO usam a cópia preparada na instalação.

## Verificações executadas

1. Downloads e SHA-256 dos seis artefatos usados pelos perfis; tamanhos e árvores das duas releases; cabeçalho PE AMD64 dos dois launchers distribuídos.
2. Python incluído no ZIP Ascension v0.2.0 executou `app.gamefiles.prepare` contra PARAM.SFO sintético com `TITLE_ID=OTHER0000`: rejeição oficial `NotReady`, sem produzir EBOOT.
3. `build.py --print-tools` oficial Gow2HD retornou LLVM-MinGW 20260922 e FFmpeg da release datada, ambos com tamanho e SHA-256 fixados.
4. Driver Tobiichi real, com fixture PowerShell contendo `Read-Host`, concluiu sem interação e preservou integralmente um argumento de caminho com espaços, apóstrofo e `&`.

Resultados estruturados: `evidence-r18/catalog-additions-20261128/gow/upstream-contracts-results.json` (`all_passed: true`). Script reproduzível: `upstream-contracts.py` na mesma pasta.

O harness `GowCatalogIntegration` cobre identidade e limites de PARAM.SFO, regiões/versões aceitas, PKG versus pasta, RAP versus ELF, argumentos sem injeção, otimizações oficiais, limites de mutabilidade, alteração/remoção de arquivo dos kits, rollback por erro/cancelamento/falha de gravação, persistência/CanOpen e desinstalação preservando mídia externa. Chamadas:

```text
AddonInfrastructure --gow-catalog-policy
AddonInfrastructure --gow-catalog-official <evidence-r18/catalog-additions-20261128/gow/upstream> <GetAll/recipes>
```

Esses testes validam contratos, arquivos e comportamento de instalação. Nenhum jogo foi iniciado nesta tarefa; as evidências de gameplay já existentes continuam identificadas como externas ao AllFix. Não houve commit, push, publicação de release ou substituição de uma instalação do usuário por este grupo de alterações.

## Fontes oficiais

- [Vnnc1 v0.6.1](https://github.com/Vnnc1/gow-native-pc/releases/tag/v0.6.1), pipeline e launcher contidos no ZIP verificado.
- [Tobiichi instalar.ps1](https://github.com/YYOzcan/Tobiichi-Port/blob/471c83180a8df575cff4abd3fae6c043b5096925/instalar.ps1).
- [Otavix GoW gerar.ps1](https://github.com/otavix010/god-of-war-pc/blob/e8b46370ec196c27c459d06c0f01db8809bccf4b/gerar.ps1).
- [Otavix Ascension gerar.ps1](https://github.com/otavix010/gow-ascension-pc/blob/1202db2426704810adcb1226122583b4e3c4ce6b/gerar.ps1).
- [Ascension v0.2.0](https://github.com/bc160201983/GoW-Ascension-Recomp/releases/tag/v0.2.0), `ascension/launcher/app/gamefiles.py` e `config.py` do pacote verificado.
- [Gow2HD build.py](https://github.com/sethlikepie/Gow2HD-Windows/blob/2da08f3ccda5b7437d32db316171b75adba8a22c/build.py) e [contrato do launcher](https://github.com/sethlikepie/Gow2HD-Windows/blob/2da08f3ccda5b7437d32db316171b75adba8a22c/launcher/NOTES.md).
