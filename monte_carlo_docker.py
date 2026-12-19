import argparse
import asyncio
import math
import os
import random
import time
from datetime import datetime
from multiprocessing import Pool

LOG_FILE = os.environ.get("LOG_FILE", "monte_carlo.log")

def escrever_log(mensagem):
    agora = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    with open(LOG_FILE, "a") as log:
        log.write(f"{agora} | PID {os.getpid()} | {mensagem}\n")

def monte_carlo_serial(total):
    hits = 0
    for _ in range(total):
        x = random.uniform(-1, 1)
        y = random.uniform(-1, 1)
        if x * x + y * y <= 1:
            hits += 1
    return hits

def monte_carlo_bloco(args):
    id_bloco, samples_partial, semente = args
    gerador = random.Random(semente)
    hits = 0
    for _ in range(samples_partial):
        x = gerador.uniform(-1, 1)
        y = gerador.uniform(-1, 1)
        if x * x + y * y <= 1:
            hits += 1
    escrever_log(f"worker terminou o bloco {id_bloco} ({hits} hits)")
    return hits

def rodar_pool(estado, n_tasks, chunk_size, processos):
    semente_base = random.randrange(1_000_000_000)
    tarefas = [(i, chunk_size, semente_base + i) for i in range(n_tasks)]
    with Pool(processes=processos) as pool:
        for hits in pool.imap_unordered(monte_carlo_bloco, tarefas):
            estado["hits"] += hits
            estado["blocos"] += 1
    estado["fim"] = True

async def logger_progresso(estado, n_tasks, chunk_size):
    while not estado["fim"]:
        feitos = estado["blocos"]
        pontos = feitos * chunk_size
        parcial = 4 * estado["hits"] / pontos if pontos else 0
        escrever_log(
            f"progresso {feitos}/{n_tasks} blocos "
            f"({100 * feitos / n_tasks:.1f}%) | pi parcial {parcial:.6f}"
        )
        await asyncio.sleep(0.5)

async def monitor(numero, estado):
    while not estado["fim"]:
        await asyncio.sleep(0.2 + numero * 0.01)
        estado["verificacoes"] += 1

async def monte_carlo_paralelo(n_tasks, chunk_size, processos, n_monitores):
    estado = {"hits": 0, "blocos": 0, "fim": False, "verificacoes": 0}

    tarefas = [asyncio.create_task(logger_progresso(estado, n_tasks, chunk_size))]
    tarefas += [asyncio.create_task(monitor(i, estado)) for i in range(n_monitores)]

    await asyncio.to_thread(rodar_pool, estado, n_tasks, chunk_size, processos)

    for tarefa in tarefas:
        tarefa.cancel()
    await asyncio.gather(*tarefas, return_exceptions=True)
    escrever_log(f"progresso {n_tasks}/{n_tasks} blocos (100.0%) | fim do cálculo")
    return estado

def main():
    parser = argparse.ArgumentParser(description="Estimativa de pi por Monte Carlo")
    parser.add_argument("--n-tasks", type=int, default=40, help="número de blocos")
    parser.add_argument("--chunk-size", type=int, default=500_000, help="pontos por bloco")
    parser.add_argument("--processos", type=int, default=os.cpu_count(), help="workers do Pool")
    parser.add_argument("--monitores", type=int, default=20, help="tarefas asyncio")
    parser.add_argument("--somente-paralelo", action="store_true", help="pula a versão serial")
    args = parser.parse_args()

    total = args.n_tasks * args.chunk_size
    open(LOG_FILE, "w").close()

    print(f"PID do processo principal: {os.getpid()}")
    print(f"Total de pontos: {total:,} | blocos: {args.n_tasks} x {args.chunk_size:,} "
          f"| workers: {args.processos} | tarefas asyncio: {args.monitores}\n")

    if not args.somente_paralelo:
        print("Rodando versão serial...")
        inicio = time.perf_counter()
        hits_serial = monte_carlo_serial(total)
        tempo_serial = time.perf_counter() - inicio
        pi_serial = 4 * hits_serial / total

    print("Rodando versão paralela...")
    escrever_log("início da versão paralela")
    inicio = time.perf_counter()
    estado = asyncio.run(
        monte_carlo_paralelo(args.n_tasks, args.chunk_size, args.processos, args.monitores)
    )
    tempo_paralelo = time.perf_counter() - inicio
    pi_paralelo = 4 * estado["hits"] / total

    print("\n========== Resultado ==========")
    print(f"Pi real (math.pi): {math.pi:.10f}\n")
    print(f"{'Versão':<10} {'Tempo (s)':>10} {'Pi estimado':>15} {'Erro absoluto':>15}")
    if not args.somente_paralelo:
        print(f"{'Serial':<10} {tempo_serial:>10.3f} {pi_serial:>15.10f} {abs(pi_serial - math.pi):>15.10f}")
    print(f"{'Paralela':<10} {tempo_paralelo:>10.3f} {pi_paralelo:>15.10f} {abs(pi_paralelo - math.pi):>15.10f}")
    if not args.somente_paralelo:
        speed_up = tempo_serial / tempo_paralelo
        print(f"\nSpeed-up: {speed_up:.2f}x | Eficiência: {100 * speed_up / args.processos:.1f}%")
    print(f"Verificações feitas pelas {args.monitores} tarefas asyncio: {estado['verificacoes']}")
    print(f"Log salvo em: {LOG_FILE}")

if __name__ == "__main__":
    main()
