# GetAddon: integrações Dragon Ball — 2026-11-28

As três integrações abaixo receberam receitas declarativas e rotas locais no Desktop. Permanecem **experimental**: os testes verificam pacotes oficiais, instalação, rejeição de mídia inválida e o importador, sem afirmar boot ou gameplay com mídia comercial.

| Jogo / projeto | Pin utilizado | Rota implementada |
| --- | --- | --- |
| Budokai Tenkaichi 3 / `tenkaichi3decomp` | `z3xox/Tenkaichi3Decomp`, `v0.1.39.6` | Instalador oficial headless `Tenkaichi3Decomp-setup.exe --install <ISO>`, com identidade do disco, extração e autoteste oficial. |
| Budokai 3 HD / `dbz-budokai-3-hd-collection` | `novapowers0/DBZ-Budokai-3-HD-Collection`, `v1.5.7.1` | Preserva o release completo e importa o XEX e dados originais US ou EU da mesma região. |
| Budokai Tenkaichi 3 / `bt3-recomp` | `z3xox/BT3-Recomp`, commit `e22a34beb564e2d0f32bd60b02f0a95d9645ddcc` | Compilação pelo `setup.py` oficial; importação no layout do frontend e conversão AFS v3 pelo `fe_afs.cpp` upstream intacto. |

SDK mínimo: **1.5.73**. As receitas são declarativas e não contêm comando arbitrário, patch de runtime, download de jogo ou override de renderer.

## Tenkaichi3Decomp

