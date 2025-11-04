import pandas as pd
import numpy as np
import random
import math
import matplotlib.pyplot as plt
from copy import deepcopy


data = pd.read_csv("./C101.csv", sep=';')

coords = data[['XCOORD.', 'YCOORD.']].values
demand = data['DEMAND'].values          
ready_time = data['READY TIME'].values
due_date = data['DUE DATE'].values
service_time = data['SERVICE TIME'].values

N = len(data)
depot = 0
capacity = 200  

customers = list(range(1, N))

def distance(i, j):
    return math.hypot(coords[i][0] - coords[j][0], coords[i][1] - coords[j][1])

dist_matrix = np.array([[distance(i, j) for j in range(N)] for i in range(N)])

def is_linehaul(i):
    return demand[i] > 0

def is_backhaul(i):
    return demand[i] < 0

def init_individual(linehaul, backhaul):
    lh = linehaul.copy()
    bh = backhaul.copy()
    random.shuffle(lh)
    random.shuffle(bh)
    return lh + bh

def split_routes(sequence):
    routes = []
    current_route = [depot]
    sum_linehaul = 0.0     
    sum_backhaul = 0.0     
    phase = 'linehaul'     

    for cust in sequence:
        if demand[cust] == 0:
            continue

        cust_phase = 'linehaul' if is_linehaul(cust) else 'backhaul'

        if phase == 'backhaul' and cust_phase == 'linehaul':
            routes.append(current_route + [depot])
            current_route = [depot]
            phase = 'linehaul'
            sum_linehaul = 0.0
            sum_backhaul = 0.0

        if cust_phase == 'linehaul':
            projected_linehaul = sum_linehaul + demand[cust]
            if projected_linehaul > capacity:
                routes.append(current_route + [depot])
                current_route = [depot, cust]
                phase = 'linehaul'
                sum_linehaul = demand[cust]
                sum_backhaul = 0.0
                continue
            else:
                sum_linehaul = projected_linehaul
        else:  
            projected_backhaul = sum_backhaul + abs(demand[cust])
            if projected_backhaul > capacity:
                routes.append(current_route + [depot])
                current_route = [depot, cust]
                phase = 'backhaul'  
                sum_linehaul = 0.0
                sum_backhaul = abs(demand[cust])
                continue
            else:
                sum_backhaul = projected_backhaul
                if phase == 'linehaul':
                    phase = 'backhaul'

        current_route.append(cust)

    if len(current_route) > 1:
        routes.append(current_route + [depot])

    cleaned = [r for r in routes if len(r) >= 3]
    return cleaned

def evaluate_route(route):
    total_distance = 0.0
    current_time = 0.0
    penalty = 0.0

    for i in range(len(route) - 1):
        i_cust = route[i]
        j_cust = route[i + 1]

        travel = dist_matrix[i_cust][j_cust]
        arrival = current_time + travel

        if j_cust == depot:
            total_distance += travel
            current_time = arrival
            continue

        if arrival < ready_time[j_cust]:
            arrival = ready_time[j_cust]

        if arrival > due_date[j_cust]:
            penalty += (arrival - due_date[j_cust]) * 1000.0  

        current_time = arrival + service_time[j_cust]
        total_distance += travel

    return total_distance + penalty

fitness_cache = {}
def fitness(individual):
    key = tuple(individual)
    if key in fitness_cache:
        return fitness_cache[key]
    routes = split_routes(individual)
    total = 0.0
    for r in routes:
        total += evaluate_route(r)
    fitness_cache[key] = total
    return total

def crossover(p1, p2):
    n = len(p1)
    a, b = sorted(random.sample(range(n), 2))
    child = [None] * n
    child[a:b] = p1[a:b]
    pos = b % n
    for x in p2:
        if x not in child:
            child[pos] = x
            pos = (pos + 1) % n
    return child

def mutate_swap(ind):
    a, b = random.sample(range(len(ind)), 2)
    ind[a], ind[b] = ind[b], ind[a]
    return ind

def mutate_reinsert(ind):
    n = len(ind)
    a, b = sorted(random.sample(range(n), 2))
    elem = ind.pop(b)
    ind.insert(a, elem)
    return ind

