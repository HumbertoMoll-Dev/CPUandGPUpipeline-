# CPUandGPUpipeline

![version](https://img.shields.io/badge/version-2.2.1-blue)
![license](https://img.shields.io/badge/license-MPL--2.0-green)

Pipeline experimental de processamento vetorial com C++17, fila SPSC
(Producer-Consumer), worker thread, OpenCL opcional, fallback para CPU nativa e
modo híbrido CPU+GPU para lotes grandes. Não é um renderizador e não implementa
Ray Tracing.

## Como funciona

1. A API C recebe um vetor de `float` e um fator de escala.
2. A thread chamadora publica uma tarefa na fila circular SPSC.
3. Uma thread consumidora retira a tarefa e a processa.
4. Se houver GPU OpenCL e o lote tiver pelo menos 8.192 valores, a tarefa é
   dividida: CPU nativa e GPU processam partes diferentes em paralelo (`HYBRID`).
5. Para lotes menores usa OpenCL. Se o OpenCL não estiver compilado, não houver
   dispositivo ou a execução falhar, usa a CPU nativa.
6. O resultado é reunido e devolvido ao chamador.

A fila é estritamente SPSC (um produtor, um consumidor). A API serializa as
chamadas de produtores externos para preservar esse contrato.

## Requisitos

- C++17 (GCC, Clang ou MinGW recente)
- GNU Make no Linux/macOS (opcional no Windows)
- Python 3.8+ para a interface e os testes (`tkinter` para a janela do `app.py`)
- OpenCL SDK/runtime opcional. Sem OpenCL o projeto compila e roda pela CPU.

Mais detalhes sobre drivers em [DRIVERS.md](DRIVERS.md).

## Compilar

Linux/macOS:

```sh
make info
make
make test
```

O Makefile detecta o OpenCL via `pkg-config`. Para compilar sem OpenCL, basta não
ter o pacote de desenvolvimento OpenCL instalado.

Windows (MinGW):

```bat
build.bat
```

Para habilitar o OpenCL no Windows, defina `OPENCL_ROOT` com a pasta do SDK
(contendo `include` e `lib`).

## Executar

```sh
python main.py                      # exemplo simples (padrão: escala 2 em 1..6)
python main.py --scale 3 1 2 3 4    # escolhendo escala e valores
python app.py                       # janela: verifica o PC e mede a velocidade
python app.py --texto               # o mesmo, no terminal
```

O backend ativo aparece no resultado: `CPU`, `GPU`, `OPENCL_CPU` ou `HYBRID`.

## API C

| Função | O que faz |
|---|---|
| `bool ligarMotorGrafico()` | Inicia o worker. |
| `int processarGeometria(entrada, tamanho, saida, escala)` | Processa o vetor e espera o resultado (síncrono). |
| `uint64_t submeterGeometria(entrada, tamanho, escala)` | Copia os dados, enfileira e devolve um ID (`0` = falha ou fila cheia). |
| `int coletarGeometria(id, saida, capacidade, &tamanho_saida, timeout_ms)` | Espera o resultado do ID e o copia para `saida`. |
| `const char* obterBackend()` | `CPU`, `GPU`, `OPENCL_CPU` ou `HYBRID`. |
| `const char* obterVersao()` | Versão compilada (lida do arquivo `VERSION`). |
| `void desligarMotorGrafico()` | Encerra o worker. |
| `enviarGeometria(...)` | Compatibilidade com a API 2.0.x: processa com escala 1 e descarta o resultado. |

A API aceita até **64 tarefas pendentes**. Ao atingir o limite, `submeterGeometria`
devolve `0` na hora: colete resultados e tente de novo. O limite por chamada é de
10 milhões de elementos. A memória de entrada e de saída deve ser válida durante
a chamada.

Códigos de retorno (`0` é sucesso):

| Código | Significado |
|---|---|
| `-1` | Entrada inválida (ponteiro nulo, tamanho 0 ou acima do limite) |
| `-2` | Escala não finita (NaN ou infinito) |
| `-3` | Falha ao iniciar o motor ou ao submeter a tarefa |
| `-4` | Tempo esgotado: o resultado ainda não ficou pronto (a tarefa continua pendente) |
| `-5` | Buffer de saída pequeno demais ou tamanho inconsistente |
| `-6` | Falha ao processar a tarefa (inclui falta de memória) |
| `-7` | Erro interno inesperado |

Em Python use `PipelineSession.submit()` e `PipelineSession.collect(task_id)`
(veja `main.py`).

## Testes

```sh
make test
```

Compila a biblioteca e roda os testes Python (`test_pipeline.py` e `test_app.py`)
contra a API real, mais o teste da fila SPSC (`test_spsc.cpp`, 100.000 itens em
ordem). Para exigir que o caminho OpenCL seja realmente usado (e não o fallback),
defina `PIPELINE_REQUIRE_OPENCL=1`. No GitHub, o workflow `build.yml` instala o
PoCL (OpenCL em CPU) para exercitar esse caminho.

Um teste que retorna backend `CPU` valida apenas o fallback, não o kernel OpenCL.

## Arquivos

| Arquivo | Para que serve |
|---|---|
| `processamento.cpp` / `processamento.h` | Motor em C++ (fila SPSC, worker, OpenCL, API C) |
| `main.py` | Carrega a biblioteca e oferece `PipelineSession` |
| `app.py` | Verificador de compatibilidade e teste de velocidade (janela ou terminal) |
| `test_pipeline.py`, `test_app.py`, `test_spsc.cpp` | Testes |
| `Makefile`, `build.bat` | Compilação (Linux/macOS e Windows) |
| `VERSION` | Versão oficial do projeto |
| `CHANGELOG.md` | Histórico de mudanças |
| `DRIVERS.md` | Drivers e ferramentas |

## Licença

Mozilla Public License 2.0. Consulte [LICENSE](LICENSE).