- [Release v0.1.39.6](https://github.com/z3xox/Tenkaichi3Decomp/releases/tag/v0.1.39.6).
- [ZIP Windows oficial](https://github.com/z3xox/Tenkaichi3Decomp/releases/download/v0.1.39.6/Tenkaichi3Decomp-windows-x64.zip).
- Commit: `48d66c1f66fdcaf71428a06c9fa9eb036e994e2b`.
- Tamanho: `12652743` bytes.
- SHA-256: `ea2cb924528513a3cdfe991dbb0c02b8c000701bbe8cfeb10fafc42f98efb517`.
- Manifesto extraído: 60 arquivos, `22693847` bytes.
- [Contrato do instalador nativo](https://github.com/z3xox/Tenkaichi3Decomp/blob/48d66c1f66fdcaf71428a06c9fa9eb036e994e2b/port/setup/native.cpp).
- [Interface headless do setup](https://github.com/z3xox/Tenkaichi3Decomp/blob/48d66c1f66fdcaf71428a06c9fa9eb036e994e2b/port/setup/setup.cpp).

Aceita ISO original PS2 USA, SLUS-21678. Verifica a estrutura ISO9660, o ELF original e `BIN/DBZP.BIN` antes de executar o instalador. O upstream realiza a extração, cria `gamedata/.installed` e executa um demo interno; a conclusão exige o resultado oficial `battle finished` no log.

O executável é `Tenkaichi3Decomp/Tenkaichi3Decomp.exe`, com diretório de trabalho ao lado dele. O release completo é preservado. A opção oficial de adicionar idiomas com uma segunda ISO europeia continua disponível no setup; esta receita prepara a instalação base americana.

Saves, configurações, mods e `gamedata/game-text/` gerado pelo jogo permanecem mutáveis. No startup, o código e a identidade do runtime são verificados por hash. Os dados importados do disco são checados por existência/tamanho, sem reler vários GB a cada clique.

## Budokai 3 HD

- [Release v1.5.7.1](https://github.com/novapowers0/DBZ-Budokai-3-HD-Collection/releases/tag/v1.5.7.1).
- [ZIP Windows oficial](https://github.com/novapowers0/DBZ-Budokai-3-HD-Collection/releases/download/v1.5.7.1/DBZ-Budokai-3-HD-Collection-v1.5.7.1.zip).
- Commit: `550fe4575750a206a907230c198344617e90edb7`.
- Tamanho: `225704958` bytes.
- SHA-256: `265dc7634b39b7f1f3f5c128fdc1b09e015059ddfa15987383c714556d62db7f`.
- Manifesto extraído: 4420 arquivos, `455234120` bytes.
- [Identidades e dados originais em baserom.md](https://github.com/novapowers0/DBZ-Budokai-3-HD-Collection/blob/550fe4575750a206a907230c198344617e90edb7/baserom.md).
- [Instruções oficiais de instalação](https://github.com/novapowers0/DBZ-Budokai-3-HD-Collection/blob/550fe4575750a206a907230c198344617e90edb7/RELEASE_README.md).

Aceita ISO/XISO Xbox 360 ou pasta extraída contendo Budokai 3. Reconhece os layouts documentados de raiz, `assets/`, `DBZ3/`, `assets/DBZ3/` e `DBZ3/assets/`. Não substitui Budokai 3 pelo menu da coleção ou pelo executável de Budokai 1.

O XEX deve ter `4890624` bytes e corresponder a uma destas identidades:

| Região | SHA-256 do XEX |
| --- | --- |
| US | `b40bba40cfd6c90cb269ebf5020818924f43109bcc86827a3cc37124c052a26b` |
| EU | `7193803aee6124c8d0782ef2c37ff2e8d41db8a11286d198c23352ea7622e924` |

A importação verifica os 15 arquivos US ou 11 arquivos EU documentados no manifesto oficial. Arquivos adicionais da região selecionada são preservados. A árvore original é verificada novamente ao final; nenhum XEX é modificado. O release completo, incluindo DLLs, ferramentas, licenças e recursos gráficos, é mantido. O launcher `dbz3.exe` usa `default.xex` e `us/` ou `eu/` ao lado dele, sem configuração gráfica gerada pelo All-Fix.

## BT3-Recomp

- [Commit oficial fixado](https://github.com/z3xox/BT3-Recomp/commit/e22a34beb564e2d0f32bd60b02f0a95d9645ddcc).
- [ZIP de código-fonte oficial](https://codeload.github.com/z3xox/BT3-Recomp/zip/e22a34beb564e2d0f32bd60b02f0a95d9645ddcc).
- Tag local: `build-e22a34b`.
- Tamanho: `9695625` bytes.
- SHA-256: `85c797518232387dd629bc231a18bf8870de21c36e001820d1c059c632fefe0b`.
- [Procedimento setup.py](https://github.com/z3xox/BT3-Recomp/blob/e22a34beb564e2d0f32bd60b02f0a95d9645ddcc/games/bt3/setup.py).
- [Layout oficial de instalação](https://github.com/z3xox/BT3-Recomp/blob/e22a34beb564e2d0f32bd60b02f0a95d9645ddcc/docs/DEPLOY.md).
- [Importador do frontend](https://github.com/z3xox/BT3-Recomp/blob/e22a34beb564e2d0f32bd60b02f0a95d9645ddcc/ps2xRuntime/src/frontend/fe_install.cpp).
- [Conversor AFS v3 oficial](https://github.com/z3xox/BT3-Recomp/blob/e22a34beb564e2d0f32bd60b02f0a95d9645ddcc/ps2xRuntime/src/frontend/fe_afs.cpp).

O pin não oferece release binário oficial. O catálogo de fontes do Desktop expõe o ZIP acima como `bt3-recomp-e22a34b-windows-x64-build.zip`. O kit preparado contém apenas `source.zip` e README oficial. A rota sem receita GetAll também seleciona este mesmo perfil fechado.

A compilação usa `setup.py` sem alterar suas fontes. `--no-deps` permite preparar as ferramentas em cache privado antes do procedimento; os predicados de dependência do próprio script são avaliados e qualquer dependência obrigatória ausente interrompe a instalação. `--no-package --deploy` mantém a montagem completa do runtime e o gate de dependências PE, evitando somente um ZIP final duplicado. Não são usados `--skip-setup`, `--no-gate`, bypass de identidade ou flags para remover backend.

As ferramentas incluem Microsoft Build Tools/ClangCL, Python, Git, `pefile 2024.8.26` e Mesa `26.2.0`. O [pacote oficial mesa-dist-win](https://github.com/pal1000/mesa-dist-win/releases/tag/26.2.0) fixado tem `70069566` bytes e SHA-256 `dcb2719ef346dab5b609fcb193a5f13cfc4b0502e3f4de1ad43d349477402f47`. O fallback Vulkan é preservado em `assets/lavapipe/`.

O ZIP é associado ao índice Git do commit sem checkout por cima das fontes. Todos os submódulos recursivos são obtidos nos commits de seus gitlinks e conferidos. Foi reproduzida uma falha real do Git 2.55 em diretórios longos (`$GIT_DIR too big`), mesmo com `core.longpaths=true`. A integração mantém somente metadados Git em um diretório temporário curto, exclusivo e identificado, removido ao final. As fontes e o build continuam no workspace da transação. A execução corrigida comprovou todos os 30 submódulos e diff limpo antes/depois.

O importador reproduz o mapeamento do frontend:

| Origem na ISO | Destino instalado |
| --- | --- |
| `DATA/<arquivo>` | `data/<arquivo>` |
| `BIN/<arquivo>` | `data/<arquivo>` |
| `IRX/<arquivo>` | `data/Modules/<arquivo>` |
| `SLUS_216.78` | `data/Modules/BOOT` |
| Outros arquivos | `data/Modules/<caminho original>` |

O `fe_afs.cpp` atual é compilado intacto com um adaptador mínimo de linha de comando. Preserva nomes AFL, tratamento de duplicados, bytes de cada entrada e índice v3. A ferramenta antiga `tools/afs_extract` possui outro contrato e não é usada. O AFS temporário só é removido depois da verificação byte a byte do conversor oficial; a ISO do usuário permanece somente para leitura.

Os submódulos são fixados por commit. Dependências obtidas por CMake seguem as regras do projeto oficial, inclusive dependências declaradas por ramo como `imgui/docking`; este build não é declarado reproduzível byte a byte.

## Arquivos e testes

Receitas no GetAll:

- `recipes/dragon-ball-z-budokai-tenkaichi-3/tenkaichi3decomp/v0.1.39.6.json`
- `recipes/dragon-ball-z-budokai-3-hd/dbz-budokai-3-hd-collection/v1.5.7.1.json`
- `recipes/dragon-ball-z-budokai-tenkaichi-3/bt3-recomp/build-e22a34b.json`

Arquivos próprios no Desktop:

- `Services/GameInstallationTenkaichiOfficial.cs`
- `Services/GameInstallationBudokai3Official.cs`
- `Services/GameInstallationBt3Official.cs`
- `Services/GameInstallationBt3Import.cs`
- `Services/GameInstallationDragonBallProfiles.cs`
- `Services/GameInstallationDragonBallLaunch.cs`
- `Tests/AddonInfrastructure/DragonBallIntegration.cs`

Registry, seleção de fontes, dispatches e schemas fazem parte da integração compartilhada dos novos jogos. A identidade da mídia é verificada antes de pedir opções Microsoft ou executar ferramentas. A publicação usa a transação existente: falha ou cancelamento mantém o kit retomável e não publica instalação incompleta.

Verificações com arquivos oficiais reais:

- Argumentos, identidades XEX/ELF, regiões, limites AFS, arquivos proibidos e colisões do layout.
- Preparação dos três arquivos reais pelo serviço e parser estrito de receitas.
- Rejeição de recibo/manifesto alterado e mídia inválida; preservação da entrada e do kit.
- Compilação e execução reais do `fe_afs.cpp` oficial, usando apenas dados autorais de teste.
- Nomes AFL duplicados, tamanho exato das entradas, conteúdo binário, índice v3 e caminhos com espaços/acentos.
- Cancelamento antes do conversor e rejeição de alteração do script oficial.
- Hidratação Git recursiva completa em caminho longo, commits de todos os submódulos e limpeza dos metadados temporários.
- Inspeção do pacote Mesa real, com hash e layout x64.
- Guards antes de autorização/opções Microsoft e fallback BT3 sem receita GetAll, registrados no lote final do harness.

Evidências locais: `evidence-r18/catalog-additions-20261128/dragonball/`, incluindo `integration-audit.json`, `test-results.json`, `test-final-results.json`, `test-*.log`, `afs-test-01/result.json`, `git-short-hydration-test.json` e logs de cada etapa Git.

A evidência compacta também está versionada no GetAll em `docs/validations/dragonball-20261128/`: 12 arquivos, incluindo `README.md`, `results.json`, os logs finais e as identidades dos 30 submódulos. Todos os gates registrados em `results.json` passaram, incluindo o fallback BT3 sem GetAll. Os imports PE confirmaram que Budokai 3 inclui o runtime Microsoft C++ necessário.

Nenhuma ROM foi baixada ou incluída. Não foi executado build do jogo, boot ou gameplay com mídia comercial nesta auditoria. Esses limites não impedem testar e entregar o código da instalação, e não promovem as receitas a `validated`.