def two_opt_route(route):
    best = route
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 3):
            for j in range(i + 1, len(best) - 2):
                if j - i == 1:
                    continue
                new_route = best[:i] + best[i:j+1][::-1] + best[j+1:]
                if evaluate_route(new_route) < evaluate_route(best):
                    best = new_route
                    improved = True
    return best

def local_search_on_individual(individual):
    routes = split_routes(individual)
    improved_seq = []
    for r in routes:
        r_opt = two_opt_route(r)
        improved_seq.extend([c for c in r_opt[1:-1]])
    return improved_seq

def tournament(pop, k=3):
    selected = random.sample(pop, k)
    return min(selected, key=fitness)

def repair_individual(ind, linehaul_set, backhaul_set):
    indiv = [x for x in ind if x in linehaul_set or x in backhaul_set]
    missing = [x for x in (linehaul_set | backhaul_set) if x not in indiv]
    indiv.extend(missing)
    return indiv

# GA
def genetic_algorithm(linehaul, backhaul,
                      pop_size=100, generations=300, pc=0.9, pm=0.3,
                      elitism=True, local_search_prob=0.4):
    linehaul_set = set(linehaul)
    backhaul_set = set(backhaul)

    population = [init_individual(linehaul, backhaul) for _ in range(pop_size)]
    population = [repair_individual(ind, linehaul_set, backhaul_set) for ind in population]

    for ind in population:
        fitness(ind)  
    population = sorted(population, key=fitness)
    best = deepcopy(population[0])
    best_score = fitness(best)

    history = []
    for gen in range(generations):
        new_pop = []

        elites = 1 if elitism else 0
        for i in range(elites):
            new_pop.append(deepcopy(population[i]))

        while len(new_pop) < pop_size:
            p1 = tournament(population, k=3)
            p2 = tournament(population, k=3)
            p1 = deepcopy(p1); p2 = deepcopy(p2)

            if random.random() < pc:
                child = crossover(p1, p2)
            else:
                child = deepcopy(p1)

            if random.random() < pm:
                if random.random() < 0.5:
                    child = mutate_swap(child)
                else:
                    child = mutate_reinsert(child)

            child = repair_individual(child, linehaul_set, backhaul_set)

            if random.random() < local_search_prob:
                child = local_search_on_individual(child)

            new_pop.append(child)

        fitness_cache.clear()  
        population = sorted(new_pop, key=fitness)[:pop_size]

        if fitness(population[0]) < best_score:
            best = deepcopy(population[0])
            best_score = fitness(best)

        history.append(best_score)
        if gen % 20 == 0 or gen == generations - 1:
            print(f"Gen {gen:03d}: best = {best_score:.2f}")

    return best, best_score, history

def plot_routes(best_individual):
    routes = split_routes(best_individual)
    plt.figure(figsize=(8, 8))
    plt.scatter(coords[:, 0], coords[:, 1], c='blue', label='Customers')
    plt.scatter(coords[0, 0], coords[0, 1], c='red', s=120, marker='s', label='Depot')

    colors = plt.cm.tab20(np.linspace(0, 1, max(1, len(routes))))

    for idx, route in enumerate(routes):
        x = [coords[i][0] for i in route]
        y = [coords[i][1] for i in route]
        plt.plot(x, y, color=colors[idx], linewidth=2, label=f'Route {idx+1}')
        plt.scatter(x[1:-1], y[1:-1], s=30)  

    plt.title("VRPB Routes (GA with Time Windows)")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.legend()
    plt.show()

# run
if __name__ == "__main__":
    linehaul = [i for i in customers if is_linehaul(i)]
    backhaul = [i for i in customers if is_backhaul(i)]

    print(f"Linehaul count: {len(linehaul)}, Backhaul count: {len(backhaul)}")

    best_sol, best_cost, history = genetic_algorithm(
        linehaul, backhaul,
        pop_size=80,
        generations=300,
        pc=0.85,
        pm=0.25,
        elitism=True,
        local_search_prob=0.35
    )

    print("Best cost:", best_cost)
    print("Best solution (sequence):", best_sol)
    print("Decoded routes:")
    for r in split_routes(best_sol):
        print(r)

    plot_routes(best_sol)
