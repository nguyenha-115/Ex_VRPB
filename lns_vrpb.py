import pandas as pd
import numpy as np
import random
from math import sqrt
import matplotlib.pyplot as plt

df = pd.read_csv('./C101.csv', sep=';')
df.columns = [c.strip() for c in df.columns]

depot = {'CUST NO.': 0, 'XCOORD.': 40, 'YCOORD.': 50, 'DEMAND': 0,
         'READY TIME': 0, 'DUE DATE': 1236, 'SERVICE TIME': 0}
df = pd.concat([pd.DataFrame([depot]), df], ignore_index=True)

num_customers = len(df)
coords = df[['XCOORD.', 'YCOORD.']].values
dist_matrix = np.zeros((num_customers, num_customers))
for i in range(num_customers):
    for j in range(num_customers):
        dist_matrix[i, j] = sqrt((coords[i][0]-coords[j][0])**2 + (coords[i][1]-coords[j][1])**2)

vehicle_capacity = 200

linehaul_customers = df[df['DEMAND'] > 0]['CUST NO.'].tolist()[1:]
backhaul_customers = df[df['DEMAND'] < 0]['CUST NO.'].tolist()

def route_distance(route):
    if len(route) == 0: return 0
    dist = dist_matrix[0, route[0]]
    for i in range(len(route)-1):
        dist += dist_matrix[route[i], route[i+1]]
    dist += dist_matrix[route[-1], 0]
    return dist

def total_distance(solution):
    return sum(route_distance(r) for r in solution)

def initial_solution(linehaul, backhaul):
    remaining_l = linehaul.copy()
    remaining_b = backhaul.copy()
    solution = []

    while remaining_l or remaining_b:
        route = []
        load = 0

        i = 0
        while i < len(remaining_l):
            c = remaining_l[i]
            demand = df.loc[df['CUST NO.']==c, 'DEMAND'].values[0]
            if load + demand <= vehicle_capacity:
                route.append(c)
                load += demand
                remaining_l.pop(i)
            else:
                i += 1

        i = 0
        while i < len(remaining_b):
            c = remaining_b[i]
            demand = abs(df.loc[df['CUST NO.']==c, 'DEMAND'].values[0])
            if load + demand <= vehicle_capacity:
                route.append(c)
                load += demand
                remaining_b.pop(i)
            else:
                i += 1

        solution.append(route)
    return solution

solution = initial_solution(linehaul_customers, backhaul_customers)

def route_based_destroy(solution, num_routes_to_remove=1):
    if len(solution) == 0:
        return solution, []
    selected_routes = random.sample(solution, min(num_routes_to_remove, len(solution)))
    removed_customers = [c for r in selected_routes for c in r]
    new_solution = [r for r in solution if r not in selected_routes]
    return new_solution, removed_customers

def regret_insertion(solution, removed_customers):
    linehaul_removed = [c for c in removed_customers if df.loc[df['CUST NO.']==c,'DEMAND'].values[0] > 0]
    backhaul_removed = [c for c in removed_customers if df.loc[df['CUST NO.']==c,'DEMAND'].values[0] < 0]

    for c_list, is_linehaul in [(linehaul_removed, True), (backhaul_removed, False)]:
        while c_list:
            regrets = []
            for c in c_list:
                demand_c = abs(df.loc[df['CUST NO.']==c,'DEMAND'].values[0])
                best_positions = []
                for r in solution:
                    load = sum(abs(df.loc[df['CUST NO.']==cust,'DEMAND'].values[0]) for cust in r)
                    if load + demand_c > vehicle_capacity:
                        continue
                    if is_linehaul:
                        positions = range(0, sum(1 for cust in r if df.loc[df['CUST NO.']==cust,'DEMAND'].values[0]>0)+1)
                    else:
                        positions = range(sum(1 for cust in r if df.loc[df['CUST NO.']==cust,'DEMAND'].values[0]>0), len(r)+1)
                    for pos in positions:
                        new_r = r[:pos] + [c] + r[pos:]
                        increase = route_distance(new_r) - route_distance(r)
                        best_positions.append((increase, r, pos))
                best_positions = sorted(best_positions, key=lambda x: x[0])
                if len(best_positions) >= 2:
                    regret = best_positions[1][0] - best_positions[0][0]
                elif len(best_positions) == 1:
                    regret = best_positions[0][0]
                else:
                    regret = -1  # không thể chèn
                if regret >= 0:
                    regrets.append((regret, c, best_positions[0][1], best_positions[0][2]))
            if not regrets:
                # không chèn được => tạo route mới
                c = c_list.pop(0)
                solution.append([c])
                continue
            regrets.sort(reverse=True, key=lambda x: x[0])
            _, c, r, pos = regrets[0]
            r.insert(pos, c)
            c_list.remove(c)
    return solution

def LNS_advanced(solution, iterations=500):
    best_solution = [r.copy() for r in solution]
    best_cost = total_distance(best_solution)
    for it in range(iterations):
        new_solution, removed = route_based_destroy([r.copy() for r in best_solution], num_routes_to_remove=1)
        new_solution = regret_insertion(new_solution, removed)
        new_cost = total_distance(new_solution)
        if new_cost < best_cost:
            best_solution = [r.copy() for r in new_solution]
            best_cost = new_cost
        if it % 50 == 0:
            print(f"Iteration {it}, Best distance: {best_cost:.2f}")
    return best_solution, best_cost

final_solution, final_cost = LNS_advanced(solution, iterations=500)
print("Final distance:", final_cost)
print("Routes:", final_solution)

colors = ['r','g','b','c','m','y','k']
plt.figure(figsize=(10,8))

for idx, route in enumerate(final_solution):
    route_coords = np.array([coords[0]] + [coords[c] for c in route] + [coords[0]])
    plt.plot(route_coords[:,0], route_coords[:,1], color=colors[idx % len(colors)], marker='o', label=f'Route {idx+1}')
    for c in route:
        plt.text(coords[c][0], coords[c][1], str(c), fontsize=8)

plt.scatter(coords[0][0], coords[0][1], c='k', marker='s', s=100, label='Depot')
plt.xlabel("X")
plt.ylabel("Y")
plt.title("VRPB Routes with Linehaul/Backhaul")
plt.legend()
plt.show()
