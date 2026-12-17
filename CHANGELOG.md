# Changelog

Formato: da versão mais nova para a mais antiga.

## [2.2.1] - 2026-12-17

Versão de organização e correção do app. O motor em C++ (`processamento.cpp` e
`processamento.h`) **não foi alterado**.

### Corrigido
- **`app.py` reescrito para a API 2.2.0.** Antes ele importava `caminho_biblioteca`
  e `carregar_motor` do `main.py`, que não existem mais, e quebrava ao abrir.
  Agora usa `PipelineSession`, a mesma classe usada pelo `main.py` e pelos testes.
- O app não depende mais de funções que a biblioteca não exporta
  (`nomeDispositivo`, `tipoDispositivoAtual`, `benchmarkTransferencia`).
  Ele usa `obterBackend()`, `obterVersao()` e `processarGeometria()`.
- Bug ao clicar em "Verificar meu PC" mais de uma vez: o app desligava o motor
  recém-ligado, porque o motor é único (global) na biblioteca. Agora desliga o
  antigo **antes** de ligar o novo.
- Faltava o arquivo `VERSION`, e `make` e `build.bat` falhavam sem ele.
- Os arquivos de teste estavam com nomes que o `Makefile` não encontrava
  (`test.pipeline.py` e `test.cspsc.cpp`). Nomes corretos: `test_pipeline.py` e
  `test_spsc.cpp`.
- `Drivers.MD` renomeado para `DRIVERS.md` (o app e o README citam esse nome; no
  Linux maiúsculas e minúsculas são diferentes). O texto agora diz a verdade: sem
  driver OpenCL o motor cai para a CPU, e `build.bat exe` (que não existe) foi
  removido.
- `README.md`: seções duplicadas foram unificadas e a frase que dizia que a API
  era só síncrona (contradizia a API assíncrona) foi removida.
- `.gitignore`: citava `test_fila`; o teste atual se chama `test_spsc`.

### Adicionado
- `test_app.py`: 5 testes para o `app.py`. O `make test` agora roda todos
  (14 testes em Python + teste da fila SPSC).
- O relatório do app mostra o backend do motor (`CPU`, `GPU`, `OPENCL_CPU` ou
  `HYBRID`) e a versão lida da própria biblioteca.
- `.github/ISSUE_TEMPLATE/` e `.github/workflows/build.yml` (build e testes no GitHub).
- `docs/release-2.0.0.md`: as notas da 2.0.0 (antes em `Detalhes da Relese v2.0.0`).

### Alterado
- O teste de velocidade do app agora mede **MB/s de processamento** do motor
  (1 milhão de números, 20 vezes). Antes media "envio de dados ao hardware".
- Versão do projeto: `2.2.0` → `2.2.1`.

### Removido
- `Build.Bat` (duplicado antigo de `build.bat`; no Windows os dois colidem).
- Arquivo vazio `Python codes`.
- O `.zip` de release dentro do repositório (binários e pacotes vão na aba Releases).
- Arquivos `__pycache__/*.pyc` que estavam dentro do zip da release.

### Observações
- O app não mostra o **nome da placa de vídeo**, porque a biblioteca não exporta essa
  informação. Ideia para uma versão futura: criar `obterDispositivo()` no C++.
- Testado em Linux, sem GPU: caminho CPU nativa e caminho OpenCL em CPU (PoCL). Os
  modos `GPU` e `HYBRID` não foram testados em uma GPU real.

## [2.2.0] - 2026-11-11

### Adicionado
- API assíncrona com `submeterGeometria` e `coletarGeometria`, IDs de tarefa e limite de 64 tarefas pendentes.
- `PipelineSession` em Python para submeter várias tarefas antes de coletar os resultados.

### Corrigido
- Estado do backend publicado por `std::atomic`, sem leitura concorrente de `std::string`.
- Identificação explícita dos modos `CPU`, `GPU`, `OPENCL_CPU` e `HYBRID`.
- Thread auxiliar do modo híbrido protegida por RAII para garantir `join()` durante exceções.
- Exceções impedidas de atravessar a fronteira da API C; erros de processamento retornam códigos.
- Fallback integral para CPU quando a execução OpenCL falha.
- Backpressure da fila com espera baseada em predicado, evitando perda de notificação; limite de tarefas pendentes retorna erro em vez de bloquear indefinidamente.

### Observações
- Execução real OpenCL depende de SDK/runtime e dispositivo compatível; o fallback CPU pode ser testado sem GPU.

## [2.1.0] - 2026-11-11

### Adicionado
- Processamento vetorial real: multiplicação dos elementos por um fator de escala.
- Kernel OpenCL compilado em tempo de inicialização.
- Worker thread consumindo tarefas da fila SPSC.
- Modo híbrido: divide lotes grandes entre CPU nativa e GPU OpenCL em paralelo (limiar inicial de 8.192 valores).
- Fallback para CPU nativa quando OpenCL não está disponível ou falha.
- API C para processamento com buffer de saída, consulta de backend e versão.
- Interface Python com argumentos de linha de comando e testes automatizados.
- Build sem dependência obrigatória de OpenCL; detecção opcional via pkg-config.

### Corrigido
- README agora descreve o que o código realmente executa; não afirma implementar Ray Tracing.
- Tratamento de entrada vazia, ponteiros nulos, escala não finita e limite de elementos.
- Gerenciamento de recursos OpenCL e encerramento do worker.

## [2.0.2] - 2026-10-30
- Versão anterior: inicialização OpenCL e transferência de dados, sem kernel de processamento.
