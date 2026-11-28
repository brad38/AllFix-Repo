# Integrações GetAll dos novos projetos — 28/11/2026

Esta continuação conecta os 15 projetos abaixo aos perfis oficiais do
SDK 1.5.73/GetAll 1.5.79: oito God of War, quatro Naruto e três Dragon Ball.
O catálogo permanece com 122 jogos e 152 projetos. IDs, added_at e a
classificação de gameplay upstream foram preservados. O indicador
available_contract informa a existência de contrato ativo de instalação.

| Projeto | Versão fixada | Procedência |
|---|---|---|
| dbz-budokai-3-hd-collection | v1.5.7.1 | [Origem oficial](https://github.com/novapowers0/DBZ-Budokai-3-HD-Collection/releases/tag/v1.5.7.1) |
| bt3-recomp | build-e22a34b | [Origem oficial](https://github.com/z3xox/BT3-Recomp/commit/e22a34beb564e2d0f32bd60b02f0a95d9645ddcc) |
| tenkaichi3decomp | v0.1.39.6 | [Origem oficial](https://github.com/z3xox/Tenkaichi3Decomp/releases/tag/v0.1.39.6) |
| god-of-war-pc-otavix | build-e8b4637 | [Origem oficial](https://github.com/otavix010/god-of-war-pc/commit/e8b46370ec196c27c459d06c0f01db8809bccf4b) |
| gow-native-pc-vnnc1 | v0.6.1 | [Origem oficial](https://github.com/Vnnc1/gow-native-pc/releases/tag/v0.6.1) |
| tobiichi-port | build-471c831 | [Origem oficial](https://github.com/YYOzcan/Tobiichi-Port/commit/471c83180a8df575cff4abd3fae6c043b5096925) |
| gow-ascension-pc-otavix | build-1202db2 | [Origem oficial](https://github.com/otavix010/gow-ascension-pc/commit/1202db2426704810adcb1226122583b4e3c4ce6b) |
| gow-ascension-recomp | v0.2.0 | [Origem oficial](https://github.com/bc160201983/GoW-Ascension-Recomp/releases/tag/v0.2.0) |
| gow-psp-recomp-chains-of-olympus | v1.6.0 | [Origem oficial](https://github.com/DrummingBird1/gow-psp-recomp/releases/tag/v1.6.0) |
| gow-psp-recomp-ghost-of-sparta | v1.6.0 | [Origem oficial](https://github.com/DrummingBird1/gow-psp-recomp/releases/tag/v1.6.0) |
| gow2hd-windows | build-2da08f3 | [Origem oficial](https://github.com/sethlikepie/Gow2HD-Windows/commit/2da08f3ccda5b7437d32db316171b75adba8a22c) |
| clashofninja-recomp-naruto2 | v1.7.2 | [Origem oficial](https://github.com/mapleleafjack/ClashOfNinja-recomp/releases/tag/v1.7.2) |
| naruto-rise-recomp | v0.4.2-beta | [Origem oficial](https://github.com/jorjbarbosa/naruto-rise-recomp/releases/tag/v0.4.2-beta) |
| naruto-storm-generations-port-nativo | v0.3.5 | [Origem oficial](https://github.com/Masterllgod/naruto-storm-generations-port-nativo/releases/tag/v0.3.5) |
| broken-bond-recomp | v0.2.0-beta | [Origem oficial](https://github.com/jorjbarbosa/broken-bond-recomp/releases/tag/v0.2.0-beta) |

## Requisitos e comportamento

Os requisitos e as descrições identificam as rotas oficiais e seus limites.
Chains of Olympus e Ghost of Sparta exigem ISO/CHD USA (UCUS98653 ou UCUS98737).
Storm Generations Windows v0.3.5 conserva a seleção
**ESCOLHER PASTA → game → JOGAR** no launcher oficial na primeira abertura.

Vnnc precisa de caminho de build curto, com até 40 caracteres. Tobiichi exige
caminho ASCII; os Otavix precisam de caminho sem espaços. GOW II HD aceita
PKG/pasta com RAP ou ELF pelo build.py oficial e exige AVX2. Ascension bc exige
AVX2 e Direct3D 12/Shader Model 6. Requisitos de compilação e execução são distintos.

Rise of a Ninja e Broken Bond recebem as bibliotecas Microsoft necessárias em
suas próprias pastas, extraídas do redistribuível oficial verificado. BT3 mantém
todos os renderers e submódulos; a correção de caminhos longos move somente
metadados Git temporários próprios e não altera a fonte upstream.

Os cinco novos kits de fontes também resolvem o mesmo perfil fechado quando o
provider GetAll não entrega receita; repositório, tag, URL, tamanho e SHA-256
continuam sendo conferidos antes da preparação. Cancelamento e falha preservam
a mídia original e o kit retomável.

## Catálogo e índice de releases

releases.json foi vinculado ao novo SHA-256 do catalog.json, conservando os
dados e o horário da coleta anterior. As fontes e os IDs permanecem iguais.
O catálogo fixado pelo complemento e seu índice de releases podem ser
consultados no mesmo commit, sem depender de nova chamada à API de releases.

## Verificação

O parser Desktop aceitou as 162 receitas do índice, com as variantes aposentadas
recusadas conforme a política. Passaram a regressão C# completa, 86 testes Python
GetAll e 18 testes do catálogo. Os pacotes reais, ferramentas oficiais e fixtures
exercitados estão registrados por família. O SDK compilou sem avisos ou erros.

A implementação usa fontes, launchers e toolchains oficiais; não altera upstream,
não completa motores e não distribui mídia de jogo. Nenhuma nova instalação
completa com mídia original, primeiro boot ou gameplay foi executada pelo GetAll
nesta continuação. As novas receitas permanecem experimentais.

- [Contratos God of War](gow-contracts.md)
- [Contratos Dragon Ball](../dragon-ball-getaddon-20261128.md)
- [Evidências das 15 integrações](https://github.com/brad38/GetAll-Addon/tree/work/getall-catalog-additions-20261128/docs/validations/catalog-additions-20261128)
- [Naruto](https://github.com/brad38/GetAll-Addon/tree/work/getall-catalog-additions-20261128/docs/validations/naruto-20261128)
- [PSP](https://github.com/brad38/GetAll-Addon/tree/work/getall-catalog-additions-20261128/docs/validations/gow-psp-20261128)

A evidência upstream de funcionalidade continua separada das verificações da
automação. Nenhum ID arquivado foi reincluído e nenhuma data de inclusão mudou.
