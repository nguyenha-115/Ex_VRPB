import pandas as pd
import numpy as np
import math
import random
import matplotlib.pyplot as plt

def read_solomon(file_path):
    df = pd.read_csv(file_path, sep=';')
    df.columns = ['CUST_NO', 'X', 'Y', 'DEMAND', 'READY', 'DUE', 'SERVICE']
    return df

def distance_matrix(df):
    n = len(df)
    dist = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            dist[i][j] = math.hypot(df.iloc[i].X - df.iloc[j].X, df.iloc[i].Y - df.iloc[j].Y)
    return dist

def split_customers(df):
    depot = df.iloc[0]
    customers = df.iloc[1:]
    linehauls = customers[customers['DEMAND'] > 0]
    backhauls = customers[customers['DEMAND'] < 0]
    return depot, linehauls, backhauls

def initial_routes(depot, linehauls, backhauls, capacity):
    routes = []
    current_route = [depot.CUST_NO]
    current_load = 0

    for _, cust in linehauls.iterrows():
        if current_load + cust.DEMAND > capacity:
            routes.append(current_route + [depot.CUST_NO])
            current_route = [depot.CUST_NO]
            current_load = 0
        current_route.append(cust.CUST_NO)
        current_load += cust.DEMAND

    for _, cust in backhauls.iterrows():
        current_route.append(cust.CUST_NO)

    routes.append(current_route + [depot.CUST_NO])
    return routes

def route_cost(route, dist, cust_to_idx):
    cost = 0
    for i in range(len(route) - 1):
        cost += dist[cust_to_idx[route[i]]][cust_to_idx[route[i+1]]]
    return cost

def lkh3_opt(routes, dist, cust_to_idx, iterations=500):
    best_routes = [r[:] for r in routes]
    best_cost = sum(route_cost(r, dist, cust_to_idx) for r in routes)
    
    for _ in range(iterations):
        r1, r2 = random.sample(range(len(routes)), 2)
        if len(routes[r1]) > 3 and len(routes[r2]) > 3:
            i, j = random.randint(1, len(routes[r1]) - 2), random.randint(1, len(routes[r2]) - 2)
            routes[r1][i], routes[r2][j] = routes[r2][j], routes[r1][i]

        total_cost = sum(route_cost(r, dist, cust_to_idx) for r in routes)
        if total_cost < best_cost:
            best_cost = total_cost
            best_routes = [r[:] for r in routes]
        else:
            routes = [r[:] for r in best_routes]
    
    return best_routes, best_cost

def plot_routes(df, depot, linehauls, backhauls, routes):
    plt.figure(figsize=(10, 8))

    plt.scatter(linehauls.X, linehauls.Y, c='blue', marker='o', label='Linehaul')
    plt.scatter(backhauls.X, backhauls.Y, c='orange', marker='^', label='Backhaul')
    plt.scatter(depot.X, depot.Y, c='red', marker='s', s=100, label='Depot')

    for idx, route in enumerate(routes):
        xs = [df.loc[df['CUST_NO'] == c, 'X'].values[0] for c in route]
        ys = [df.loc[df['CUST_NO'] == c, 'Y'].values[0] for c in route]
        plt.plot(xs, ys, linestyle='-', marker='', alpha=0.6, label=f'Route {idx+1}')

        for (x, y, c) in zip(xs, ys, route):
            plt.text(x, y + 2, str(int(c)), fontsize=8, ha='center')

    plt.title('Visualization of VRPB Routes (LKH3 Heuristic)')
    plt.xlabel('X coordinate')
    plt.ylabel('Y coordinate')
    plt.legend()
    plt.grid(True)
    plt.show()

if __name__ == "__main__":
    df = read_solomon("./C101.csv")
    dist = distance_matrix(df)
    depot, linehauls, backhauls = split_customers(df)
    cust_to_idx = {row.CUST_NO: idx for idx, row in df.iterrows()}

    routes = initial_routes(depot, linehauls, backhauls, capacity=200)
    best_routes, best_cost = lkh3_opt(routes, dist, cust_to_idx, iterations=1000)

    print("Tuyến tối ưu (ước lượng):")
    for r in best_routes:
        print(r)
    print(f"Tổng chi phí: {best_cost:.2f}")

    plot_routes(df, depot, linehauls, backhauls, best_routes)
