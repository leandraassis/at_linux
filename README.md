# Monte Carlo para π: paralelismo em Python e Docker

Questões 11 e 12 da disciplina Sistemas Operacionais com Linux e Python, outras questões (com prints e análises discursivas) estão no pdf entregue no Moodle.

O programa estima o valor de π pelo método de Monte Carlo. Ele gera pontos (x, y) aleatórios no intervalo (-1, 1), conta quantos caem dentro do círculo de raio 1 (`x*x + y*y <= 1`) e calcula `pi = 4 * hits / total`.

## Arquivos

| Arquivo | Descrição |
|---|---|
| `monte_carlo_at.py` | Exercício 11: versões serial e paralela, com comparação de tempo e de π |
| `monte_carlo_docker.py` | Exercício 12: mesmo programa, adaptado para rodar no container |
| `Dockerfile` | Imagem Docker que executa o `monte_carlo_docker.py` no modo paralelo |

## Funcionamento

- **Versão serial:** um único processo gera todos os pontos.
- **Versão paralela:** usa `multiprocessing.Pool` e divide o trabalho em blocos (chunking). Cada worker processa um bloco de `chunk_size` pontos.
- **Log contínuo:** o arquivo `monte_carlo.log` registra o horário, o PID de quem escreveu e o progresso da simulação.
- **Tarefas assíncronas:** 20 tarefas `asyncio` simulam rotinas de monitoramento sem bloquear o cálculo.

